"""Public film pages: Discover and one film. Measured demand only, never a forecast."""

import uuid
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, date, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import and_, func, or_, select, union
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import (
    Cinema,
    City,
    Film,
    FilmCity,
    FilmRights,
    Pledge,
    Presave,
    Screen,
    ShowTime,
    User,
)

router = APIRouter(tags=["films"])

DbSession = Annotated[Session, Depends(get_session)]
Language = Literal["ur", "hi", "pa"]

# The only pledges that count toward a target (BRU-04).
COUNTED = and_(Pledge.status == "active", Pledge.flagged_at.is_(None))


class CityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    name: str
    country_code: str
    timezone: str


class ShowTimeOut(BaseModel):
    id: uuid.UUID
    starts_at: datetime
    cinema: str
    # Open show times take pledges. Booked ones have reached their target.
    # Missed and cancelled ones are only shown to fans who pledged.
    status: Literal["open", "booked", "missed", "cancelled"]
    target_seats: int
    seats_pledged: int
    fan_count: int
    # Per seat, including VAT.
    ticket_price_minor: int
    booking_fee_minor: int
    currency: str


class FilmSummary(BaseModel):
    slug: str
    title: str
    language: Language
    genres: list[str]
    release_date: date | None
    poster_url: str | None
    # Set only while pledges have not opened yet.
    pledges_open_at: datetime | None
    is_booked: bool
    # The open show time nearest its target. If none is open, the next booked one.
    closest_show_time: ShowTimeOut | None


class Demand(BaseModel):
    """Fans with a verified phone who pre-saved or pledged, in the city's country."""

    verified_fans: int
    cities: int


class FilmDetail(FilmSummary):
    runtime_minutes: int | None
    director: str | None
    cast_names: list[str]
    trailer_url: str | None
    city: CityOut
    pledge_deadline_at: datetime | None
    demand: Demand
    show_times: list[ShowTimeOut]


def visible_films():
    """Live films, in cities the distributor approved, in countries with confirmed rights."""
    return (
        select(Film, FilmCity, City)
        .join(FilmCity, FilmCity.film_id == Film.id)
        .join(City, City.id == FilmCity.city_id)
        .join(
            FilmRights,
            and_(
                FilmRights.film_id == Film.id,
                FilmRights.country_code == FilmCity.country_code,
            ),
        )
        .where(
            Film.status == "live",
            FilmCity.approved_at.is_not(None),
            FilmRights.confirmed_at.is_not(None),
        )
    )


def takes_pledges(now: datetime):
    return and_(
        ShowTime.status == "open",
        ShowTime.starts_at > now,
        FilmCity.pledges_open_at <= now,
        or_(FilmCity.pledge_deadline_at.is_(None), FilmCity.pledge_deadline_at > now),
    )


def load_show_times(session: Session, *conditions) -> list[tuple[uuid.UUID, ShowTimeOut]]:
    """Each with its film city's id, soonest first."""
    rows = session.execute(
        select(
            ShowTime,
            Cinema.name,
            func.coalesce(func.sum(Pledge.seats), 0),
            # A fan has one live pledge per show time, so this is also the number of fans.
            func.count(Pledge.id),
        )
        .join(FilmCity, FilmCity.id == ShowTime.film_city_id)
        .join(Screen, Screen.id == ShowTime.screen_id)
        .join(Cinema, Cinema.id == Screen.cinema_id)
        .outerjoin(Pledge, and_(Pledge.show_time_id == ShowTime.id, COUNTED))
        .where(*conditions)
        .group_by(ShowTime.id, Cinema.name)
        .order_by(ShowTime.starts_at, ShowTime.id)
    )
    return [
        (
            show_time.film_city_id,
            ShowTimeOut(
                id=show_time.id,
                starts_at=show_time.starts_at,
                cinema=cinema,
                status=show_time.status,
                target_seats=show_time.target_seats,
                seats_pledged=seats_pledged,
                fan_count=fan_count,
                ticket_price_minor=show_time.ticket_price_minor,
                booking_fee_minor=show_time.booking_fee_minor,
                currency=show_time.currency,
            ),
        )
        for show_time, cinema, seats_pledged, fan_count in rows
    ]


