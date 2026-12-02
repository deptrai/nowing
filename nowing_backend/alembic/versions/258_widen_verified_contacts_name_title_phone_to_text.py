"""widen verified_contacts name/title/phone to TEXT

Revision ID: 258
Revises: 257
Create Date: 2026-12-02

Fernet ciphertext of long contact names can exceed varchar(200) (bug:
`StringDataRightTruncationError ... character varying(200)` killed whole
bulk-insert batches in LeadBatchService). Widen name/title/phone to TEXT —
additive only, no data rewrite, metadata-only ALTER (near-zero downtime).
Downgrade restores varchar(200) (fails only if data now exceeds 200, which
is the pre-fix invariant anyway).
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "258"
down_revision: str | None = "257"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_TABLE = "verified_contacts"
_COLUMNS = ("name", "title", "phone")


def upgrade() -> None:
    for col in _COLUMNS:
        op.alter_column(
            _TABLE, col, type_=sa.Text(), existing_nullable=True, existing_type=sa.String(200)
        )


def downgrade() -> None:
    for col in _COLUMNS:
        op.alter_column(
            _TABLE, col, type_=sa.String(200), existing_nullable=True, existing_type=sa.Text()
        )
