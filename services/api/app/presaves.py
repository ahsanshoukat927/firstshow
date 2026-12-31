"""Pre-saving films (FR-FILM-03)."""

from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.auth import CurrentUser
from app.db import get_session
from app.films import visible_films
from app.models import City, Film, Presave

router = APIRouter(tags=["pre-saves"])
DbSession = Annotated[Session, Depends(get_session)]


class PresaveIn(BaseModel):
    film: str
    city: str
    format: Literal["cinema", "streaming", "either"]
    alerts: bool


class PresaveOut(BaseModel):
    city: str
    format: Literal["cinema", "streaming", "either"]
    alerts: bool


@router.get("/presaves/{film}", responses={404: {"description": "Not pre-saved"}})
def get_presave(film: str, user: CurrentUser, db: DbSession) -> PresaveOut:
    row = db.execute(
        select(City.slug, Presave.format, Presave.alerts_channel)
        .join(City, City.id == Presave.city_id)
        .join(Film, Film.id == Presave.film_id)
        .where(Film.slug == film, Presave.user_id == user.id)
    ).first()
    if row is None:
        raise HTTPException(404, "Not pre-saved")
    return PresaveOut(city=row.slug, format=row.format, alerts=row.alerts_channel is not None)


@router.post("/presaves")
def presave(body: PresaveIn, user: CurrentUser, db: DbSession) -> PresaveOut:
    """Pre-saving again changes the choices. It never counts twice (TC-07)."""
    film_id = db.scalar(visible_films().with_only_columns(Film.id).where(Film.slug == body.film))
    city_id = db.scalar(select(City.id).where(City.slug == body.city))
    if film_id is None or city_id is None:
        raise HTTPException(404, "Film or city not found")

    channel = "whatsapp" if user.phone_verified_at else "email"
    choices = {
        "city_id": city_id,
        "format": body.format,
        "alerts_agreed_at": datetime.now(UTC) if body.alerts else None,
        "alerts_channel": channel if body.alerts else None,
    }
    db.execute(
        insert(Presave)
        .values(user_id=user.id, film_id=film_id, **choices)
        .on_conflict_do_update(
            index_elements=["user_id", "film_id"], set_=choices | {"updated_at": datetime.now(UTC)}
        )
    )
    db.commit()
    return PresaveOut(city=body.city, format=body.format, alerts=body.alerts)
