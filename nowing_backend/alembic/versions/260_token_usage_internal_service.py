"""Add internal_service policy to token_usage (step-2 enforcement).

Revision ID: 255
Revises: 254
Create Date: 2026-11-22

``token_usage`` ship với chỉ tenant read/write policies (f7471a265bc5):
read = ``workspace_id`` only, no ``internal_service`` bypass. Admin
telemetry and internal control-plane services legitimately aggregate
cost rows across workspaces, so under ``DB_RLS_ENFORCE`` they would see
empty results even when marking ``app.internal_service``. Add the same
``FOR ALL`` internal-service policy ``memories`` and ``runs`` already
have. ``app/db/rls.py:_ensure_token_usage`` is updated to match — that
module is the single source of truth for bootstrap-created databases.
"""

from __future__ import annotations

from alembic import op

revision = "260"
down_revision = "259"
branch_labels = None
depends_on = None


def upgrade() -> None:
    from app.db.rls import ensure_rls

    ensure_rls(op.get_bind())


def downgrade() -> None:
    # Downgrade intentionally does not drop the policy: the RLS layer is
    # fail-closed, and removing it weakens tenant isolation. No-op.
    pass
