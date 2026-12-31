import json
import uuid
from datetime import timedelta

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import code_delivery
from app.auth import get_client_ip
from app.code_delivery import DeliveryError, check_settings, get_senders
from app.config import Settings, get_settings
from app.contacts import Contact, parse_contact
from app.db import get_session
from app.main import app
from app.models import Presave, SignInSession, User
from app.sign_in_codes import (
    CODE_SECONDS,
    LOCK_SECONDS,
    MAX_SENDS_PER_IP,
    SEND_WINDOW_SECONDS,
    SignInCodes,
    get_sign_in_codes,
    network,
)
from tests.factories import NOW, add, make_city, make_film, make_user, open_city, random_phone

SECRET = "x" * 32


def make_settings(**values) -> Settings:
    defaults = {
        "database_url": "postgresql+psycopg://x@127.0.0.1/x",
        "redis_url": "redis://127.0.0.1",
        "app_env": "local",
        "code_delivery": "console",
        "auth_secret": SECRET,
    }
    return Settings(_env_file=None, **defaults | values)


class FakeSender:
    def __init__(self) -> None:
        self.sent: list[tuple[Contact, str]] = []
        self.broken = False

    def send(self, contact: Contact, code: str) -> None:
        if self.broken:
            raise DeliveryError
        self.sent.append((contact, code))


@pytest.fixture
def sender() -> FakeSender:
    return FakeSender()


@pytest.fixture
def codes():
    """Real Redis, under names no other test or app uses."""
    from redis import Redis

    client = Redis.from_url(get_settings().redis_url.get_secret_value())
    prefix = f"test-{uuid.uuid4()}"
    yield SignInCodes(client, SECRET, prefix)
    for key in client.scan_iter(f"{prefix}:*"):
        client.delete(key)
    client.close()


@pytest.fixture
def client(db: Session, sender: FakeSender, codes: SignInCodes):
    app.dependency_overrides |= {
        get_session: lambda: db,
        get_settings: lambda: make_settings(),
        get_senders: lambda: {"phone": sender, "email": sender},
        get_sign_in_codes: lambda: codes,
    }
    yield TestClient(app)
    app.dependency_overrides.clear()


def ask(client: TestClient, contact: str):
    return client.post("/v1/auth/codes", json={"contact": contact})


def enter(client: TestClient, contact: str, code: str, token: str | None = None):
    return client.post(
        "/v1/auth/sessions", json={"contact": contact, "code": code}, headers=bearer(token)
    )


def bearer(token: str | None) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"} if token else {}


def sign_in(client: TestClient, sender: FakeSender, contact: str, token: str | None = None) -> str:
    assert ask(client, contact).status_code == 202
    response = enter(client, contact, sender.sent[-1][1], token)
    assert response.status_code == 201, response.text
    return response.json()["token"]


def wrong(code: str) -> str:
    return f"{(int(code) + 1) % 10**6:06d}"


@pytest.mark.parametrize(
    ("typed", "stored"),
    [
        ("07400 123456", "+447400123456"),
        ("7400123456", "+447400123456"),
        ("+44 (0)7400 123456", "+447400123456"),
        ("0044 7400 123456", "+447400123456"),
        ("+92 300 1234567", "+923001234567"),
        (" Fan@Example.com ", "fan@example.com"),
    ],
)
def test_contacts_are_stored_in_one_form(typed: str, stored: str):
    assert parse_contact(typed).value == stored


@pytest.mark.parametrize("typed", ["", "hello", "12345", "07400 12345", "a@b", "a b@c.com", "@"])
def test_contacts_that_cannot_work_are_rejected(typed: str):
    assert parse_contact(typed) is None


def test_fictional_numbers_work_only_for_local_testing():
    assert parse_contact("07700 900123") is None
    assert parse_contact("07700 900123", allow_test_numbers=True).value == "+447700900123"


def test_tc_01_one_account_per_number(client: TestClient, db: Session, sender: FakeSender):
    phone = random_phone()
    first = sign_in(client, sender, phone)
    contact, code = sender.sent[0]
    assert contact.value == phone
    assert len(code) == 6 and code.isdigit()

    # The same number typed the UK way is the same account, with a new token.
    second = sign_in(client, sender, f"0{phone[3:7]} {phone[7:]}")
    assert first != second
    user = db.scalars(select(User).where(User.phone_e164 == phone)).one()
    assert user.phone_verified_at and not user.email_verified_at
    me = client.get("/v1/me", headers=bearer(second)).json()
    assert me == {"name": None, "phone_last3": phone[-3:], "email": None, "phone_verified": True}


