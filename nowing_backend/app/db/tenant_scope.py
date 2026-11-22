"""Request/task-scoped tenant context for automatic RLS enforcement.

When ``DB_RLS_ENFORCE`` is on, :func:`register_rls_scope_hook` attaches an
``after_begin`` listener that impersonates the ``nowing_app`` NOBYPASSRLS
role — transaction-local via ``set_config('role', ..., true)`` — and seeds
every ``app.*`` GUC from a ContextVar. Transaction-local means a pooled
connection can never leak tenant state to the next request.

Call sites that already run
``app.tenant_context.set_request_tenant_context`` keep working — their
``set_config`` calls override the baseline inside the same transaction.

Coverage model:

* Scope unset → all ``app.*`` GUCs cleared → RLS policies expose only
  unscoped rows (fail-closed). Paths that legitimately need cross-tenant
  access must keep setting ``app.internal_service`` like today, or call
  :func:`mark_internal_service`.
* Celery: ``before_task_publish`` serializes the publisher's scope into
  headers; ``task_prerun`` restores it (wired in ``app.celery_app``). Tasks
  without a publisher scope default to ``internal_service`` so historical
  cross-tenant task behaviour is preserved.
* Raw ``engine.connect()`` / driver-level paths bypass the hook — they run
  as the connecting role, same as before this change.
"""

from __future__ import annotations

import contextvars
import json
import logging
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

RLS_ROLE = "nowing_app"
CELERY_SCOPE_HEADER = "nowing.tenant_scope"

# Every app.* GUC consulted by RLS policies (alembic raw-SQL migrations and
# app/tenant_context.py). Keep in sync when a policy reads a new GUC.
_GUC_KEYS = (
    "workspace_id",
    "current_client_id",
    "current_agent_id",
    "run_id",
    "memory_id",
    "current_user_id",
    "is_lead_admin",
    "is_admin",
    "internal_service",
    "current_workspace_id",
)

_SCOPE: contextvars.ContextVar[dict[str, str] | None] = contextvars.ContextVar(
    "nowing_tenant_scope", default=None
)


def set_tenant_scope(**kwargs: Any) -> None:
    """Merge tenant values into the current context's scope.

    ``None`` clears a key (policies treat '' as NULL via ``NULLIF``).
    Unknown keys are ignored.
    """
    scope = dict(_SCOPE.get() or {})
    for key, value in kwargs.items():
        if key not in _GUC_KEYS:
            continue
        scope[key] = "" if value is None else str(value)
    _SCOPE.set(scope)


def get_tenant_scope() -> dict[str, str]:
    """Current scope snapshot (may be empty)."""
    return dict(_SCOPE.get() or {})


def clear_tenant_scope() -> None:
    _SCOPE.set(None)


def mark_internal_service() -> None:
    """Mark this context as an internal cross-tenant service operation."""
    set_tenant_scope(internal_service="true")


def serialize_scope() -> str | None:
    """JSON for transport (Celery headers). ``None`` when scope is empty."""
    scope = get_tenant_scope()
    return json.dumps(scope) if scope else None


def restore_scope(serialized: str | None) -> None:
    """Restore a scope produced by :func:`serialize_scope`."""
    if not serialized:
        return
    try:
        data = json.loads(serialized)
    except (TypeError, ValueError):
        return
    if isinstance(data, dict):
        _SCOPE.set(
            {key: str(value) for key, value in data.items() if key in _GUC_KEYS}
        )


def _apply_scope(session: Session, transaction, connection) -> None:  # noqa: ARG001
    """``after_begin`` hook: impersonate RLS role + seed GUCs (1 round trip)."""
    scope = _SCOPE.get() or {}
    columns = ["set_config('role', :role, true)"]
    params: dict[str, str] = {"role": RLS_ROLE}
    for index, key in enumerate(_GUC_KEYS):
        param = f"v{index}"
        columns.append(f"set_config('app.{key}', :{param}, true)")
        params[param] = scope.get(key, "")
    connection.execute(text("SELECT " + ", ".join(columns)), params)


def register_rls_scope_hook() -> None:
    """Enforce RLS on every ORM transaction. Call once at engine setup.

    Registers on ``sqlalchemy.orm.Session`` so it covers every sessionmaker
    (the async facade drives plain sync Session objects internally).
    """
    from sqlalchemy import event

    event.listen(Session, "after_begin", _apply_scope)
    logger.info("RLS scope hook registered: every transaction runs as %s", RLS_ROLE)