def get_show_times(
    session: Session, film_city_ids: Iterable[uuid.UUID], now: datetime
) -> dict[uuid.UUID, list[ShowTimeOut]]:
    """Upcoming show times that are booked or taking pledges, soonest first."""
    result = defaultdict(list)
    for film_city_id, show_time in load_show_times(
        session,
        ShowTime.film_city_id.in_(film_city_ids),
        ShowTime.starts_at > now,
        or_(ShowTime.status == "booked", takes_pledges(now)),
    ):
        result[film_city_id].append(show_time)
    return result


def closest_to_target(show_times: list[ShowTimeOut]) -> ShowTimeOut | None:
    """Expects the soonest first. The soonest wins a tie."""
    open_ones = [s for s in show_times if s.status == "open"]
    if not open_ones:
        return show_times[0] if show_times else None
    return max(open_ones, key=lambda s: min(1, s.seats_pledged / s.target_seats))


def summarise(
    film: Film, film_city: FilmCity, show_times: list[ShowTimeOut], now: datetime
) -> FilmSummary:
    opens_at = film_city.pledges_open_at
    return FilmSummary(
        slug=film.slug,
        title=film.title,
        language=film.language,
        genres=film.genres,
        release_date=film.release_date,
        poster_url=film.poster_url,
        pledges_open_at=opens_at if opens_at and opens_at > now else None,
        is_booked=any(s.status == "booked" for s in show_times),
        closest_show_time=closest_to_target(show_times),
    )


def get_demand(session: Session, film_id: uuid.UUID, country_code: str) -> Demand:
    presaves = select(Presave.user_id, Presave.city_id).where(Presave.film_id == film_id)
    pledges = (
        select(Pledge.user_id, FilmCity.city_id)
        .join(ShowTime, ShowTime.id == Pledge.show_time_id)
        .join(FilmCity, FilmCity.id == ShowTime.film_city_id)
        .where(FilmCity.film_id == film_id, COUNTED)
    )
    fans = union(presaves, pledges).subquery()
    verified_fans, cities = session.execute(
        select(func.count(fans.c.user_id.distinct()), func.count(fans.c.city_id.distinct()))
        .join(User, User.id == fans.c.user_id)
        .join(City, City.id == fans.c.city_id)
        .where(User.phone_verified_at.is_not(None), City.country_code == country_code)
    ).one()
    return Demand(verified_fans=verified_fans, cities=cities)


@router.get("/cities")
def list_cities(session: DbSession) -> list[CityOut]:
    """Cities where fans can see at least one film."""
    city_ids = visible_films().with_only_columns(City.id)
    cities = session.scalars(select(City).where(City.id.in_(city_ids)).order_by(City.name))
    return [CityOut.model_validate(city) for city in cities]


@router.get("/films")
def list_films(session: DbSession, city: str, lang: Language | None = None) -> list[FilmSummary]:
    """Films fans can see in a city, next release first (FR-FILM-01)."""
    now = datetime.now(UTC)
    query = visible_films().where(City.slug == city)
    if lang:
        query = query.where(Film.language == lang)
    rows = session.execute(
        query.order_by(Film.release_date.asc().nulls_last(), Film.title, Film.id)
    ).all()
    show_times = get_show_times(session, [film_city.id for _, film_city, _ in rows], now)
    return [
        summarise(film, film_city, show_times.get(film_city.id, []), now)
        for film, film_city, _ in rows
    ]


@router.get("/films/{slug}", responses={404: {"description": "Not showing in this city"}})
def get_film(session: DbSession, slug: str, city: str | None = None) -> FilmDetail:
    """One film in one city (FR-FILM-02). Without a city, the first one by name."""
    now = datetime.now(UTC)
    query = visible_films().where(Film.slug == slug)
    if city:
        query = query.where(City.slug == city)
    row = session.execute(query.order_by(City.name).limit(1)).first()
    if row is None:
        raise HTTPException(404, "Film not found in this city")
    film, film_city, place = row
    show_times = get_show_times(session, [film_city.id], now).get(film_city.id, [])
    return FilmDetail(
        **summarise(film, film_city, show_times, now).model_dump(),
        runtime_minutes=film.runtime_minutes,
        director=film.director,
        cast_names=film.cast_names,
        trailer_url=film.trailer_url,
        city=CityOut.model_validate(place),
        pledge_deadline_at=film_city.pledge_deadline_at,
        demand=get_demand(session, film.id, film_city.country_code),
        show_times=show_times,
    )
