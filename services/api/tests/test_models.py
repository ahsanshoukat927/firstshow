"""Rules the database itself must enforce, whatever the application code does."""

import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    Base,
    Cinema,
    City,
    Film,
    FilmCity,
    FilmRights,
    Organization,
    Pledge,
    Presave,
    Screen,
    ShowTime,
    User,
)


def add[T: Base](db: Session, row: T) -> T:
    db.add(row)
    db.flush()
    return row


def rejects(db: Session, row: Base, constraint: str) -> None:
    with pytest.raises(IntegrityError, match=constraint), db.begin_nested():
        db.add(row)
        db.flush()


def make_city(db: Session, country_code: str = "GB") -> City:
    slug = f"test-{uuid.uuid4()}"
    return add(
        db, City(slug=slug, name="City", country_code=country_code, timezone="Europe/London")
    )


def make_film(db: Session) -> Film:
    return add(db, Film(slug=f"test-{uuid.uuid4()}", title="[FILM TITLE ONE]", language="ur"))


def make_user(db: Session) -> User:
    return add(db, User(email=f"{uuid.uuid4()}@example.com"))


@pytest.fixture
def film_city(db: Session) -> FilmCity:
    """A film with UK rights, added to a UK city."""
    film, city = make_film(db), make_city(db)
    distributor = add(db, Organization(type="distributor", name="[DISTRIBUTOR A]"))
    add(db, FilmRights(film_id=film.id, organization_id=distributor.id, country_code="GB"))
    return add(
        db,
        FilmCity(film_id=film.id, city_id=city.id, country_code="GB", distributor_minimum=100),
    )


@pytest.fixture
def screen(db: Session, film_city: FilmCity) -> Screen:
    owner = add(db, Organization(type="cinema", name="[CINEMA A]"))
    cinema = add(db, Cinema(organization_id=owner.id, city_id=film_city.city_id, name="[CINEMA A]"))
    return add(db, Screen(cinema_id=cinema.id, name="Screen 4", seats=320))


@pytest.fixture
def show_time(db: Session, film_city: FilmCity, screen: Screen) -> ShowTime:
    return add(
        db,
        ShowTime(
            film_city_id=film_city.id,
            screen_id=screen.id,
            starts_at=datetime(2027, 3, 13, 19, 30, tzinfo=UTC),
            cinema_minimum=150,
            distributor_minimum=190,
        ),
    )


def test_tc_09_target_is_the_higher_minimum(db: Session, show_time: ShowTime):
    assert show_time.target_seats == 190
    quieter = add(
        db,
        ShowTime(
            film_city_id=show_time.film_city_id,
            screen_id=show_time.screen_id,
            starts_at=datetime(2027, 3, 14, 15, 0, tzinfo=UTC),
            cinema_minimum=80,
            distributor_minimum=50,
        ),
    )
    assert quieter.target_seats == 80


@pytest.mark.parametrize("column", ["cinema_minimum", "distributor_minimum"])
def test_minimums_are_fixed_once_a_show_time_is_open(db: Session, show_time: ShowTime, column: str):
    with pytest.raises(IntegrityError, match="cannot change"), db.begin_nested():
        setattr(show_time, column, 500)
        db.flush()


def test_an_open_show_time_can_still_be_booked(db: Session, show_time: ShowTime):
    show_time.status = "booked"
    db.flush()
    db.refresh(show_time)
    assert (show_time.status, show_time.target_seats) == ("booked", 190)


def test_changing_the_city_minimum_leaves_open_show_times_alone(
    db: Session, film_city: FilmCity, show_time: ShowTime
):
    film_city.distributor_minimum = 300
    db.flush()
    db.refresh(show_time)
    assert show_time.target_seats == 190


def test_a_city_needs_film_rights_in_its_country(db: Session, film_city: FilmCity):
    no_rights = FilmCity(
        film_id=make_film(db).id,
        city_id=film_city.city_id,
        country_code="GB",
        distributor_minimum=100,
    )
    rejects(db, no_rights, "fk_film_cities_film_id_country_code")

    # UK rights don't open a Canadian city, even if it is labelled GB.
    abroad = FilmCity(
        film_id=film_city.film_id,
        city_id=make_city(db, "CA").id,
        country_code="GB",
        distributor_minimum=100,
    )
    rejects(db, abroad, "fk_film_cities_city_id_country_code")


def test_tc_08_a_pledge_is_1_to_6_seats(db: Session, show_time: ShowTime):
    add(db, Pledge(user_id=make_user(db).id, show_time_id=show_time.id, seats=6))
    for seats in (0, 7):
        pledge = Pledge(user_id=make_user(db).id, show_time_id=show_time.id, seats=seats)
        rejects(db, pledge, "ck_pledges_seats")


def test_a_fan_has_one_live_pledge_per_show_time(db: Session, show_time: ShowTime):
    fan = make_user(db)
    first = add(db, Pledge(user_id=fan.id, show_time_id=show_time.id, seats=4))
    second = Pledge(user_id=fan.id, show_time_id=show_time.id, seats=4)
    rejects(db, second, "uq_pledges_live")

    first.status = "cancelled"
    db.flush()
    add(db, Pledge(user_id=fan.id, show_time_id=show_time.id, seats=2))


def test_tc_07_a_film_is_presaved_once_per_fan(db: Session, film_city: FilmCity):
    fan = make_user(db)
    where = {"user_id": fan.id, "film_id": film_city.film_id, "city_id": film_city.city_id}
    add(db, Presave(**where, format="cinema"))
    rejects(db, Presave(**where, format="either"), "uq_presaves_user_id_film_id")


def test_phone_and_email_formats(db: Session):
    add(db, User(phone_e164="+447700900123"))
    rejects(db, User(phone_e164="07700 900123"), "ck_users_phone_e164")
    rejects(db, User(email="Fan@example.com"), "ck_users_email")
