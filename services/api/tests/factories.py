"""Builds rows for tests. Slugs are random, so rows never clash with local data."""

import secrets
import uuid
from datetime import UTC, datetime, timedelta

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
    Screen,
    ShowTime,
    User,
)

NOW = datetime.now(UTC)


def add[T: Base](db: Session, row: T) -> T:
    db.add(row)
    db.flush()
    return row


def make_city(db: Session, name: str = "City", country_code: str = "GB") -> City:
    slug = f"test-{uuid.uuid4()}"
    return add(db, City(slug=slug, name=name, country_code=country_code, timezone="Europe/London"))


def make_film(db: Session, *, rights_confirmed: bool = True, **fields) -> Film:
    """A live film with UK rights."""
    values = {"title": "[FILM TITLE ONE]", "language": "ur", "status": "live"} | fields
    film = add(db, Film(slug=f"test-{uuid.uuid4()}", **values))
    distributor = add(db, Organization(type="distributor", name="[DISTRIBUTOR A]"))
    add(
        db,
        FilmRights(
            film_id=film.id,
            organization_id=distributor.id,
            country_code="GB",
            confirmed_at=NOW if rights_confirmed else None,
        ),
    )
    return film


def open_city(db: Session, film: Film, city: City, **fields) -> FilmCity:
    """Approved, with pledges open."""
    values = {
        "approved_at": NOW,
        "pledges_open_at": NOW - timedelta(days=1),
        "pledge_deadline_at": NOW + timedelta(days=19),
        "distributor_minimum": 10,
    } | fields
    return add(
        db,
        FilmCity(film_id=film.id, city_id=city.id, country_code=city.country_code, **values),
    )


def make_screen(db: Session, city_id: uuid.UUID) -> Screen:
    owner = add(db, Organization(type="cinema", name="[CINEMA A]"))
    cinema = add(db, Cinema(organization_id=owner.id, city_id=city_id, name="[CINEMA A]"))
    return add(db, Screen(cinema_id=cinema.id, name="Screen 4", seats=320))


def make_show(db: Session, film_city: FilmCity, *, days: int = 30, **fields) -> ShowTime:
    values = {
        "cinema_minimum": 100,
        "distributor_minimum": 10,
        "ticket_price_minor": 1000,
        "booking_fee_minor": 100,
        "currency": "GBP",
    } | fields
    screen = make_screen(db, film_city.city_id)
    return add(
        db,
        ShowTime(
            film_city_id=film_city.id,
            screen_id=screen.id,
            starts_at=NOW + timedelta(days=days),
            **values,
        ),
    )


def random_phone() -> str:
    return f"+447400{secrets.randbelow(10**6):06d}"


def make_user(db: Session) -> User:
    return add(db, User(phone_e164=random_phone(), phone_verified_at=NOW))


def pledge(db: Session, show_time: ShowTime, seats: int, **fields) -> Pledge:
    values = {"user_id": make_user(db).id, "status": "active"} | fields
    if values["status"] == "pending_card":
        values = {"card_due_at": NOW + timedelta(minutes=30)} | values
    return add(db, Pledge(show_time_id=show_time.id, seats=seats, **values))
