from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app
from app.models import Presave
from tests.factories import (
    NOW,
    add,
    make_city,
    make_film,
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


def films_in(client: TestClient, city, **params) -> list[dict]:
    response = client.get("/v1/films", params={"city": city.slug, **params})
    assert response.status_code == 200, response.text
    return response.json()


def test_tc_05_films_are_filtered_by_city_and_language(client: TestClient, db: Session):
    here, elsewhere = make_city(db), make_city(db)
    urdu = make_film(db, language="ur", release_date=NOW.date() + timedelta(days=9))
    hindi = make_film(db, language="hi", release_date=NOW.date() + timedelta(days=2))
    other_city = make_film(db)
    for film, city in ((urdu, here), (hindi, here), (other_city, elsewhere)):
        open_city(db, film, city)

    assert [f["slug"] for f in films_in(client, here)] == [hindi.slug, urdu.slug]
    assert [f["slug"] for f in films_in(client, here, lang="ur")] == [urdu.slug]
    assert films_in(client, here, lang="pa") == []
    assert client.get("/v1/films", params={"city": here.slug, "lang": "xx"}).status_code == 422


def test_only_approved_films_with_confirmed_rights_are_public(client: TestClient, db: Session):
    city = make_city(db)
    draft = make_film(db, status="draft")
    waiting_for_rights = make_film(db, rights_confirmed=False)
    not_approved = make_film(db)
    open_city(db, draft, city)
    open_city(db, waiting_for_rights, city)
    open_city(db, not_approved, city, approved_at=None)

    assert films_in(client, city) == []
    assert city.slug not in [c["slug"] for c in client.get("/v1/cities").json()]
    for film in (draft, waiting_for_rights, not_approved):
        assert client.get(f"/v1/films/{film.slug}").status_code == 404

    open_city(db, make_film(db), city)
    assert city.slug in [c["slug"] for c in client.get("/v1/cities").json()]


def test_tc_12_only_active_unflagged_pledges_are_counted(client: TestClient, db: Session):
    city, film = make_city(db), make_film(db)
    show = make_show(db, open_city(db, film, city), cinema_minimum=150)
    pledge(db, show, 6)
    pledge(db, show, 3)
    pledge(db, show, 5, flagged_at=NOW)
    pledge(db, show, 5, status="cancelled")
    pledge(db, show, 5, status="pending_card")

    [listed] = films_in(client, city)
    closest = listed["closest_show_time"]
    assert (closest["seats_pledged"], closest["fan_count"], closest["target_seats"]) == (9, 2, 150)
    assert client.get(f"/v1/films/{film.slug}").json()["demand"]["verified_fans"] == 2


def test_the_closest_show_time_is_by_share_of_target(client: TestClient, db: Session):
    city, film = make_city(db), make_film(db)
    film_city = open_city(db, film, city)
    more_seats = make_show(db, film_city, days=30, cinema_minimum=100)
    nearer_target = make_show(db, film_city, days=31, cinema_minimum=10)
    empty = make_show(db, film_city, days=29, cinema_minimum=10)
    for _ in range(2):
        pledge(db, more_seats, 6)
    pledge(db, nearer_target, 5)

    film_page = client.get(f"/v1/films/{film.slug}", params={"city": city.slug}).json()
    assert film_page["closest_show_time"]["id"] == str(nearer_target.id)
    assert [(s["id"], s["seats_pledged"]) for s in film_page["show_times"]] == [
        (str(empty.id), 0),
        (str(more_seats.id), 12),
        (str(nearer_target.id), 5),
    ]


def test_a_booked_show_is_the_closest_only_when_none_is_open(client: TestClient, db: Session):
    city, film = make_city(db), make_film(db)
    film_city = open_city(db, film, city)
    booked = make_show(db, film_city, days=20, status="booked")
    [listed] = films_in(client, city)
    assert (listed["is_booked"], listed["closest_show_time"]["id"]) == (True, str(booked.id))

    still_open = make_show(db, film_city, days=30)
    [listed] = films_in(client, city)
    assert (listed["is_booked"], listed["closest_show_time"]["id"]) == (True, str(still_open.id))


@pytest.mark.parametrize(
    ("city_fields", "show_fields"),
    [
        ({"pledges_open_at": None}, {}),
        ({"pledges_open_at": NOW + timedelta(days=5)}, {}),
        ({"pledge_deadline_at": NOW - timedelta(hours=1)}, {}),
        ({}, {"days": -1}),
        ({}, {"status": "missed"}),
        ({}, {"status": "cancelled"}),
    ],
)
def test_show_times_closed_to_pledges_are_left_out(
    client: TestClient, db: Session, city_fields: dict, show_fields: dict
):
    city = make_city(db)
    make_show(db, open_city(db, make_film(db), city, **city_fields), **show_fields)
    [listed] = films_in(client, city)
    assert listed["closest_show_time"] is None
    opens_later = (city_fields.get("pledges_open_at") or NOW) > NOW
    assert (listed["pledges_open_at"] is not None) == opens_later


def test_demand_counts_each_verified_fan_once_across_the_country(client: TestClient, db: Session):
    one, two = make_city(db), make_city(db)
    film = make_film(db)
    show = make_show(db, open_city(db, film, one))
    open_city(db, film, two)
    pledger, saver, email_only = (make_user(db) for _ in range(3))
    email_only.phone_verified_at = None
    email_only.email, email_only.email_verified_at = "fan@example.com", NOW
    pledge(db, show, 2, user_id=pledger.id)
    for user, city in ((pledger, one), (saver, two), (email_only, two)):
        add(db, Presave(user_id=user.id, film_id=film.id, city_id=city.id, format="cinema"))

    film_page = client.get(f"/v1/films/{film.slug}", params={"city": one.slug}).json()
    assert film_page["demand"] == {"verified_fans": 2, "cities": 2}


def test_tc_06_no_forecast_and_no_fan_details_are_returned(client: TestClient, db: Session):
    film = make_film(db)
    pledge(db, make_show(db, open_city(db, film, make_city(db))), 2)
    body = client.get(f"/v1/films/{film.slug}").text
    for word in ("score", "forecast", "chance", "+44", "user"):
        assert word not in body


def test_a_film_that_is_not_in_the_city_is_not_found(client: TestClient, db: Session):
    film = make_film(db)
    open_city(db, film, make_city(db))
    assert client.get(f"/v1/films/{film.slug}").status_code == 200
    params = {"city": make_city(db).slug}
    assert client.get(f"/v1/films/{film.slug}", params=params).status_code == 404
    assert client.get("/v1/films/no-such-film").status_code == 404
