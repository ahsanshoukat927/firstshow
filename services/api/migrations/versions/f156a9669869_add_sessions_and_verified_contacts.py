"""add sessions and verified contacts

Revision ID: f156a9669869
Revises: eb4660c277eb
Create Date: 2026-12-31 19:22:23.566585
"""

import sqlalchemy as sa
from alembic import op

revision = "f156a9669869"
down_revision = "eb4660c277eb"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessions",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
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
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_sessions_user_id")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_sessions")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_sessions_token_hash")),
    )
    op.create_index(op.f("ix_sessions_user_id"), "sessions", ["user_id"], unique=False)
    op.add_column(
        "presaves", sa.Column("alerts_agreed_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column("presaves", sa.Column("alerts_channel", sa.Text(), nullable=True))
    op.add_column(
        "users", sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "users", sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True)
    )
    # Until now one column covered both. A phone, if there was one, was what got verified.
    op.execute("""
        UPDATE users SET
            phone_verified_at = CASE WHEN phone_e164 IS NOT NULL THEN verified_at END,
            email_verified_at = CASE
                WHEN phone_e164 IS NULL AND email IS NOT NULL THEN verified_at
            END
    """)
    op.drop_column("users", "verified_at")
    op.create_check_constraint(
        op.f("ck_users_phone_verified_at"),
        "users",
        "phone_verified_at IS NULL OR phone_e164 IS NOT NULL",
    )
    op.create_check_constraint(
        op.f("ck_users_email_verified_at"),
        "users",
        "email_verified_at IS NULL OR email IS NOT NULL",
    )
    op.create_check_constraint(
        op.f("ck_presaves_alerts_channel"), "presaves", "alerts_channel IN ('whatsapp', 'email')"
    )
    op.create_check_constraint(
        op.f("ck_presaves_alerts_agreement"),
        "presaves",
        "(alerts_agreed_at IS NULL) = (alerts_channel IS NULL)",
    )


def downgrade() -> None:
    op.add_column("users", sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True))
    op.execute("UPDATE users SET verified_at = COALESCE(phone_verified_at, email_verified_at)")
    # Dropping a column also drops the checks that use it.
    op.drop_column("users", "email_verified_at")
    op.drop_column("users", "phone_verified_at")
    op.drop_column("presaves", "alerts_channel")
    op.drop_column("presaves", "alerts_agreed_at")
    op.drop_index(op.f("ix_sessions_user_id"), table_name="sessions")
    op.drop_table("sessions")
