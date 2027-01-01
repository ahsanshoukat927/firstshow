"""add saved cards

Revision ID: c7f2b9d4e861
Revises: a3d15c7e0b42
Create Date: 2027-01-01 18:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c7f2b9d4e861"
down_revision: str | Sequence[str] | None = "a3d15c7e0b42"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("stripe_customer_id", sa.Text(), nullable=True))
    op.create_unique_constraint(
        op.f("uq_users_stripe_customer_id"), "users", ["stripe_customer_id"]
    )
    op.create_table(
        "payment_methods",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("stripe_payment_method_id", sa.Text(), nullable=False),
        sa.Column("brand", sa.Text(), nullable=False),
        sa.Column("last4", sa.Text(), nullable=False),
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
        sa.CheckConstraint("last4 ~ '^[0-9]{4}$'", name=op.f("ck_payment_methods_last4")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_payment_methods_user_id")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payment_methods")),
        sa.UniqueConstraint(
            "stripe_payment_method_id", name=op.f("uq_payment_methods_stripe_payment_method_id")
        ),
    )
    op.create_index(op.f("ix_payment_methods_user_id"), "payment_methods", ["user_id"])

    op.add_column("pledges", sa.Column("stripe_setup_intent_id", sa.Text(), nullable=True))
    op.create_unique_constraint(
        op.f("uq_pledges_stripe_setup_intent_id"), "pledges", ["stripe_setup_intent_id"]
    )
    op.add_column("pledges", sa.Column("payment_method_id", sa.Uuid(), nullable=True))
    op.create_index(op.f("ix_pledges_payment_method_id"), "pledges", ["payment_method_id"])
    op.create_foreign_key(
        op.f("fk_pledges_payment_method_id"),
        "pledges",
        "payment_methods",
        ["payment_method_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    # Saved cards would be left at Stripe with nothing here to remove them.
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM payment_methods) THEN
                RAISE EXCEPTION 'Remove the saved cards from Stripe first';
            END IF;
        END $$
    """)
    # Dropping a column also drops its index and constraints.
    op.drop_column("pledges", "payment_method_id")
    op.drop_column("pledges", "stripe_setup_intent_id")
    op.drop_table("payment_methods")
    op.drop_column("users", "stripe_customer_id")
