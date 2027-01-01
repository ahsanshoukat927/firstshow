"""Rules the database itself must enforce, whatever the application code does."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Base, Film, FilmCity, Pledge, Presave, ShowTime, User
from tests.factories import add, make_city, make_film, make_show, make_user, open_city
from tests.factories import pledge as make_pledge


def rejects(db: Session, row: Base, constraint: str) -> None:
    with pytest.raises(IntegrityError, match=constraint), db.begin_nested():
        db.add(row)
        db.flush()


@pytest.fixture
def film_city(db: Session) -> FilmCity:
    return open_city(db, make_film(db), make_city(db))


@pytest.fixture
def show_time(db: Session, film_city: FilmCity) -> ShowTime:
    return make_show(db, film_city, cinema_minimum=150, distributor_minimum=190)


def test_tc_09_target_is_the_higher_minimum(db: Session, film_city: FilmCity, show_time: ShowTime):
    assert show_time.target_seats == 190
    quieter = make_show(db, film_city, cinema_minimum=80, distributor_minimum=50)
    assert quieter.target_seats == 80


@pytest.mark.parametrize(
    "column", ["cinema_minimum", "distributor_minimum", "ticket_price_minor", "booking_fee_minor"]
)
def test_target_and_prices_are_fixed_once_a_show_time_is_open(
    db: Session, show_time: ShowTime, column: str
):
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
        film_id=add(db, Film(slug="test-no-rights", title="[FILM TITLE SIX]", language="ur")).id,
        city_id=film_city.city_id,
        country_code="GB",
        distributor_minimum=100,
    )
    rejects(db, no_rights, "fk_film_cities_film_id_country_code")

    # UK rights don't open a Canadian city, even if it is labelled GB.
    abroad = FilmCity(
        film_id=film_city.film_id,
        city_id=make_city(db, country_code="CA").id,
        country_code="GB",
        distributor_minimum=100,
    )
    rejects(db, abroad, "fk_film_cities_city_id_country_code")


def test_tc_08_a_pledge_is_1_to_6_seats(db: Session, show_time: ShowTime):
    make_pledge(db, show_time, 6)
    for seats in (0, 7):
        pledge = Pledge(
            user_id=make_user(db).id, show_time_id=show_time.id, seats=seats, status="active"
        )
        rejects(db, pledge, "ck_pledges_seats")


@pytest.mark.parametrize("ended", ["cancelled", "expired"])
def test_a_fan_has_one_live_pledge_per_show_time(db: Session, show_time: ShowTime, ended: str):
    fan = make_user(db)
    first = make_pledge(db, show_time, 4, user_id=fan.id, status="pending_card")
    second = Pledge(user_id=fan.id, show_time_id=show_time.id, seats=4, status="active")
    rejects(db, second, "uq_pledges_live")

    first.status = ended
    db.flush()
    make_pledge(db, show_time, 2, user_id=fan.id)


def test_a_pledge_waiting_for_a_card_needs_a_deadline(db: Session, show_time: ShowTime):
    waiting = Pledge(user_id=make_user(db).id, show_time_id=show_time.id, seats=2)
    rejects(db, waiting, "ck_pledges_card_due_at")


def test_tc_07_a_film_is_presaved_once_per_fan(db: Session, film_city: FilmCity):
    fan = make_user(db)
    where = {"user_id": fan.id, "film_id": film_city.film_id, "city_id": film_city.city_id}
    add(db, Presave(**where, format="cinema"))
    rejects(db, Presave(**where, format="either"), "uq_presaves_user_id_film_id")


def test_phone_and_email_formats(db: Session):
    add(db, User(phone_e164="+447700900123"))
    rejects(db, User(phone_e164="07700 900123"), "ck_users_phone_e164")
    rejects(db, User(email="Fan@example.com"), "ck_users_email")
