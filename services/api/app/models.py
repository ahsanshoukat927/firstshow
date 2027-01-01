"""Database tables. Demand is always counted from pledges, never stored as a total."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Computed,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def one_of(column: str, *values: str) -> CheckConstraint:
    allowed = ", ".join(f"'{value}'" for value in values)
    return CheckConstraint(f"{column} IN ({allowed})", name=column)


class Row(Base):
    """Columns that every table has."""

    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.uuidv7())
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class Film(Row):
    __tablename__ = "films"
    __table_args__ = (
        one_of("language", "ur", "hi", "pa"),
        one_of("status", "draft", "live", "archived"),
        CheckConstraint("runtime_minutes > 0", name="runtime_minutes"),
    )

    slug: Mapped[str] = mapped_column(unique=True)
    title: Mapped[str]
    language: Mapped[str]
    genres: Mapped[list[str]] = mapped_column(server_default="{}")
    release_date: Mapped[date | None] = mapped_column(index=True)
    runtime_minutes: Mapped[int | None]
    director: Mapped[str | None]
    cast_names: Mapped[list[str]] = mapped_column(server_default="{}")
    trailer_url: Mapped[str | None]
    poster_url: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default="draft")


class City(Row):
    __tablename__ = "cities"
    __table_args__ = (
        CheckConstraint("country_code ~ '^[A-Z]{2}$'", name="country_code"),
        # Lets film_cities check that its country is the city's country.
        UniqueConstraint("id", "country_code"),
    )

    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    country_code: Mapped[str]
    # IANA name, such as Europe/London. Show times are displayed in it.
    timezone: Mapped[str]


class Organization(Row):
    __tablename__ = "organizations"
    __table_args__ = (one_of("type", "distributor", "cinema"),)

    type: Mapped[str]
    name: Mapped[str]


class FilmRights(Row):
    """A distributor's rights to a film in one country."""

    __tablename__ = "film_rights"
    __table_args__ = (UniqueConstraint("film_id", "country_code"),)

    film_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("films.id"))
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    country_code: Mapped[str]
    # Empty while waiting for the distributor. The film is hidden from fans until then.
    confirmed_at: Mapped[datetime | None]


class FilmCity(Row):
    """A film in one city: the distributor's approval, pledge dates and minimum."""

    __tablename__ = "film_cities"
    __table_args__ = (
        UniqueConstraint("film_id", "city_id"),
        # A city can only be added where the film has a rights row for that country.
        ForeignKeyConstraint(
            ["film_id", "country_code"], ["film_rights.film_id", "film_rights.country_code"]
        ),
        ForeignKeyConstraint(["city_id", "country_code"], ["cities.id", "cities.country_code"]),
        CheckConstraint("distributor_minimum > 0", name="distributor_minimum"),
        CheckConstraint("pledge_deadline_at > pledges_open_at", name="pledge_dates"),
    )

    film_id: Mapped[uuid.UUID]
    city_id: Mapped[uuid.UUID] = mapped_column(index=True)
    country_code: Mapped[str]
    approved_at: Mapped[datetime | None]
    pledges_open_at: Mapped[datetime | None]
    pledge_deadline_at: Mapped[datetime | None]
    # In seats. Copied to each show time when it opens; changing it affects only later ones.
    distributor_minimum: Mapped[int]


class Cinema(Row):
    __tablename__ = "cinemas"

    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    city_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cities.id"), index=True)
    name: Mapped[str]
    address: Mapped[str | None]


class Screen(Row):
    __tablename__ = "screens"
    __table_args__ = (
        UniqueConstraint("cinema_id", "name"),
        CheckConstraint("seats > 0", name="seats"),
    )

    cinema_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cinemas.id"))
    name: Mapped[str]
    seats: Mapped[int]


class ShowTime(Row):
    """A show fans can pledge for. The row is created when it opens.

    Its target and prices are then fixed: a database trigger rejects changes.
    Open one with app.show_times.open_show_time, which copies the minimum and the fee.
    """

    __tablename__ = "show_times"
    __table_args__ = (
        UniqueConstraint("screen_id", "starts_at"),
        one_of("status", "open", "booked", "missed", "cancelled"),
        CheckConstraint("cinema_minimum > 0", name="cinema_minimum"),
        CheckConstraint("distributor_minimum > 0", name="distributor_minimum"),
        CheckConstraint("ticket_price_minor > 0", name="ticket_price_minor"),
        CheckConstraint("booking_fee_minor >= 0", name="booking_fee_minor"),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency"),
        Index(None, "status", "starts_at"),
    )

    film_city_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("film_cities.id"), index=True)
    screen_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("screens.id"))
    starts_at: Mapped[datetime]
    # All three are in seats.
    cinema_minimum: Mapped[int]
    distributor_minimum: Mapped[int]
    target_seats: Mapped[int] = mapped_column(
        Computed("GREATEST(cinema_minimum, distributor_minimum)", persisted=True)
    )
    # Per seat, in pence (the currency's smallest unit) and including VAT.
    ticket_price_minor: Mapped[int]
    booking_fee_minor: Mapped[int]
    currency: Mapped[str]
    status: Mapped[str] = mapped_column(server_default="open")


