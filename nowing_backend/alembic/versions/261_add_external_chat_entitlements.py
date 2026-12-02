"""add external chat entitlements table

Revision ID: 256
Revises: 255
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "261"
down_revision: str | None = "260"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "external_chat_entitlements",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "binding_id",
            sa.BigInteger(),
            sa.ForeignKey("external_chat_bindings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "workspace_id",
            sa.Integer(),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("tier", sa.String(16), nullable=True),
        sa.Column("seeded_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "used_today",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "daily_allowance",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("reset_date", sa.Date(), nullable=False),
        sa.Column(
            "credit_micros_balance",
            sa.BigInteger(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("(now() AT TIME ZONE 'utc')"),
        ),
        sa.UniqueConstraint(
            "binding_id",
            name=op.f("uq_external_chat_entitlements_binding_id"),
        ),
    )
    op.create_index(
        op.f("ix_external_chat_entitlements_id"),
        "external_chat_entitlements",
        ["id"],
    )
    op.create_index(
        op.f("ix_external_chat_entitlements_workspace_id"),
        "external_chat_entitlements",
        ["workspace_id"],
    )
    op.create_index(
        op.f("ix_external_chat_entitlements_created_at"),
        "external_chat_entitlements",
        ["created_at"],
    )

    # Already-stamped databases never replay the bootstrap path, so apply
    # the RLS shape here (same pattern as migrations 253/254/255).
    from app.db.rls import ensure_rls

    ensure_rls(op.get_bind())


def downgrade() -> None:
    op.drop_index(
        op.f("ix_external_chat_entitlements_created_at"),
        table_name="external_chat_entitlements",
    )
    op.drop_index(
        op.f("ix_external_chat_entitlements_workspace_id"),
        table_name="external_chat_entitlements",
    )
    op.drop_index(
        op.f("ix_external_chat_entitlements_id"),
        table_name="external_chat_entitlements",
    )
    op.drop_table("external_chat_entitlements")
