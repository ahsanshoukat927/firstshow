import hashlib
import hmac
import json
import time
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import hash_token
from app.cards import close_unfinished_setups, remove_unused_cards
from app.config import Settings
from app.db import get_session
from app.main import app
from app.models import PaymentMethod, Pledge, ShowTime, SignInSession, User
from app.payments import (
    Card,
    CardProvider,
    CardSetup,
    PaymentError,
    check_payment_settings,
    get_card_provider,
)
from tests.factories import NOW, add, make_city, make_film, make_show, make_user, open_city, pledge

WEBHOOK_SECRET = "whsec_test"  # noqa: S105


class FakeProvider(CardProvider):
    """Stripe's side of things, in memory. Checks webhook signatures for real."""

    def __init__(self) -> None:
        super().__init__("sk_test_fake", WEBHOOK_SECRET)
        self.setups: dict[str, CardSetup] = {}
        self.cards: dict[str, Card] = {}
        self.customers: dict[uuid.UUID, str] = {}
        self.cancelled: list[str] = []
        self.removed: list[str] = []
        self.is_down = False

    def check_up(self) -> None:
        if self.is_down:
            raise PaymentError

    def create_customer(self, user_id):
        self.check_up()
        assert user_id not in self.customers, "one customer per fan"
        self.customers[user_id] = f"cus_{uuid.uuid4().hex}"
        return self.customers[user_id]

    def create_setup(self, customer_id, pledge_id, replaces):
        self.check_up()
        setup_id = f"seti_{uuid.uuid4().hex}"
        self.setups[setup_id] = CardSetup(setup_id, "requires_payment_method", "secret", None)
        return self.setups[setup_id]

    def get_setup(self, setup_id):
        self.check_up()
        return self.setups[setup_id]

    def cancel_setup(self, setup_id):
        self.check_up()
        self.cancelled.append(setup_id)

    def get_card(self, card_id):
        self.check_up()
        return self.cards[card_id]

    def remove_card(self, card_id):
        self.check_up()
        self.removed.append(card_id)

    def finish(self, setup_id: str, customer_id: str) -> dict:
        """The fan's card is accepted. Returns the webhook's object."""
        card_id = f"pm_{uuid.uuid4().hex}"
        self.cards[card_id] = Card(card_id, customer_id, "visa", "4242")
        self.setups[setup_id] = CardSetup(setup_id, "succeeded", "secret", card_id)
        return {"id": setup_id, "customer": customer_id, "payment_method": card_id}


@pytest.fixture
def stripe() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def client(db: Session, stripe: FakeProvider):
    app.dependency_overrides[get_session] = lambda: db
    app.dependency_overrides[get_card_provider] = lambda: stripe
    yield TestClient(app)
    app.dependency_overrides.clear()


def new_show(db: Session) -> ShowTime:
    return make_show(db, open_city(db, make_film(db), make_city(db)), cinema_minimum=150)


@pytest.fixture
def show(db: Session) -> ShowTime:
    return new_show(db)


@pytest.fixture
def fan(db: Session) -> User:
    return make_user(db)


def signed_in(db: Session, user: User) -> dict:
    token = str(uuid.uuid4())
    expires_at = NOW + timedelta(days=1)
    add(db, SignInSession(user_id=user.id, token_hash=hash_token(token), expires_at=expires_at))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def headers(db: Session, fan: User) -> dict:
    return signed_in(db, fan)


@pytest.fixture
def waiting(db: Session, show: ShowTime, fan: User) -> Pledge:
    return pledge(db, show, 2, user_id=fan.id, status="pending_card")


def start(client: TestClient, waiting: Pledge, headers: dict):
    return client.post(f"/v1/pledges/{waiting.id}/card-setup", headers=headers)


def send(client: TestClient, setup: dict, *, created: datetime | None = None, secret=None, **event):
    values = {
        "object": "event",
        "type": "setup_intent.succeeded",
        "created": int((created or datetime.now(UTC)).timestamp()),
        "data": {"object": setup},
    } | event
    body = json.dumps(values)
    now = int(time.time())
    signature = hmac.new(
        (secret or WEBHOOK_SECRET).encode(), f"{now}.{body}".encode(), hashlib.sha256
    ).hexdigest()
    return client.post(
        "/v1/webhooks/payments",
        content=body,
        headers={"Stripe-Signature": f"t={now},v1={signature}"},
    )


