"""Fake films, fans and pledges for local use only.

Each run deletes the sample rows loaded before and loads fresh ones, dated from today.
Rows you added yourself are kept, except pledges and show times that use sample ones.

Run: uv run --directory services/api python -m app.sample_data
"""

from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import delete, make_url, or_, select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db import Base, get_engine
from app.models import (
    Cinema,
    City,
    Film,
    FilmCity,
    FilmRights,
    Organization,
    PaymentMethod,
    Pledge,
    Presave,
    Screen,
    ShowTime,
    SignInSession,
    User,
)
from app.show_times import open_show_time

TIMEZONE = "Europe/London"
TUESDAY, FRIDAY, SATURDAY, SUNDAY = 1, 4, 5, 6

# Reset finds sample rows by these. Nothing can be sent to a .invalid address.
SLUG_PREFIX = "sample-"
NAME_PREFIX = "[SAMPLE] "
EMAIL_DOMAIN = "@sample.invalid"


def check_is_local(settings: Settings) -> None:
    url = make_url(settings.database_url.get_secret_value())
    on_this_computer = url.host in ("127.0.0.1", "localhost") and not url.query
    if settings.app_env != "local" or not on_this_computer:
        raise SystemExit(
            "Sample data not loaded. It needs APP_ENV=local and a database on this computer."
        )


def reset(session: Session) -> None:
    def ids(column, condition):
        return select(column).where(condition)

    films = ids(Film.id, Film.slug.startswith(SLUG_PREFIX))
    users = ids(User.id, User.email.endswith(EMAIL_DOMAIN))
    organizations = ids(Organization.id, Organization.name.startswith(NAME_PREFIX))
    cinemas = ids(Cinema.id, Cinema.organization_id.in_(organizations))
    screens = ids(Screen.id, Screen.cinema_id.in_(cinemas))
    film_cities = ids(FilmCity.id, FilmCity.film_id.in_(films))
    is_sample_show = or_(ShowTime.film_city_id.in_(film_cities), ShowTime.screen_id.in_(screens))
    show_times = ids(ShowTime.id, is_sample_show)

    for model, condition in (
        (Pledge, or_(Pledge.show_time_id.in_(show_times), Pledge.user_id.in_(users))),
        (Presave, or_(Presave.film_id.in_(films), Presave.user_id.in_(users))),
        (ShowTime, is_sample_show),
        (FilmCity, FilmCity.film_id.in_(films)),
        (FilmRights, FilmRights.film_id.in_(films)),
        (Film, Film.slug.startswith(SLUG_PREFIX)),
        (Screen, Screen.cinema_id.in_(cinemas)),
        (Cinema, Cinema.organization_id.in_(organizations)),
        (Organization, Organization.name.startswith(NAME_PREFIX)),
        (SignInSession, SignInSession.user_id.in_(users)),
        (PaymentMethod, PaymentMethod.user_id.in_(users)),
        (User, User.email.endswith(EMAIL_DOMAIN)),
    ):
        session.execute(
            delete(model).where(condition), execution_options={"synchronize_session": False}
        )


