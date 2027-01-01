"""Pledging seats (FR-PLG-01, FR-PLG-02). app/cards.py saves the card."""

import uuid
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, StrictInt
from sqlalchemy import exists, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.auth import CurrentUser, problem
from app.db import get_session
from app.films import CityOut, ShowTimeOut, load_show_times, takes_pledges, visible_films
from app.models import LIVE_PLEDGE, City, Film, FilmCity, PaymentMethod, Pledge, ShowTime

router = APIRouter(tags=["pledges"])
DbSession = Annotated[Session, Depends(get_session)]

MAX_SEATS = 6
CARD_TIME = timedelta(minutes=30)


class PledgeIn(BaseModel):
    show_time: uuid.UUID
    seats: StrictInt


class CardOut(BaseModel):
    """All a fan is ever shown of a saved card."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand: str
    last4: str


class PledgeOut(BaseModel):
    id: uuid.UUID
    # A pledge counts only when active, which means its card is saved.
    status: Literal["pending_card", "active", "cancelled", "expired"]
    seats: int
    # Set only while the card is still to be saved.
    card_due_at: datetime | None
    created_at: datetime
    film_slug: str
    film_title: str
    release_date: date | None
    city: CityOut
    pledge_deadline_at: datetime | None
    show_time: ShowTimeOut
    # The card this pledge is charged to if the show is booked.
    card: CardOut | None
    # While waiting for a card: one saved for another pledge, which this one can use too.
    reusable_card: CardOut | None


def card_is_needed():
    """Whether a live pledge may still be charged to the card. If not, it is removed."""
    return exists().where(
        Pledge.payment_method_id == PaymentMethod.id,
        Pledge.status == "active",
        ShowTime.id == Pledge.show_time_id,
        ShowTime.status.in_(("open", "booked")),
    )


def lock_open_show(db: Session, show_time_id: uuid.UUID, at: datetime):
    """Its deadline, or None if it took no pledges then.

    The lock stops the show time being booked or closed halfway through.
    """
    return db.execute(
        visible_films()
        .join(ShowTime, ShowTime.film_city_id == FilmCity.id)
        .with_only_columns(FilmCity.pledge_deadline_at)
        .where(ShowTime.id == show_time_id, takes_pledges(at))
        .with_for_update(read=True, of=ShowTime)
    ).first()


def describe(db: Session, pledge: Pledge, now: datetime) -> PledgeOut:
    film, film_city, city = db.execute(
        select(Film, FilmCity, City)
        .join(FilmCity, FilmCity.film_id == Film.id)
        .join(City, City.id == FilmCity.city_id)
        .join(ShowTime, ShowTime.film_city_id == FilmCity.id)
        .where(ShowTime.id == pledge.show_time_id)
    ).one()
    [(_, show_time)] = load_show_times(db, ShowTime.id == pledge.show_time_id)
    waiting = pledge.status == "pending_card"
    lapsed = waiting and pledge.card_due_at <= now
    card = pledge.payment_method_id and db.get(PaymentMethod, pledge.payment_method_id)
    reusable = None
    if waiting and not lapsed:
        reusable = db.scalar(
            select(PaymentMethod)
            .where(PaymentMethod.user_id == pledge.user_id, card_is_needed())
            .order_by(PaymentMethod.created_at.desc(), PaymentMethod.id.desc())
            .limit(1)
        )
    return PledgeOut(
        id=pledge.id,
        status="expired" if lapsed else pledge.status,
        seats=pledge.seats,
        card_due_at=pledge.card_due_at if waiting and not lapsed else None,
        created_at=pledge.created_at,
        film_slug=film.slug,
        film_title=film.title,
        release_date=film.release_date,
        city=CityOut.model_validate(city),
        pledge_deadline_at=film_city.pledge_deadline_at,
        show_time=show_time,
        card=CardOut.model_validate(card) if card else None,
        reusable_card=CardOut.model_validate(reusable) if reusable else None,
    )


@router.post("/pledges", status_code=201)
def create_pledge(body: PledgeIn, user: CurrentUser, db: DbSession) -> PledgeOut:
    """Waits for a card, and counts only once it is saved.

    Pledging again while waiting changes the seats and restarts the time.
    """
    if not 1 <= body.seats <= MAX_SEATS:
        raise problem(422, "seat_limit")
    now = datetime.now(UTC)
    open_show = lock_open_show(db, body.show_time, now)
    if open_show is None:
        raise problem(409, "show_closed")

    db.execute(
        update(Pledge)
        .where(
            Pledge.user_id == user.id,
            Pledge.show_time_id == body.show_time,
            Pledge.status == "pending_card",
            Pledge.card_due_at <= now,
        )
        .values(status="expired", updated_at=now)
    )
    # Never past the deadline, when the show time stops taking pledges.
    due_at = min(now + CARD_TIME, open_show.pledge_deadline_at or datetime.max.replace(tzinfo=UTC))
    choices = {"seats": body.seats, "card_due_at": due_at}
    pledge_id = db.scalar(
        insert(Pledge)
        .values(user_id=user.id, show_time_id=body.show_time, **choices)
        .on_conflict_do_update(
            index_elements=["user_id", "show_time_id"],
            index_where=LIVE_PLEDGE,
            set_=choices | {"updated_at": now},
            # An active pledge has a card, so it is never changed here.
            where=Pledge.status == "pending_card",
        )
        .returning(Pledge.id)
    )
    if pledge_id is None:
        raise problem(409, "already_pledged")
    db.commit()
    return describe(db, db.get_one(Pledge, pledge_id, populate_existing=True), now)


@router.get("/pledges/{pledge_id}")
def get_pledge(pledge_id: uuid.UUID, user: CurrentUser, db: DbSession) -> PledgeOut:
    pledge = db.scalar(select(Pledge).where(Pledge.id == pledge_id, Pledge.user_id == user.id))
    if pledge is None:
        # The same for another fan's pledge, so ids can't be tested.
        raise problem(404, "not_found")
    return describe(db, pledge, datetime.now(UTC))


@router.get("/show-times/{show_time_id}/pledge")
def get_my_pledge(show_time_id: uuid.UUID, user: CurrentUser, db: DbSession) -> PledgeOut:
    """The fan's live pledge for a show time, if there is one."""
    now = datetime.now(UTC)
    pledge = db.scalar(
        select(Pledge).where(
            Pledge.user_id == user.id, Pledge.show_time_id == show_time_id, LIVE_PLEDGE
        )
    )
    if pledge is None or (pledge.status == "pending_card" and pledge.card_due_at <= now):
        raise problem(404, "not_found")
    return describe(db, pledge, now)