def test_only_hashes_are_stored(
    client: TestClient, db: Session, sender: FakeSender, codes: SignInCodes
):
    phone = random_phone()
    ask(client, phone)
    code = sender.sent[0][1]
    stored = {
        key.decode(): codes.redis.get(key).decode()
        for key in codes.redis.scan_iter(f"{codes.prefix}:*")
    }
    assert stored
    assert phone[1:] not in str(stored) and code not in stored.values()

    token = enter(client, phone, code).json()["token"]
    session = db.scalars(select(SignInSession).order_by(SignInSession.id.desc())).first()
    assert token not in session.token_hash
    assert timedelta(days=29) < session.expires_at - NOW < timedelta(days=31)


def test_a_code_works_once_and_lasts_10_minutes(
    client: TestClient, sender: FakeSender, codes: SignInCodes
):
    phone = random_phone()
    ask(client, phone)
    key = codes.key("code", phone)
    assert CODE_SECONDS == 600
    assert 590 <= codes.redis.ttl(key) <= 600
    code = sender.sent[0][1]
    assert enter(client, phone, code).status_code == 201
    again = enter(client, phone, code)
    assert (again.status_code, again.json()["detail"]["code"]) == (400, "expired_code")


def test_a_new_code_replaces_the_old_one(client: TestClient, sender: FakeSender):
    phone = random_phone()
    ask(client, phone)
    ask(client, phone)
    old, new = (code for _, code in sender.sent)
    if old != new:
        assert enter(client, phone, old).status_code == 400
    assert enter(client, phone, f"{new[:3]} {new[3:]}").status_code == 201


def test_tc_02_five_wrong_tries_lock_the_number(
    client: TestClient, sender: FakeSender, codes: SignInCodes
):
    phone = random_phone()
    ask(client, phone)
    code = sender.sent[0][1]
    for left in (4, 3, 2, 1):
        response = enter(client, phone, wrong(code))
        assert response.status_code == 400
        assert response.json()["detail"] == {"code": "wrong_code", "tries_left": left}

    locked = enter(client, phone, wrong(code))
    assert locked.status_code == 429
    assert locked.json()["detail"] == {"code": "locked", "retry_after": 15 * 60}

    # Not even the right code works now, and no new one is sent.
    assert enter(client, phone, code).status_code == 429
    assert ask(client, phone).json()["detail"]["code"] == "locked"
    assert len(sender.sent) == 1
    assert 890 <= codes.redis.ttl(codes.key("lock", phone)) <= LOCK_SECONDS == 900
    # Other numbers are not affected.
    assert ask(client, random_phone()).status_code == 202


def test_a_new_code_does_not_give_more_tries(client: TestClient, sender: FakeSender):
    phone = random_phone()
    for _ in range(2):
        ask(client, phone)
        for _ in range(2):
            enter(client, phone, wrong(sender.sent[-1][1]))
    assert enter(client, phone, wrong(sender.sent[-1][1])).status_code == 429


def test_guesses_sent_together_cannot_pass_the_limit(codes: SignInCodes):
    from concurrent.futures import ThreadPoolExecutor

    contact = Contact("phone", random_phone())
    code = codes.create(contact, "192.0.2.1")

    def guess(n: int) -> str:
        try:
            codes.check(contact, f"{(int(code) + 1 + n) % 10**6:06d}")
        except Exception as error:
            return type(error).__name__
        return "accepted"

    with ThreadPoolExecutor(10) as pool:
        results = list(pool.map(guess, range(40)))
    assert results.count("WrongCode") == 4
    assert "accepted" not in results


def test_three_codes_an_hour_for_each_number(
    client: TestClient, sender: FakeSender, codes: SignInCodes
):
    phone = random_phone()
    assert [ask(client, phone).status_code for _ in range(4)] == [202, 202, 202, 429]
    detail = ask(client, phone).json()["detail"]
    assert detail["code"] == "too_many_codes"
    assert 3590 <= detail["retry_after"] <= SEND_WINDOW_SECONDS == 3600
    assert len(sender.sent) == 3


def test_sending_is_limited_for_each_ip(client: TestClient, sender: FakeSender):
    app.dependency_overrides[get_client_ip] = lambda: "192.0.2.1"
    statuses = [ask(client, random_phone()).status_code for _ in range(MAX_SENDS_PER_IP + 1)]
    assert statuses == [202] * MAX_SENDS_PER_IP + [429]
    app.dependency_overrides[get_client_ip] = lambda: "192.0.2.2"
    assert ask(client, random_phone()).status_code == 202


def test_an_ipv6_network_counts_as_one_visitor():
    assert network("2001:db8::1") == network("2001:db8::ffff:2")
    assert network("2001:db8:0:1::1") != network("2001:db8:0:2::1")
    assert network("192.0.2.1") != network("192.0.2.2")