class User(Row):
    """Phone, email and name are personal data: never show them to distributors or log them."""

    __tablename__ = "users"
    __table_args__ = (
        one_of("language", "en", "ur", "hi", "pa"),
        CheckConstraint(r"phone_e164 ~ '^\+[1-9][0-9]{6,14}$'", name="phone_e164"),
        # Stored in lower case, so one address can't make two accounts.
        CheckConstraint("email = lower(email)", name="email"),
        CheckConstraint(
            "phone_verified_at IS NULL OR phone_e164 IS NOT NULL", name="phone_verified_at"
        ),
        CheckConstraint("email_verified_at IS NULL OR email IS NOT NULL", name="email_verified_at"),
    )

    phone_e164: Mapped[str | None] = mapped_column(unique=True)
    email: Mapped[str | None] = mapped_column(unique=True)
    name: Mapped[str | None]
    language: Mapped[str] = mapped_column(server_default="en")
    # Only a verified phone makes a "verified fan", the kind distributors pay for.
    phone_verified_at: Mapped[datetime | None]
    email_verified_at: Mapped[datetime | None]
    # Made when the fan first saves a card. Stripe is given no name, phone or email.
    stripe_customer_id: Mapped[str | None] = mapped_column(unique=True)


class PaymentMethod(Row):
    """A card saved with Stripe. Never add a card number, expiry or security code here.

    The row is deleted once the card is removed from Stripe.
    """

    __tablename__ = "payment_methods"
    __table_args__ = (CheckConstraint("last4 ~ '^[0-9]{4}$'", name="last4"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    stripe_payment_method_id: Mapped[str] = mapped_column(unique=True)
    # Stripe's name for it, such as visa.
    brand: Mapped[str]
    last4: Mapped[str]


class SignInSession(Row):
    """One signed-in device. Deleting a user's rows signs them out everywhere."""

    __tablename__ = "sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    # The token itself is only in the fan's cookie.
    token_hash: Mapped[str] = mapped_column(unique=True)
    expires_at: Mapped[datetime]


class Presave(Row):
    __tablename__ = "presaves"
    __table_args__ = (
        UniqueConstraint("user_id", "film_id"),
        one_of("format", "cinema", "streaming", "either"),
        one_of("alerts_channel", "whatsapp", "email"),
        CheckConstraint(
            "(alerts_agreed_at IS NULL) = (alerts_channel IS NULL)", name="alerts_agreement"
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    film_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("films.id"), index=True)
    city_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cities.id"), index=True)
    format: Mapped[str]
    # When the fan agreed to alerts about this film, and where. Empty if they did not.
    alerts_agreed_at: Mapped[datetime | None]
    alerts_channel: Mapped[str | None]


LIVE_PLEDGE = text("status IN ('pending_card', 'active')")


class Pledge(Row):
    """Counts toward the target only when active and not flagged.

    It is active once a card is saved. Without one by card_due_at it has expired, even if
    its status has not been updated yet.
    """

    __tablename__ = "pledges"
    __table_args__ = (
        one_of("status", "pending_card", "active", "cancelled", "expired"),
        CheckConstraint("seats BETWEEN 1 AND 6", name="seats"),
        CheckConstraint("status <> 'pending_card' OR card_due_at IS NOT NULL", name="card_due_at"),
        # One live pledge each, so nobody can pass 6 seats by pledging twice.
        Index(
            "uq_pledges_live_user_id_show_time_id",
            "user_id",
            "show_time_id",
            unique=True,
            postgresql_where=LIVE_PLEDGE,
        ),
        Index(None, "show_time_id", "status"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    show_time_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("show_times.id"))
    seats: Mapped[int]
    status: Mapped[str] = mapped_column(server_default="pending_card")
    card_due_at: Mapped[datetime | None]
    flagged_at: Mapped[datetime | None]
    # Set only while Stripe's card form is unfinished, to match its webhook to this pledge.
    stripe_setup_intent_id: Mapped[str | None] = mapped_column(unique=True)
    # The card to charge if the show is booked.
    payment_method_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("payment_methods.id", ondelete="SET NULL"), index=True
    )