def load(session: Session, now: datetime) -> None:
    # Placeholder prices: a £10 ticket and a £1 fee. The real fee comes from BOOKING_FEE_MINOR.
    settings = get_settings().model_copy(update={"booking_fee_minor": 100})

    def add[T: Base](row: T) -> T:
        session.add(row)
        session.flush()
        return row

    def get_city(slug: str, name: str) -> City:
        # Birmingham and London are real, so keep them if they are already there.
        return session.scalar(select(City).where(City.slug == slug)) or add(
            City(slug=slug, name=name, country_code="GB", timezone=TIMEZONE)
        )

    def add_screen(city: City, screen_name: str, seats: int) -> Screen:
        name = f"{NAME_PREFIX}Cinema {city.name}"
        owner = add(Organization(type="cinema", name=name))
        cinema = add(Cinema(organization_id=owner.id, city_id=city.id, name=name))
        return add(Screen(cinema_id=cinema.id, name=screen_name, seats=seats))

    # The first film is released on the first Friday at least four weeks away.
    today = now.astimezone(ZoneInfo(TIMEZONE)).date()
    release = today + timedelta(days=28 + (FRIDAY - today.weekday()) % 7)

    def in_week(week: int, weekday: int, hour: int, minute: int = 0) -> datetime:
        """Week 0 starts on that Friday."""
        day = release + timedelta(weeks=week, days=(weekday - FRIDAY) % 7)
        return datetime.combine(day, time(hour, minute), ZoneInfo(TIMEZONE))

    distributor = add(Organization(type="distributor", name=f"{NAME_PREFIX}Distributor"))
    birmingham, london = get_city("birmingham", "Birmingham"), get_city("london", "London")
    birmingham_screen = add_screen(birmingham, "Screen 4", 320)
    london_screen = add_screen(london, "Screen 1", 280)
    fans = [
        # Phone numbers from the range Ofcom reserves for fiction, so none is real.
        User(
            phone_e164=f"+447700900{799 + n}",
            phone_verified_at=now,
            email=f"fan-{n}{EMAIL_DOMAIN}",
            name=f"Sample Fan {n}",
        )
        for n in range(1, 201)
    ]
    session.add_all(fans)
    session.flush()

    def add_film(slug: str, title: str, *, rights_confirmed: bool = True, **fields) -> Film:
        film = add(
            Film(slug=SLUG_PREFIX + slug, title=NAME_PREFIX + title, status="live", **fields)
        )
        add(
            FilmRights(
                film_id=film.id,
                organization_id=distributor.id,
                country_code="GB",
                confirmed_at=now if rights_confirmed else None,
            )
        )
        return film

    def open_city(film: Film, city: City, *, opens_at: datetime = now) -> FilmCity:
        return add(
            FilmCity(
                film_id=film.id,
                city_id=city.id,
                country_code="GB",
                approved_at=now,
                pledges_open_at=opens_at,
                pledge_deadline_at=now + timedelta(days=19),
                distributor_minimum=80,
            )
        )

    def add_show(
        film_city: FilmCity,
        screen: Screen,
        starts_at: datetime,
        *,
        minimum: int,
        seats: int = 0,
        fan_count: int = 0,
        first_fan: int = 0,
        status: str = "open",
    ) -> ShowTime:
        """Spreads `seats` over `fan_count` fans, starting at `first_fan`."""
        show_time = open_show_time(
            session,
            settings,
            film_city,
            screen,
            starts_at,
            cinema_minimum=minimum,
            ticket_price_minor=1000,
        )
        show_time.status = status
        for n in range(fan_count):
            session.add(
                Pledge(
                    user_id=fans[first_fan + n].id,
                    show_time_id=show_time.id,
                    seats=seats // fan_count + (n < seats % fan_count),
                    status="active",
                )
            )
        session.flush()
        return show_time

    # Birmingham and London both open, at different fill levels, one with no pledges.
    chai = add_film(
        "chai-at-midnight",
        "Chai at Midnight",
        language="ur",
        genres=["Drama"],
        release_date=release,
        runtime_minutes=134,
        director="Sample Director",
        cast_names=["Sample Actor One", "Sample Actor Two"],
        # Not this film's trailer: Big Buck Bunny, a free film by the Blender Foundation.
        trailer_url="https://www.youtube.com/watch?v=aqz-KE-bpKQ",
    )
    in_birmingham, in_london = open_city(chai, birmingham), open_city(chai, london)
    add_show(
        in_birmingham,
        birmingham_screen,
        in_week(0, FRIDAY, 19, 30),
        minimum=190,
        seats=112,
        fan_count=50,
        first_fan=41,
    )
    saturday = add_show(
        in_birmingham,
        birmingham_screen,
        in_week(0, SATURDAY, 19, 30),
        minimum=150,
        seats=93,
        fan_count=41,
    )
    add_show(in_birmingham, birmingham_screen, in_week(0, SUNDAY, 15), minimum=100)
    add_show(
        in_london,
        london_screen,
        in_week(0, SATURDAY, 18),
        minimum=120,
        seats=114,
        fan_count=52,
        first_fan=100,
    )
    # Never counted: one flagged, one cancelled and one still without a card.
    for fan, fields in (
        (fans[190], {"status": "active", "flagged_at": now}),
        (fans[191], {"status": "cancelled"}),
        (fans[192], {"status": "pending_card", "card_due_at": now + timedelta(minutes=30)}),
    ):
        session.add(Pledge(user_id=fan.id, show_time_id=saturday.id, seats=6, **fields))
    for n, fan in enumerate(fans[30:180]):
        city = birmingham if n % 2 else london
        session.add(Presave(user_id=fan.id, film_id=chai.id, city_id=city.id, format="cinema"))

    # Birmingham only, and nobody has pledged yet.
    kabaddi = add_film(
        "kabaddi-nights",
        "Kabaddi Nights",
        language="pa",
        genres=["Comedy"],
        release_date=release + timedelta(weeks=1),
        runtime_minutes=118,
    )
    add_show(
        open_city(kabaddi, birmingham),
        birmingham_screen,
        in_week(1, TUESDAY, 20, 30),
        minimum=80,
    )

    # Booked in London. Pledges open later in Birmingham.
    rickshaw = add_film(
        "the-last-rickshaw",
        "The Last Rickshaw",
        language="hi",
        genres=["Thriller"],
        release_date=release + timedelta(weeks=2),
        runtime_minutes=141,
    )
    open_city(rickshaw, birmingham, opens_at=now + timedelta(days=12))
    add_show(
        open_city(rickshaw, london),
        london_screen,
        in_week(2, SUNDAY, 17),
        minimum=150,
        seats=152,
        fan_count=66,
        status="booked",
    )

    # Hidden from fans: the distributor has not confirmed the rights.
    kites = add_film(
        "paper-kites", "Paper Kites", rights_confirmed=False, language="hi", genres=["Drama"]
    )
    open_city(kites, birmingham)


def main() -> None:
    check_is_local(get_settings())
    with Session(get_engine()) as session, session.begin():
        reset(session)
        load(session, datetime.now(UTC))
    print("Sample data loaded.")


if __name__ == "__main__":
    main()
