"""create catalogue show times and pledges

Revision ID: eb4660c277eb
Revises:
Create Date: 2026-12-31 16:57:11.833012
"""

import sqlalchemy as sa
from alembic import op

revision = "eb4660c277eb"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cities",
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("country_code", sa.Text(), nullable=False),
        sa.Column("timezone", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("country_code ~ '^[A-Z]{2}$'", name=op.f("ck_cities_country_code")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cities")),
        sa.UniqueConstraint("id", "country_code", name=op.f("uq_cities_id_country_code")),
        sa.UniqueConstraint("slug", name=op.f("uq_cities_slug")),
    )
    op.create_table(
        "films",
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("language", sa.Text(), nullable=False),
        sa.Column("genres", sa.ARRAY(sa.Text()), server_default="{}", nullable=False),
        sa.Column("release_date", sa.Date(), nullable=True),
        sa.Column("runtime_minutes", sa.Integer(), nullable=True),
        sa.Column("director", sa.Text(), nullable=True),
        sa.Column("cast_names", sa.ARRAY(sa.Text()), server_default="{}", nullable=False),
        sa.Column("trailer_url", sa.Text(), nullable=True),
        sa.Column("poster_url", sa.Text(), nullable=True),
        sa.Column("status", sa.Text(), server_default="draft", nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("language IN ('ur', 'hi', 'pa')", name=op.f("ck_films_language")),
        sa.CheckConstraint("status IN ('draft', 'live', 'archived')", name=op.f("ck_films_status")),
        sa.CheckConstraint("runtime_minutes > 0", name=op.f("ck_films_runtime_minutes")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_films")),
        sa.UniqueConstraint("slug", name=op.f("uq_films_slug")),
    )
    op.create_index(op.f("ix_films_release_date"), "films", ["release_date"], unique=False)
    op.create_table(
        "organizations",
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("type IN ('distributor', 'cinema')", name=op.f("ck_organizations_type")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_organizations")),
    )
    op.create_table(
        "users",
        sa.Column("phone_e164", sa.Text(), nullable=True),
        sa.Column("email", sa.Text(), nullable=True),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("language", sa.Text(), server_default="en", nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("language IN ('en', 'ur', 'hi', 'pa')", name=op.f("ck_users_language")),
        sa.CheckConstraint(
            "phone_e164 ~ '^\\+[1-9][0-9]{6,14}$'", name=op.f("ck_users_phone_e164")
        ),
        sa.CheckConstraint("email = lower(email)", name=op.f("ck_users_email")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("email", name=op.f("uq_users_email")),
        sa.UniqueConstraint("phone_e164", name=op.f("uq_users_phone_e164")),
    )
    op.create_table(
        "cinemas",
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("city_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["city_id"], ["cities.id"], name=op.f("fk_cinemas_city_id")),
        sa.ForeignKeyConstraint(
            ["organization_id"], ["organizations.id"], name=op.f("fk_cinemas_organization_id")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cinemas")),
    )
    op.create_index(op.f("ix_cinemas_city_id"), "cinemas", ["city_id"], unique=False)
    op.create_index(
        op.f("ix_cinemas_organization_id"), "cinemas", ["organization_id"], unique=False
    )
    op.create_table(
        "film_rights",
        sa.Column("film_id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("country_code", sa.Text(), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["film_id"], ["films.id"], name=op.f("fk_film_rights_film_id")),
        sa.ForeignKeyConstraint(
            ["organization_id"], ["organizations.id"], name=op.f("fk_film_rights_organization_id")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_film_rights")),
        sa.UniqueConstraint(
            "film_id", "country_code", name=op.f("uq_film_rights_film_id_country_code")
        ),
    )
    op.create_index(
        op.f("ix_film_rights_organization_id"), "film_rights", ["organization_id"], unique=False
    )
    op.create_table(
        "presaves",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("film_id", sa.Uuid(), nullable=False),
        sa.Column("city_id", sa.Uuid(), nullable=False),
        sa.Column("format", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "format IN ('cinema', 'streaming', 'either')", name=op.f("ck_presaves_format")
        ),
        sa.ForeignKeyConstraint(["city_id"], ["cities.id"], name=op.f("fk_presaves_city_id")),
        sa.ForeignKeyConstraint(["film_id"], ["films.id"], name=op.f("fk_presaves_film_id")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_presaves_user_id")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_presaves")),
        sa.UniqueConstraint("user_id", "film_id", name=op.f("uq_presaves_user_id_film_id")),
    )
    op.create_index(op.f("ix_presaves_city_id"), "presaves", ["city_id"], unique=False)
    op.create_index(op.f("ix_presaves_film_id"), "presaves", ["film_id"], unique=False)
    op.create_table(
        "film_cities",
        sa.Column("film_id", sa.Uuid(), nullable=False),
        sa.Column("city_id", sa.Uuid(), nullable=False),
        sa.Column("country_code", sa.Text(), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("pledges_open_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("pledge_deadline_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("distributor_minimum", sa.Integer(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "distributor_minimum > 0", name=op.f("ck_film_cities_distributor_minimum")
        ),
        sa.CheckConstraint(
            "pledge_deadline_at > pledges_open_at", name=op.f("ck_film_cities_pledge_dates")
        ),
        sa.ForeignKeyConstraint(
            ["city_id", "country_code"],
            ["cities.id", "cities.country_code"],
            name=op.f("fk_film_cities_city_id_country_code"),
        ),
        sa.ForeignKeyConstraint(
            ["film_id", "country_code"],
            ["film_rights.film_id", "film_rights.country_code"],
            name=op.f("fk_film_cities_film_id_country_code"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_film_cities")),
        sa.UniqueConstraint("film_id", "city_id", name=op.f("uq_film_cities_film_id_city_id")),
    )
    op.create_index(op.f("ix_film_cities_city_id"), "film_cities", ["city_id"], unique=False)
    op.create_table(
        "screens",
        sa.Column("cinema_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("seats", sa.Integer(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("seats > 0", name=op.f("ck_screens_seats")),
        sa.ForeignKeyConstraint(["cinema_id"], ["cinemas.id"], name=op.f("fk_screens_cinema_id")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_screens")),
        sa.UniqueConstraint("cinema_id", "name", name=op.f("uq_screens_cinema_id_name")),
    )
    op.create_table(
        "show_times",
        sa.Column("film_city_id", sa.Uuid(), nullable=False),
        sa.Column("screen_id", sa.Uuid(), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cinema_minimum", sa.Integer(), nullable=False),
        sa.Column("distributor_minimum", sa.Integer(), nullable=False),
        sa.Column(
            "target_seats",
            sa.Integer(),
            sa.Computed("GREATEST(cinema_minimum, distributor_minimum)", persisted=True),
            nullable=False,
        ),
        sa.Column("status", sa.Text(), server_default="open", nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('open', 'booked', 'missed', 'cancelled')", name=op.f("ck_show_times_status")
        ),
        sa.CheckConstraint("cinema_minimum > 0", name=op.f("ck_show_times_cinema_minimum")),
        sa.CheckConstraint(
            "distributor_minimum > 0", name=op.f("ck_show_times_distributor_minimum")
        ),
        sa.ForeignKeyConstraint(
            ["film_city_id"], ["film_cities.id"], name=op.f("fk_show_times_film_city_id")
        ),
        sa.ForeignKeyConstraint(
            ["screen_id"], ["screens.id"], name=op.f("fk_show_times_screen_id")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_show_times")),
        sa.UniqueConstraint(
            "screen_id", "starts_at", name=op.f("uq_show_times_screen_id_starts_at")
        ),
    )
    op.create_index(
        op.f("ix_show_times_film_city_id"), "show_times", ["film_city_id"], unique=False
    )
    op.create_index(
        op.f("ix_show_times_status_starts_at"), "show_times", ["status", "starts_at"], unique=False
    )
    op.create_table(
        "pledges",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("show_time_id", sa.Uuid(), nullable=False),
        sa.Column("seats", sa.Integer(), nullable=False),
        sa.Column("status", sa.Text(), server_default="pending_card", nullable=False),
        sa.Column("flagged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending_card', 'active', 'cancelled')", name=op.f("ck_pledges_status")
        ),
        sa.CheckConstraint("seats BETWEEN 1 AND 6", name=op.f("ck_pledges_seats")),
        sa.ForeignKeyConstraint(
            ["show_time_id"], ["show_times.id"], name=op.f("fk_pledges_show_time_id")
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_pledges_user_id")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_pledges")),
    )
    op.create_index(
        op.f("ix_pledges_show_time_id_status"), "pledges", ["show_time_id", "status"], unique=False
    )
    op.create_index(
        "uq_pledges_live_user_id_show_time_id",
        "pledges",
        ["user_id", "show_time_id"],
        unique=True,
        postgresql_where=sa.text("status <> 'cancelled'"),
    )
    # Pledgers were promised this target, so it can't move once the show time is open.
    op.execute("""
        CREATE FUNCTION reject_show_time_target_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'The minimums of an open show time cannot change'
                USING ERRCODE = 'check_violation';
        END $$
    """)
    op.execute("""
        CREATE TRIGGER show_times_fixed_target
        BEFORE UPDATE ON show_times
        FOR EACH ROW
        WHEN (
            (OLD.cinema_minimum, OLD.distributor_minimum)
            IS DISTINCT FROM (NEW.cinema_minimum, NEW.distributor_minimum)
        )
        EXECUTE FUNCTION reject_show_time_target_change()
    """)


def downgrade() -> None:
    op.drop_index(
        "uq_pledges_live_user_id_show_time_id",
        table_name="pledges",
        postgresql_where=sa.text("status <> 'cancelled'"),
    )
    op.drop_index(op.f("ix_pledges_show_time_id_status"), table_name="pledges")
    op.drop_table("pledges")
    op.drop_index(op.f("ix_show_times_status_starts_at"), table_name="show_times")
    op.drop_index(op.f("ix_show_times_film_city_id"), table_name="show_times")
    op.drop_table("show_times")
    op.execute("DROP FUNCTION reject_show_time_target_change")
    op.drop_table("screens")
    op.drop_index(op.f("ix_film_cities_city_id"), table_name="film_cities")
    op.drop_table("film_cities")
    op.drop_index(op.f("ix_presaves_film_id"), table_name="presaves")
    op.drop_index(op.f("ix_presaves_city_id"), table_name="presaves")
    op.drop_table("presaves")
    op.drop_index(op.f("ix_film_rights_organization_id"), table_name="film_rights")
    op.drop_table("film_rights")
    op.drop_index(op.f("ix_cinemas_organization_id"), table_name="cinemas")
    op.drop_index(op.f("ix_cinemas_city_id"), table_name="cinemas")
    op.drop_table("cinemas")
    op.drop_table("users")
    op.drop_table("organizations")
    op.drop_index(op.f("ix_films_release_date"), table_name="films")
    op.drop_table("films")
    op.drop_table("cities")
