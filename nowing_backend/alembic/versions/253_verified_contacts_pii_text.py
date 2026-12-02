"""Widen verified_contacts PII columns to TEXT.

Revision ID: 253
Revises: 252
Create Date: 2026-12-02

Renumbered from the original revision "250" during the merge of main into
feature/fix-batch-persist-credit-assignee: main also has a migration "250"
(workspace_tables key + orphan backfill, Story 42.7), so two files claimed the
same revision id. This migration now sits linearly after 252 so existing DBs
stamped "250" upgrade cleanly 250 → 251 → 252 → 253 (the ALTER COLUMN is
idempotent in effect: widening varchar → text is a no-op on columns already
TEXT).

QA-REPRO-2026-12-02 bug 1: name/title/phone store Fernet ciphertext, and the
ciphertext of a plaintext >= ~80 chars exceeds VARCHAR(200). One over-length
row in the multi-row contact upsert raised StringDataRightTruncationError and
aborted the whole batch (leads upsert included). Fernet length grows with the
plaintext with no bounded ceiling, so these three columns become TEXT. The
non-encrypted columns (verification_status / source_provider / consent_status /
legal_basis) keep their bounds — a fixed set of short enum-like values.

ALTER COLUMN TYPE varchar -> text is a metadata-only change in Postgres (no
table rewrite, no long lock) on PG 9.2+.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "253"
down_revision: str | None = "252"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    for column in ("name", "title", "phone"):
        op.alter_column(
            "verified_contacts",
            column,
            existing_type=sa.String(length=200),
            type_=sa.Text(),
            existing_nullable=True,
        )


def downgrade() -> None:
    # Reverting to VARCHAR(200) can fail (or silently not fit) if rows inserted
    # after the upgrade hold ciphertext longer than 200 chars. Truncating
    # ciphertext would corrupt the Fernet payload, so rows that no longer fit
    # cause the ALTER to fail loudly instead — the operator decides.
    for column in ("name", "title", "phone"):
        op.alter_column(
            "verified_contacts",
            column,
            existing_type=sa.Text(),
            type_=sa.String(length=200),
            existing_nullable=True,
        )
