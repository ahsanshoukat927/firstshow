"""add show time prices and pledge expiry

Revision ID: a3d15c7e0b42
Revises: f156a9669869
Create Date: 2027-01-01 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a3d15c7e0b42"
down_revision: str | Sequence[str] | None = "f156a9669869"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def fix_when_open(columns: list[str], message: str) -> None:
    """Replaces the trigger that stops these columns changing."""
    old, new = (", ".join(f"{row}.{c}" for c in columns) for row in ("OLD", "NEW"))
    op.execute("DROP TRIGGER show_times_fixed_target ON show_times")
    op.execute(f"""
        CREATE OR REPLACE FUNCTION reject_show_time_target_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION '{message}' USING ERRCODE = 'check_violation';
        END $$
    """)
    op.execute(f"""
        CREATE TRIGGER show_times_fixed_target
        BEFORE UPDATE ON show_times
        FOR EACH ROW
        WHEN (({old}) IS DISTINCT FROM ({new}))
        EXECUTE FUNCTION reject_show_time_target_change()
    """)


def replace_live_index(condition: str) -> None:
    op.drop_index("uq_pledges_live_user_id_show_time_id", table_name="pledges")
    op.create_index(
        "uq_pledges_live_user_id_show_time_id",
        "pledges",
        ["user_id", "show_time_id"],
        unique=True,
        postgresql_where=sa.text(condition),
    )


def upgrade() -> None:
    op.add_column("show_times", sa.Column("ticket_price_minor", sa.Integer(), nullable=True))
    op.add_column("show_times", sa.Column("booking_fee_minor", sa.Integer(), nullable=True))
    op.add_column("show_times", sa.Column("currency", sa.Text(), nullable=True))
    # Placeholder prices for local sample data only. A real show time without a price
    # makes the migration fail below, so nobody is ever shown an invented one.
    op.execute("""
        UPDATE show_times
        SET ticket_price_minor = 1000, booking_fee_minor = 100, currency = 'GBP'
        FROM film_cities JOIN films ON films.id = film_cities.film_id
        WHERE film_cities.id = show_times.film_city_id AND films.slug LIKE 'sample-%'
    """)
    for column in ("ticket_price_minor", "booking_fee_minor", "currency"):
        op.alter_column("show_times", column, nullable=False)
    op.create_check_constraint(
        op.f("ck_show_times_ticket_price_minor"), "show_times", "ticket_price_minor > 0"
    )
    op.create_check_constraint(
        op.f("ck_show_times_booking_fee_minor"), "show_times", "booking_fee_minor >= 0"
    )
    op.create_check_constraint(
        op.f("ck_show_times_currency"), "show_times", "currency ~ '^[A-Z]{3}$'"
    )
    fix_when_open(
        [
            "cinema_minimum",
            "distributor_minimum",
            "ticket_price_minor",
            "booking_fee_minor",
            "currency",
        ],
        "The minimums and prices of an open show time cannot change",
    )

    op.add_column("pledges", sa.Column("card_due_at", sa.DateTime(timezone=True), nullable=True))
    op.execute("""
        UPDATE pledges SET card_due_at = created_at + interval '30 minutes'
        WHERE status = 'pending_card'
    """)
    op.create_check_constraint(
        op.f("ck_pledges_card_due_at"),
        "pledges",
        "status <> 'pending_card' OR card_due_at IS NOT NULL",
    )
    op.drop_constraint(op.f("ck_pledges_status"), "pledges", type_="check")
    op.create_check_constraint(
        op.f("ck_pledges_status"),
        "pledges",
        "status IN ('pending_card', 'active', 'cancelled', 'expired')",
    )
    replace_live_index("status IN ('pending_card', 'active')")


def downgrade() -> None:
    op.execute("UPDATE pledges SET status = 'cancelled' WHERE status = 'expired'")
    replace_live_index("status <> 'cancelled'")
    op.drop_constraint(op.f("ck_pledges_status"), "pledges", type_="check")
    op.create_check_constraint(
        op.f("ck_pledges_status"), "pledges", "status IN ('pending_card', 'active', 'cancelled')"
    )
    # Dropping a column also drops the checks that use it.
    op.drop_column("pledges", "card_due_at")
    fix_when_open(
        ["cinema_minimum", "distributor_minimum"],
        "The minimums of an open show time cannot change",
    )
    op.drop_column("show_times", "currency")
    op.drop_column("show_times", "booking_fee_minor")
    op.drop_column("show_times", "ticket_price_minor")
