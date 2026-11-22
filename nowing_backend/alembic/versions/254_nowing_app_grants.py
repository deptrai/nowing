"""Grant nowing_app DML rights on every public table (step-2 enforcement).

Revision ID: 254
Revises: 253
Create Date: 2026-11-22

With ``DB_RLS_ENFORCE`` on, every ORM transaction impersonates the
NOBYPASSRLS role ``nowing_app`` (see ``app.db.tenant_scope``), so the role
needs SELECT/INSERT/UPDATE/DELETE on all app tables — not only the
RLS-protected ones. ``ensure_rls`` now applies these grants idempotently;
this migration heals databases already stamped at 253.
"""

from __future__ import annotations

from alembic import op

revision = "254"
down_revision = "253"
branch_labels = None
depends_on = None


def upgrade() -> None:
    from app.db.rls import ensure_rls

    ensure_rls(op.get_bind())


def downgrade() -> None:
    # Downgrade intentionally does not revoke grants or drop policies:
    # the RLS layer is fail-closed, and removing it weakens tenant
    # isolation. Treat downgrade as a no-op.
    pass