def submit_card(client, db, stripe: FakeProvider, waiting: Pledge, headers: dict) -> dict:
    """The fan fills in the form and Stripe accepts the card. Returns the webhook's object."""
    response = start(client, waiting, headers)
    assert response.status_code == 200, response.text
    db.refresh(waiting)
    customer_id = db.get_one(User, waiting.user_id).stripe_customer_id
    return stripe.finish(waiting.stripe_setup_intent_id, customer_id)


def save(client, db, stripe, waiting, headers) -> PaymentMethod:
    assert send(client, submit_card(client, db, stripe, waiting, headers)).status_code == 204
    db.refresh(waiting)
    return db.get_one(PaymentMethod, waiting.payment_method_id)


def show_pledge(client: TestClient, pledge_id, headers: dict) -> dict:
    return client.get(f"/v1/pledges/{pledge_id}", headers=headers).json()


def test_tc_13_a_pledge_counts_only_once_stripe_says_the_card_is_saved(
    client, db, stripe, waiting, headers
):
    setup = submit_card(client, db, stripe, waiting, headers)
    shown = show_pledge(client, waiting.id, headers)
    assert (shown["status"], shown["show_time"]["seats_pledged"]) == ("pending_card", 0)

    assert send(client, setup).status_code == 204
    shown = show_pledge(client, waiting.id, headers)
    assert shown["status"] == "active"
    assert (shown["show_time"]["seats_pledged"], shown["show_time"]["fan_count"]) == (2, 1)
    assert {"brand": "visa", "last4": "4242"}.items() <= shown["card"].items()
    # Nothing that identifies the card at Stripe leaves the API.
    assert setup["payment_method"] not in json.dumps(shown)