def test_a_visitor_ip_is_trusted_only_from_the_web_app(client: TestClient, codes: SignInCodes):
    app.dependency_overrides[get_settings] = lambda: make_settings(web_api_key="web-key")

    def was_counted(ip: str, key: str) -> bool:
        headers = {"X-Client-IP": ip, "X-Web-Key": key}
        client.post("/v1/auth/codes", json={"contact": random_phone()}, headers=headers)
        return bool(codes.redis.exists(codes.key("sent-ip", ip)))

    assert was_counted("192.0.2.10", "web-key")
    assert not was_counted("192.0.2.11", "guess")


def test_a_code_that_was_not_sent_does_not_use_up_the_limit(client: TestClient, sender: FakeSender):
    phone = random_phone()
    sender.broken = True
    for _ in range(4):
        response = ask(client, phone)
        assert (response.status_code, response.json()["detail"]["code"]) == (502, "not_sent")
    sender.broken = False
    assert ask(client, phone).status_code == 202


def test_signing_in_again_replaces_the_session_on_that_device_only(
    client: TestClient, sender: FakeSender
):
    phone = random_phone()
    phone_token = sign_in(client, sender, phone)
    laptop = sign_in(client, sender, phone)
    laptop_again = sign_in(client, sender, phone, token=laptop)
    statuses = [
        client.get("/v1/me", headers=bearer(t)).status_code
        for t in (phone_token, laptop, laptop_again)
    ]
    assert statuses == [200, 401, 200]


def test_sign_out_ends_the_session_at_once(client: TestClient, sender: FakeSender):
    token = sign_in(client, sender, random_phone())
    for _ in range(2):
        response = client.delete("/v1/auth/sessions/current", headers=bearer(token))
        assert response.status_code == 204
    assert client.get("/v1/me", headers=bearer(token)).status_code == 401
    assert client.get("/v1/me").status_code == 401


def test_a_session_ends_after_30_days(client: TestClient, db: Session, sender: FakeSender):
    token = sign_in(client, sender, random_phone())
    session = db.scalars(select(SignInSession).order_by(SignInSession.id.desc())).first()
    session.expires_at = NOW - timedelta(seconds=1)
    db.flush()
    assert client.get("/v1/me", headers=bearer(token)).status_code == 401


def test_an_email_account_becomes_verified_by_adding_a_phone(
    client: TestClient, db: Session, sender: FakeSender
):
    token = sign_in(client, sender, f"{uuid.uuid4()}@example.com")
    assert client.get("/v1/me", headers=bearer(token)).json()["phone_verified"] is False

    taken = make_user(db).phone_e164
    db.commit()
    for phone, status in ((taken, 409), (random_phone(), 200)):
        ask(client, phone)
        body = {"contact": phone, "code": sender.sent[-1][1]}
        response = client.post("/v1/me/phone", json=body, headers=bearer(token))
        assert response.status_code == status, response.text
    assert client.get("/v1/me", headers=bearer(token)).json()["phone_verified"] is True


def test_tc_07_presaving_twice_updates_one_presave(
    client: TestClient, db: Session, sender: FakeSender
):
    film, one, two = make_film(db), make_city(db), make_city(db)
    open_city(db, film, one)
    token = sign_in(client, sender, random_phone())
    body = {"film": film.slug, "city": one.slug, "format": "cinema", "alerts": True}
    assert client.post("/v1/presaves", json=body).status_code == 401
    assert client.get(f"/v1/presaves/{film.slug}", headers=bearer(token)).status_code == 404

    assert client.post("/v1/presaves", json=body, headers=bearer(token)).status_code == 200
    saved = db.scalars(select(Presave).where(Presave.film_id == film.id)).one()
    assert saved.alerts_channel == "whatsapp" and saved.alerts_agreed_at

    changed = body | {"city": two.slug, "format": "either", "alerts": False}
    client.post("/v1/presaves", json=changed, headers=bearer(token))
    assert client.get(f"/v1/presaves/{film.slug}", headers=bearer(token)).json() == {
        "city": two.slug,
        "format": "either",
        "alerts": False,
    }
    assert (
        db.scalar(select(func.count()).select_from(Presave).where(Presave.film_id == film.id)) == 1
    )
    db.refresh(saved)
    assert (saved.alerts_agreed_at, saved.alerts_channel) == (None, None)


def test_email_fans_agree_to_email_and_are_not_verified_fans(
    client: TestClient, db: Session, sender: FakeSender
):
    film, city = make_film(db), make_city(db)
    open_city(db, film, city)
    token = sign_in(client, sender, f"{uuid.uuid4()}@example.com")
    body = {"film": film.slug, "city": city.slug, "format": "cinema", "alerts": True}
    client.post("/v1/presaves", json=body, headers=bearer(token))
    presave = db.scalars(select(Presave).where(Presave.film_id == film.id)).one()
    assert presave.alerts_channel == "email"
    assert client.get(f"/v1/films/{film.slug}").json()["demand"]["verified_fans"] == 0


