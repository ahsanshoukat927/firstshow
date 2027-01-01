"""Opening show times. The cinema and admin tools (MVP items 8 and 9) will call this."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.config import Settings
from app.models import FilmCity, Screen, ShowTime

# BOOKING_FEE_MINOR is one amount in pence, so only the UK can open for now.
CURRENCIES = {"GB": "GBP"}


def open_show_time(
    session: Session,
    settings: Settings,
    film_city: FilmCity,
    screen: Screen,
    starts_at: datetime,
    *,
    cinema_minimum: int,
    ticket_price_minor: int,
) -> ShowTime:
    """Copies today's distributor minimum and booking fee. Neither changes afterwards."""
    if settings.booking_fee_minor is None:
        raise RuntimeError("Set BOOKING_FEE_MINOR before opening show times.")
    show_time = ShowTime(
        film_city_id=film_city.id,
        screen_id=screen.id,
        starts_at=starts_at,
        cinema_minimum=cinema_minimum,
        distributor_minimum=film_city.distributor_minimum,
        ticket_price_minor=ticket_price_minor,
        booking_fee_minor=settings.booking_fee_minor,
        currency=CURRENCIES[film_city.country_code],
    )
    session.add(show_time)
    session.flush()
    return show_time