def test_the_same_webhook_twice_changes_nothing(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    assert [send(client, setup).status_code for _ in range(2)] == [204, 204]
    cards = select(func.count()).where(PaymentMethod.user_id == waiting.user_id)
    assert db.scalar(cards) == 1
    assert stripe.removed == []


def test_a_webhook_not_signed_by_stripe_is_refused(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    assert send(client, setup, secret="whsec_wrong").status_code == 400  # noqa: S106
    body = json.dumps({"type": "setup_intent.succeeded", "data": {"object": setup}})
    assert client.post("/v1/webhooks/payments", content=body).status_code == 400
    db.refresh(waiting)
    assert waiting.status == "pending_card"


def test_other_events_and_unknown_setups_are_ignored(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    assert send(client, setup, type="setup_intent.setup_failed").status_code == 204
    assert send(client, setup | {"id": "seti_other"}).status_code == 204
    db.refresh(waiting)
    assert (waiting.status, stripe.removed) == ("pending_card", [])


def test_stripe_sends_again_if_it_could_not_be_checked(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    stripe.is_down = True
    assert send(client, setup).status_code == 503
    stripe.is_down = False
    assert send(client, setup).status_code == 204
    db.refresh(waiting)
    assert waiting.status == "active"


def test_a_card_on_another_customer_never_counts(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    card = stripe.cards[setup["payment_method"]]
    stripe.cards[card.id] = Card(card.id, "cus_someone_else", card.brand, card.last4)
    assert send(client, setup).status_code == 204
    db.refresh(waiting)
    assert waiting.status == "expired"


def test_a_card_saved_after_the_pledge_expired_is_removed(client, db, stripe, waiting, headers):
    setup = submit_card(client, db, stripe, waiting, headers)
    waiting.card_due_at = NOW - timedelta(minutes=5)
    db.flush()
    assert send(client, setup).status_code == 204
    db.refresh(waiting)
    assert (waiting.status, waiting.payment_method_id) == ("expired", None)
    assert stripe.removed == [setup["payment_method"]]


def test_a_card_saved_in_time_counts_even_if_the_webhook_is_late(
    client, db, stripe, waiting, headers
):
    setup = submit_card(client, db, stripe, waiting, headers)
    waiting.card_due_at = NOW - timedelta(minutes=5)
    db.flush()
    # The timed job must leave it alone in the meantime.
    close_unfinished_setups(db, stripe)
    assert send(client, setup, created=NOW - timedelta(minutes=6)).status_code == 204
    db.refresh(waiting)
    assert (waiting.status, stripe.removed) == ("active", [])


@pytest.mark.parametrize("status", ["booked", "missed", "cancelled"])
def test_a_card_saved_after_the_show_time_closed_is_removed(
    client, db, stripe, waiting, show, headers, status
):
    setup = submit_card(client, db, stripe, waiting, headers)
    show.status = status
    db.flush()
    assert send(client, setup).status_code == 204
    db.refresh(waiting)
    assert (waiting.status, stripe.removed) == ("expired", [setup["payment_method"]])


def test_trying_another_card_continues_the_same_setup(client, db, stripe, waiting, headers):
    assert start(client, waiting, headers).status_code == 200
    assert start(client, waiting, headers).status_code == 200
    assert (len(stripe.setups), len(stripe.customers)) == (1, 1)


def test_a_finished_setup_is_not_started_again(client, db, stripe, waiting, headers):
    submit_card(client, db, stripe, waiting, headers)
    response = start(client, waiting, headers)
    assert (response.status_code, response.json()["detail"]["code"]) == (409, "card_saving")


def test_only_the_fans_own_open_pledge_takes_a_card(client, db, stripe, waiting, show, headers):
    stranger = signed_in(db, make_user(db))
    assert start(client, waiting, stranger).status_code == 404
    assert client.post(f"/v1/pledges/{waiting.id}/card-setup").status_code == 401
    waiting.card_due_at = NOW - timedelta(seconds=1)
    db.flush()
    assert start(client, waiting, headers).json()["detail"]["code"] == "pledge_closed"
    waiting.card_due_at, show.status = NOW + timedelta(minutes=9), "booked"
    db.flush()
    assert start(client, waiting, headers).json()["detail"]["code"] == "pledge_closed"
    assert stripe.setups == {}


def test_payments_can_be_off(client, waiting, headers):
    app.dependency_overrides[get_card_provider] = lambda: None
    assert start(client, waiting, headers).status_code == 503


def use(client, waiting: Pledge, card_id, headers):
    return client.post(
        f"/v1/pledges/{waiting.id}/card", json={"card": str(card_id)}, headers=headers
    )


@pytest.fixture
def second(db: Session, fan: User) -> Pledge:
    return pledge(db, new_show(db), 3, user_id=fan.id, status="pending_card")


def test_a_saved_card_can_be_used_for_another_pledge(client, db, stripe, waiting, second, headers):
    assert show_pledge(client, second.id, headers)["reusable_card"] is None
    card = save(client, db, stripe, waiting, headers)
    offered = show_pledge(client, second.id, headers)["reusable_card"]
    assert offered == {"id": str(card.id), "brand": "visa", "last4": "4242"}

    response = use(client, second, card.id, headers)
    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["status"], shown["show_time"]["seats_pledged"]) == ("active", 3)
    assert (shown["card"], shown["reusable_card"]) == (offered, None)
    assert len(stripe.setups) == 1


@pytest.mark.parametrize("customer_id", [None, "cus_someone_else"])
def test_a_reused_card_must_be_on_the_fans_own_stripe_customer(
    client, db, stripe, waiting, second, headers, customer_id
):
    card = save(client, db, stripe, waiting, headers)
    stripe_id = card.stripe_payment_method_id
    stripe.cards[stripe_id] = Card(stripe_id, customer_id, "visa", "4242")
    response = use(client, second, card.id, headers)
    assert (response.status_code, response.json()["detail"]["code"]) == (409, "card_not_available")
    db.refresh(second)
    assert second.status == "pending_card"


def test_a_reused_card_does_not_count_if_stripe_cannot_be_reached(
    client, db, stripe, waiting, second, headers
):
    card = save(client, db, stripe, waiting, headers)
    stripe.is_down = True
    assert use(client, second, card.id, headers).status_code == 502
    db.refresh(second)
    assert second.status == "pending_card"


def test_a_card_cannot_be_used_by_another_fan_or_without_a_live_pledge(
    client, db, stripe, waiting, second, show, headers
):
    card = save(client, db, stripe, waiting, headers)
    stranger = make_user(db)
    theirs = pledge(db, show, 1, user_id=stranger.id, status="pending_card")
    response = use(client, theirs, card.id, signed_in(db, stranger))
    assert response.json()["detail"]["code"] == "card_not_available"

    waiting.status = "cancelled"
    db.flush()
    assert show_pledge(client, second.id, headers)["reusable_card"] is None
    response = use(client, second, card.id, headers)
    assert response.json()["detail"]["code"] == "card_not_available"


def clean(db: Session, stripe: FakeProvider) -> None:
    close_unfinished_setups(db, stripe)
    remove_unused_cards(db, stripe)


@pytest.fixture
def only_mine(db: Session):
    """Local data may hold real test cards. Keep the timed job away from them (undone after)."""
    db.execute(Pledge.__table__.update().values(stripe_setup_intent_id=None))
    db.execute(PaymentMethod.__table__.delete())


def test_tc_10_the_card_is_removed_when_its_pledge_is_cancelled(
    only_mine, client, db, stripe, waiting, headers
):
    stripe_id = save(client, db, stripe, waiting, headers).stripe_payment_method_id
    clean(db, stripe)
    assert stripe.removed == []

    waiting.status = "cancelled"
    db.flush()
    stripe.is_down = True
    clean(db, stripe)
    assert db.scalar(select(func.count(PaymentMethod.id))) == 1

    # The next run tries again, and a run after that has nothing to do.
    stripe.is_down = False
    clean(db, stripe)
    clean(db, stripe)
    assert stripe.removed == [stripe_id]
    assert db.scalar(select(func.count(PaymentMethod.id))) == 0
    db.refresh(waiting)
    assert waiting.payment_method_id is None


def test_tc_11_the_card_is_removed_when_the_target_is_missed(
    only_mine, client, db, stripe, waiting, show, headers
):
    save(client, db, stripe, waiting, headers)
    show.status = "booked"
    db.flush()
    clean(db, stripe)
    assert stripe.removed == []
    show.status = "missed"
    db.flush()
    clean(db, stripe)
    assert len(stripe.removed) == 1


def test_a_shared_card_stays_until_its_last_live_pledge_ends(
    only_mine, client, db, stripe, waiting, second, headers
):
    card = save(client, db, stripe, waiting, headers)
    assert use(client, second, card.id, headers).status_code == 200
    waiting.status = "cancelled"
    db.flush()
    clean(db, stripe)
    assert stripe.removed == []
    second.status = "cancelled"
    db.flush()
    clean(db, stripe)
    assert len(stripe.removed) == 1


def test_an_unfinished_card_form_is_closed_when_the_pledge_expires(
    only_mine, client, db, stripe, waiting, headers
):
    start(client, waiting, headers)
    db.refresh(waiting)
    setup_id = waiting.stripe_setup_intent_id
    clean(db, stripe)
    assert stripe.cancelled == []
    waiting.card_due_at = NOW - timedelta(seconds=1)
    db.flush()
    clean(db, stripe)
    db.refresh(waiting)
    assert (stripe.cancelled, waiting.stripe_setup_intent_id) == ([setup_id], None)


@pytest.mark.parametrize(
    ("status", "due_days_ago"), [("cancelled", 0), ("expired", 0), ("pending_card", 5)]
)
def test_a_card_whose_webhook_can_no_longer_count_is_removed(
    only_mine, client, db, stripe, waiting, headers, status, due_days_ago
):
    setup = submit_card(client, db, stripe, waiting, headers)
    waiting.status, waiting.card_due_at = status, NOW - timedelta(days=due_days_ago)
    db.flush()
    clean(db, stripe)
    assert stripe.removed == [setup["payment_method"]]


def settings(**values) -> Settings:
    return Settings(_env_file=None, database_url="postgresql://x", redis_url="redis://x", **values)


def test_settings_are_checked_when_the_api_starts():
    keys = {"payment_secret_key": "sk_test_x", "payment_webhook_secret": "whsec_x"}
    live = keys | {"payment_secret_key": "sk_live_x"}
    for good in (
        {"app_env": "local", "payment_secret_key": None, "payment_webhook_secret": None},
        {"app_env": "staging", **keys},
        {"app_env": "production", **live},
    ):
        check_payment_settings(settings(**good))
    for bad in (
        {"app_env": "local", **live},
        {"app_env": "staging", **live},
        {"app_env": "production", **keys, "payment_webhook_secret": None},
    ):
        with pytest.raises(RuntimeError) as error:
            check_payment_settings(settings(**bad))
        assert "_x" not in str(error.value)
