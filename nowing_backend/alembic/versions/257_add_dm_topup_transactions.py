"""add dm_topup_transactions table

Revision ID: 257
Revises: 256
Create Date: 2026-11-23

USDT top-up journal for the Hermes DM wallet (Story 6.6). drew verifies
the BSC USDT Transfer on-chain, then POSTs here; ``tx_hash`` UNIQUE +
``ON CONFLICT DO NOTHING`` insert is the second idempotency layer behind
drew's ``rc-topups.json``. ``workspace_id`` is indexed for RLS.
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "257"
down_revision: str | None = "256"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "dm_topup_transactions",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("binding_id", sa.BigInteger(), nullable=False),
        sa.Column("workspace_id", sa.BigInteger(), nullable=False),
        sa.Column("peer_id", sa.String(length=64), nullable=False),
        sa.Column("tx_hash", sa.String(length=66), nullable=False),
        sa.Column("pack_id", sa.String(length=32), nullable=False),
        sa.Column("amount_micros", sa.BigInteger(), nullable=False),
        sa.Column("usdt_amount", sa.Numeric(30, 18), nullable=False),
        sa.Column("balance_after", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["binding_id"], ["external_chat_bindings.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["workspace_id"], ["workspaces.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tx_hash"),
    )
    op.create_index(
        op.f("ix_dm_topup_transactions_id"), "dm_topup_transactions", ["id"]
    )
    op.create_index(
        op.f("ix_dm_topup_transactions_binding_id"),
        "dm_topup_transactions",
        ["binding_id"],
    )
    op.create_index(
        op.f("ix_dm_topup_transactions_workspace_id"),
        "dm_topup_transactions",
        ["workspace_id"],
    )

    from app.db.rls import ensure_rls

    ensure_rls(op.get_bind())


def downgrade() -> None:
    op.drop_index(
        op.f("ix_dm_topup_transactions_workspace_id"),
        table_name="dm_topup_transactions",
    )
    op.drop_index(
        op.f("ix_dm_topup_transactions_binding_id"),
        table_name="dm_topup_transactions",
    )
    op.drop_index(
        op.f("ix_dm_topup_transactions_id"), table_name="dm_topup_transactions"
    )
    op.drop_table("dm_topup_transactions")
