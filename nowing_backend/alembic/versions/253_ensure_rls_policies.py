"""ensure RLS policies on all tenant-scoped tables

Revision ID: 253
Revises: 252
Create Date: 2026-11-22

Databases created or stamped via the bootstrap paths
(``_fast_forward_fresh_db`` / ``_adopt_bootstrapped_schema`` in
``alembic/env.py``) never replayed the raw-SQL RLS migrations, so their
policies are absent even though ``alembic_version`` reads head. Reapply
the canonical shapes idempotently via ``app.db.rls.ensure_rls`` — the
same module the bootstrap paths now call.

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "253"
down_revision: str | None = "252"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Apply every RLS policy the skipped migrations would have created."""
    from app.db.rls import ensure_rls

    ensure_rls(op.get_bind())


def downgrade() -> None:
    """No-op: the policies this revision applies are the canonical RLS
    shape; removing them would weaken tenant isolation."""
