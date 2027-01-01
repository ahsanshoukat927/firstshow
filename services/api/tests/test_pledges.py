import threading
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.auth import hash_token
from app.config import get_settings
from app.db import get_engine, get_session
from app.main import app
from app.models import (
    Cinema,
    City,
    Film,
    FilmCity,
    FilmRights,
    Organization,
    Pledge,
    Screen,
    ShowTime,
    SignInSession,
    User,
)
from app.show_times import open_show_time
from tests.factories import (
    NOW,
    add,
    make_city,
    make_film,
    make_screen,
    make_show,
    make_user,
    open_city,
    pledge,
)


@pytest.fixture
def client(db: Session):
    app.dependency_overrides[get_session] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def show(db: Session) -> ShowTime:
    return make_show(db, open_city(db, make_film(db), make_city(db)), cinema_minimum=150)


@pytest.fixture
def fan(db: Session) -> User:
    return make_user(db)


def signed_in(db: Session, user: User) -> dict:
    token = str(uuid.uuid4())
    add(
        db,
        SignInSession(
            user_id=user.id, token_hash=hash_token(token), expires_at=NOW + timedelta(days=1)
        ),
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def headers(db: Session, fan: User) -> dict:
    return signed_in(db, fan)


def ask(client: TestClient, show: ShowTime, seats, headers: dict):
    return client.post(
        "/v1/pledges", json={"show_time": str(show.id), "seats": seats}, headers=headers
    )


def counts(client: TestClient, pledge_id: str, headers: dict) -> tuple[int, int]:
    show_time = client.get(f"/v1/pledges/{pledge_id}", headers=headers).json()["show_time"]
    return show_time["seats_pledged"], show_time["fan_count"]


def test_fr_plg_02_a_new_pledge_waits_for_a_card_and_does_not_count(
    client: TestClient, db: Session, show: ShowTime, headers: dict
):
    pledge(db, show, 3)
    response = ask(client, show, 2, headers)
    assert response.status_code == 201, response.text
    body = response.json()
    assert (body["status"], body["seats"]) == ("pending_card", 2)
    wait = datetime.fromisoformat(body["card_due_at"]) - datetime.now(UTC)
    assert timedelta(minutes=29) < wait <= timedelta(minutes=30)
    assert counts(client, body["id"], headers) == (3, 1)

    # Once the card is saved (MVP item 6) it counts.
    db.get_one(Pledge, uuid.UUID(body["id"])).status = "active"
    db.flush()
    assert counts(client, body["id"], headers) == (5, 2)


def test_prices_are_per_seat_in_pence(client: TestClient, show: ShowTime, headers: dict):
    shown = ask(client, show, 2, headers).json()["show_time"]
    assert shown["ticket_price_minor"] == 1000
    assert shown["booking_fee_minor"] == 100
    assert shown["currency"] == "GBP"


@pytest.mark.parametrize("seats", [0, 7, -1])
def test_tc_08_seats_are_limited(client: TestClient, show: ShowTime, headers: dict, seats: int):
    assert ask(client, show, 6, headers).status_code == 201
    response = ask(client, show, seats, headers)
    assert response.status_code == 422
    assert response.json()["detail"] == {"code": "seat_limit"}


def test_pledging_again_while_waiting_changes_the_seats_and_restarts_the_time(
    client: TestClient, db: Session, show: ShowTime, fan: User, headers: dict
):
    nearly_due = NOW + timedelta(minutes=1)
    first = pledge(db, show, 2, user_id=fan.id, status="pending_card", card_due_at=nearly_due)
    again = ask(client, show, 5, headers).json()
    assert (again["id"], again["seats"]) == (str(first.id), 5)
    assert datetime.fromisoformat(again["card_due_at"]) > NOW + timedelta(minutes=29)


def test_a_pledge_without_a_card_expires_and_frees_the_fan(
    client: TestClient, db: Session, show: ShowTime, fan: User, headers: dict
):
    past = NOW - timedelta(seconds=1)
    old = pledge(db, show, 2, user_id=fan.id, status="pending_card", card_due_at=past)
    shown = client.get(f"/v1/pledges/{old.id}", headers=headers).json()
    assert (shown["status"], shown["card_due_at"]) == ("expired", None)
    assert client.get(f"/v1/show-times/{show.id}/pledge", headers=headers).status_code == 404

    new = ask(client, show, 3, headers).json()
    assert new["id"] != str(old.id)
    db.refresh(old)
    assert old.status == "expired"
    mine = client.get(f"/v1/show-times/{show.id}/pledge", headers=headers).json()
    assert mine["id"] == new["id"]


def test_a_pledge_with_a_card_is_never_changed_by_pledging_again(
    client: TestClient, db: Session, show: ShowTime, fan: User, headers: dict
):
    saved = pledge(db, show, 2, user_id=fan.id)
    response = ask(client, show, 6, headers)
    assert response.status_code == 409
    assert response.json()["detail"] == {"code": "already_pledged"}
    db.refresh(saved)
    assert (saved.seats, saved.status) == (2, "active")


def test_the_time_to_save_a_card_ends_with_the_pledge_deadline(
    client: TestClient, db: Session, headers: dict
):
    deadline = datetime.now(UTC) + timedelta(minutes=5)
    film_city = open_city(db, make_film(db), make_city(db), pledge_deadline_at=deadline)
    body = ask(client, make_show(db, film_city), 2, headers).json()
    assert datetime.fromisoformat(body["card_due_at"]) == deadline


@pytest.mark.parametrize(
    ("show_fields", "city_fields", "film_fields"),
    [
        ({"status": "booked"}, {}, {}),
        ({"status": "missed"}, {}, {}),
        ({"days": -1}, {}, {}),
        ({}, {"pledges_open_at": NOW + timedelta(days=1)}, {}),
        ({}, {"pledge_deadline_at": NOW - timedelta(minutes=1)}, {}),
        ({}, {"approved_at": None}, {}),
        ({}, {}, {"rights_confirmed": False}),
        ({}, {}, {"status": "draft"}),
    ],
)
def test_closed_show_times_take_no_pledges(
    client: TestClient, db: Session, headers: dict, show_fields, city_fields, film_fields
):
    film_city = open_city(db, make_film(db, **film_fields), make_city(db), **city_fields)
    response = ask(client, make_show(db, film_city, **show_fields), 2, headers)
    assert response.status_code == 409
    assert response.json()["detail"] == {"code": "show_closed"}


def test_only_the_fan_who_pledged_can_see_it(
    client: TestClient, db: Session, show: ShowTime, headers: dict
):
    path = f"/v1/pledges/{ask(client, show, 2, headers).json()['id']}"
    assert client.get(path, headers=headers).status_code == 200
    assert client.get(path, headers=signed_in(db, make_user(db))).status_code == 404
    assert client.get(path).status_code == 401
    assert ask(client, show, 2, {}).status_code == 401


def test_the_booking_fee_setting_is_copied_when_a_show_time_opens(db: Session):
    film_city = open_city(db, make_film(db), make_city(db), distributor_minimum=190)
    screen = make_screen(db, film_city.city_id)

    def open_one(fee: int | None, days: int) -> ShowTime:
        settings = get_settings().model_copy(update={"booking_fee_minor": fee})
        return open_show_time(
            db,
            settings,
            film_city,
            screen,
            NOW + timedelta(days=days),
            cinema_minimum=150,
            ticket_price_minor=1250,
        )

    first, later = open_one(150, 30), open_one(200, 31)
    db.refresh(first)
    assert (first.booking_fee_minor, later.booking_fee_minor) == (150, 200)
    assert (first.ticket_price_minor, first.currency) == (1250, "GBP")
    assert first.target_seats == 190
    with pytest.raises(RuntimeError, match="BOOKING_FEE_MINOR"):
        open_one(None, 32)


def test_two_taps_at_once_make_one_pledge(migrated: None):
    """Uses real, separate connections, so it commits its rows and removes them after."""
    with Session(get_engine()) as db:
        film_city = open_city(db, make_film(db), make_city(db))
        show, fan = make_show(db, film_city), make_user(db)
        headers = signed_in(db, fan)
        show_id, fan_id = show.id, fan.id
        city_id, film_id = film_city.city_id, film_city.film_id
        screen = db.get_one(Screen, show.screen_id)
        cinema = db.get_one(Cinema, screen.cinema_id)
        rights = db.scalars(select(FilmRights).where(FilmRights.film_id == film_id)).one()
        # In the order they can be deleted.
        made = [
            (SignInSession, SignInSession.user_id == fan_id),
            (Pledge, Pledge.user_id == fan_id),
            (User, User.id == fan_id),
            (ShowTime, ShowTime.id == show_id),
            (Screen, Screen.id == screen.id),
            (Cinema, Cinema.id == cinema.id),
            (FilmCity, FilmCity.film_id == film_id),
            (FilmRights, FilmRights.film_id == film_id),
            (Film, Film.id == film_id),
            (City, City.id == city_id),
            (Organization, Organization.id.in_([cinema.organization_id, rights.organization_id])),
        ]
        db.commit()
        try:
            barrier = threading.Barrier(4)
            results = []

            def tap(seats: int) -> None:
                barrier.wait()
                body = {"show_time": str(show_id), "seats": seats}
                results.append(TestClient(app).post("/v1/pledges", json=body, headers=headers))

            threads = [threading.Thread(target=tap, args=(n,)) for n in (1, 2, 3, 4)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            assert [r.status_code for r in results] == [201] * 4
            assert len({r.json()["id"] for r in results}) == 1
            query = select(func.count()).where(Pledge.user_id == fan_id)
            assert db.scalar(query) == 1
        finally:
            for model, condition in made:
                db.execute(delete(model).where(condition))
            db.commit()