def test_hidden_films_cannot_be_presaved(client: TestClient, db: Session, sender: FakeSender):
    film, city = make_film(db, status="draft"), make_city(db)
    open_city(db, film, city)
    token = sign_in(client, sender, random_phone())
    body = {"film": film.slug, "city": city.slug, "format": "cinema", "alerts": False}
    assert client.post("/v1/presaves", json=body, headers=bearer(token)).status_code == 404


WHATSAPP = {"code_delivery": "whatsapp", "whatsapp_token": "t", "whatsapp_phone_id": "99"}
EMAIL = {"email_api_key": "k", "email_from": "FirstShow <codes@example.com>"}


def test_the_environment_chooses_how_codes_are_sent():
    def kinds(**values) -> list[str]:
        return list(get_senders(make_settings(**values)))

    assert kinds() == ["phone", "email"]
    assert kinds(**WHATSAPP) == ["phone"]
    assert kinds(**WHATSAPP, **EMAIL) == ["phone", "email"]
    assert kinds(code_delivery="email", **EMAIL) == ["email"]


@pytest.mark.parametrize(
    "values",
    [
        {"app_env": "production", "web_api_key": "k"},
        {"app_env": "staging", "web_api_key": "k"},
        {"code_delivery": None},
        {"code_delivery": "whatsapp"},
        {"code_delivery": "email"},
        {"auth_secret": "short"},
        {"auth_secret": None},
        {"app_env": "production", **WHATSAPP},
    ],
)
def test_the_api_refuses_to_start_with_unsafe_settings(values: dict):
    with pytest.raises(RuntimeError, match="^Set "):
        check_settings(make_settings(**values))


def fake_service(monkeypatch: pytest.MonkeyPatch, handler) -> None:
    http = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(code_delivery.httpx, "post", http.post)


def test_whatsapp_and_email_requests(monkeypatch: pytest.MonkeyPatch):
    requests: list[httpx.Request] = []

    def accept(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={})

    fake_service(monkeypatch, accept)
    senders = get_senders(make_settings(**WHATSAPP, **EMAIL))
    senders["phone"].send(Contact("phone", "+447400123456"), "012345")
    senders["email"].send(Contact("email", "fan@example.com"), "012345")

    whatsapp, email = requests
    assert str(whatsapp.url) == "https://graph.facebook.com/v27.0/99/messages"
    assert whatsapp.headers["Authorization"] == "Bearer t"
    body = json.loads(whatsapp.content)
    assert (body["to"], body["type"]) == ("+447400123456", "template")
    sent_codes = [c["parameters"][0]["text"] for c in body["template"]["components"]]
    assert sent_codes == ["012345", "012345"]

    assert str(email.url) == "https://api.resend.com/emails"
    assert email.headers["User-Agent"]
    body = json.loads(email.content)
    assert body["to"] == ["fan@example.com"] and "012345" in body["text"]


@pytest.mark.parametrize("fails_with", ["refusal", "timeout"])
def test_failures_never_log_the_code_or_contact(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    capfd: pytest.CaptureFixture,
    fails_with: str,
):
    def fail(request: httpx.Request) -> httpx.Response:
        if fails_with == "timeout":
            raise httpx.ConnectTimeout("no reply for +447400123456")
        return httpx.Response(400, json={"error": "bad number +447400123456", "code": "012345"})

    fake_service(monkeypatch, fail)
    caplog.set_level("DEBUG")
    with pytest.raises(DeliveryError):
        get_senders(make_settings(**WHATSAPP))["phone"].send(
            Contact("phone", "+447400123456"), "012345"
        )
    output = caplog.text + "".join(capfd.readouterr())
    assert "WhatsApp" in output
    assert "7400123456" not in output and "012345" not in output


def test_the_console_option_prints_the_code_but_not_the_full_number(capsys: pytest.CaptureFixture):
    get_senders(make_settings())["phone"].send(Contact("phone", "+447400123456"), "012345")
    output = capsys.readouterr().out
    assert "012345" in output and "456" in output and "7400123456" not in output


def test_database_errors_never_show_contacts(db: Session):
    phone = random_phone()
    add(db, User(phone_e164=phone))
    db.add(User(phone_e164=phone))
    with pytest.raises(Exception, match="uq_users_phone_e164") as error, db.begin_nested():
        db.flush()
    assert "[SQL parameters hidden" in str(error.value)
