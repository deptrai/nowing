"""Idempotent RLS DDL shared by the alembic bootstrap paths and repairs.

The alembic bootstrap path (``_fast_forward_fresh_db`` /
``_adopt_bootstrapped_schema`` in ``alembic/env.py``) builds the schema
with ``Base.metadata.create_all`` and stamps head **without replaying
migrations**, so raw-SQL RLS migrations never run on databases created
that way. ``create_db_and_tables`` has the same gap. This module is the
single source of truth for the RLS shape those migrations would have
created; it is applied from:

* ``alembic/env.py`` bootstrap paths (fresh/adopted databases),
* ``app/db/base.py:create_db_and_tables`` (app-side bootstrap), and
* migration ``253_ensure_rls_policies`` (heals already-stamped DBs).

Every statement is idempotent. Policy text is kept **verbatim** with
the latest migration that touches each table — do not "improve"
predicates here or replayed and bootstrapped databases will diverge.
If a NEW migration changes RLS, update this module to the same shape.
"""

from __future__ import annotations

import sqlalchemy as sa

_INTERNAL_SERVICE = "current_setting('app.internal_service', true) = 'true'"


def _exec(connection: sa.Connection, sql: str) -> None:
    connection.execute(sa.text(sql))


def _table_exists(connection: sa.Connection, table: str) -> bool:
    return bool(
        connection.execute(
            sa.text("SELECT to_regclass(:name) IS NOT NULL"),
            {"name": f"public.{table}"},
        ).scalar()
    )


def _ensure_role_and_grant(connection: sa.Connection, table: str) -> None:
    """Role ``nowing_app`` + grants (verbatim from migrations da595e4c316a / b8b3fae31175)."""
    _exec(
        connection,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT FROM pg_catalog.pg_roles WHERE rolname = 'nowing_app'
            ) THEN
                CREATE ROLE nowing_app NOLOGIN NOBYPASSRLS;
            END IF;
        END $$;
        """,
    )
    _exec(connection, "GRANT USAGE ON SCHEMA public TO nowing_app")
    _exec(connection, f'GRANT ALL ON "{table}" TO nowing_app')


def _drop_policies(
    connection: sa.Connection, table: str, names: tuple[str, ...]
) -> None:
    for name in names:
        _exec(connection, f'DROP POLICY IF EXISTS "{name}" ON "{table}"')


# --- memories / memory_relations (verbatim: ea7aca64ccff, CITEXT) ---


def _ensure_memory_table(
    connection: sa.Connection, table: str, *, include_memory_id: bool
) -> None:
    tenant = f"""
        {table}.workspace_id IS NOT DISTINCT FROM NULLIF(current_setting('app.workspace_id', true), '')::int
        AND {table}.client_id IS NOT DISTINCT FROM NULLIF(current_setting('app.current_client_id', true), '')::citext
    """
    extras = (
        f" OR {table}.id::text = current_setting('app.memory_id', true)"
        if include_memory_id
        else ""
    )
    _drop_policies(
        connection,
        table,
        (
            f"{table}_tenant_read_policy",
            f"{table}_tenant_write_policy",
            f"{table}_internal_service_policy",
        ),
    )
    _ensure_role_and_grant(connection, table)
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING (
                {tenant}
                {extras}
                OR {_INTERNAL_SERVICE}
            );
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({tenant})
            WITH CHECK ({tenant});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_internal_service_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({_INTERNAL_SERVICE})
            WITH CHECK ({_INTERNAL_SERVICE});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    _exec(connection, f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")


# --- runs (verbatim: 7c4fc2d307b2) ---


def _ensure_runs(connection: sa.Connection) -> None:
    table = "runs"
    read_pred = f"""
        {table}.workspace_id IS NOT DISTINCT FROM current_setting('app.workspace_id', true)::int
        OR {table}.id::text = current_setting('app.run_id', true)
        OR {_INTERNAL_SERVICE}
    """
    write_pred = f"""
        {table}.workspace_id IS NOT DISTINCT FROM current_setting('app.workspace_id', true)::int
        AND {table}.client_id IS NOT DISTINCT FROM current_setting('app.current_client_id', true)
    """
    _drop_policies(
        connection,
        table,
        (
            f"{table}_tenant_read_policy",
            f"{table}_tenant_write_policy",
            f"{table}_internal_service_policy",
        ),
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING ({read_pred});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({write_pred})
            WITH CHECK ({write_pred});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_internal_service_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({_INTERNAL_SERVICE})
            WITH CHECK ({_INTERNAL_SERVICE});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    _exec(connection, f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")


# --- token_usage (verbatim: f7471a265bc5 + internal_service policy added by 255) ---


def _ensure_token_usage(connection: sa.Connection) -> None:
    table = "token_usage"
    workspace = f"{table}.workspace_id IS NOT DISTINCT FROM current_setting('app.workspace_id', true)::int"
    tenant = f"""
        {workspace}
        AND {table}.client_id IS NOT DISTINCT FROM current_setting('app.current_client_id', true)
    """
    _drop_policies(
        connection,
        table,
        (
            f"{table}_tenant_read_policy",
            f"{table}_tenant_write_policy",
            f"{table}_internal_service_policy",
        ),
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING ({workspace});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({tenant})
            WITH CHECK ({tenant});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_internal_service_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({_INTERNAL_SERVICE})
            WITH CHECK ({_INTERNAL_SERVICE});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


# --- external_chat_entitlements (Story 6.2; workspace tenant + internal_service) ---


def _ensure_external_chat_entitlements(connection: sa.Connection) -> None:
    """DM-quota wallet per gateway binding.

    Same shape as ``_ensure_token_usage`` minus the client_id leg (the
    table has no ``client_id`` column): tenant read on workspace only,
    tenant write on workspace, plus the ``internal_service`` bypass the
    gateway uses for cross-tenant inbox processing.
    """
    table = "external_chat_entitlements"
    workspace = f"""
        {table}.workspace_id IS NOT DISTINCT FROM NULLIF(current_setting('app.workspace_id', true), '')::int
    """
    _drop_policies(
        connection,
        table,
        (
            f"{table}_tenant_read_policy",
            f"{table}_tenant_write_policy",
            f"{table}_internal_service_policy",
        ),
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING ({workspace});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({workspace})
            WITH CHECK ({workspace});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_internal_service_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({_INTERNAL_SERVICE})
            WITH CHECK ({_INTERNAL_SERVICE});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


# --- dm_topup_transactions (Story 6.6; workspace tenant + internal_service) ---


def _ensure_dm_topup_transactions(connection: sa.Connection) -> None:
    """USDT top-up journal rows for the Hermes DM wallet.

    Same RLS shape as ``external_chat_entitlements``: workspace tenant
    read/write plus the ``internal_service`` bypass that the drew-facing
    internal route uses to credit cross-tenant.
    """
    table = "dm_topup_transactions"
    workspace = f"""
        {table}.workspace_id IS NOT DISTINCT FROM NULLIF(current_setting('app.workspace_id', true), '')::int
    """
    _drop_policies(
        connection,
        table,
        (
            f"{table}_tenant_read_policy",
            f"{table}_tenant_write_policy",
            f"{table}_internal_service_policy",
        ),
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING ({workspace});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({workspace})
            WITH CHECK ({workspace});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_internal_service_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({_INTERNAL_SERVICE})
            WITH CHECK ({_INTERNAL_SERVICE});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


# --- client-isolation tables (verbatim: c826c8e6e149 / 78f7a9b1e85f) ---


def _ensure_client_isolation(
    connection: sa.Connection, table: str, *, include_owner: bool
) -> None:
    client = (
        f"{table}.client_id IS NOT DISTINCT FROM "
        "NULLIF(current_setting('app.current_client_id', true), '')"
    )
    if include_owner:
        client += f"""
            OR {table}.created_by_id IS NOT DISTINCT FROM NULLIF(current_setting('app.current_user_id', true), '')::uuid
        """
    _drop_policies(connection, table, (f"{table}_client_isolation_policy",))
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_client_isolation_policy ON {table}
            FOR ALL
            TO PUBLIC
            USING ({client})
            WITH CHECK ({client});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


# --- outcome_events (verbatim: 216) ---


def _ensure_outcome_events(connection: sa.Connection) -> None:
    table = "outcome_events"
    _drop_policies(connection, table, ("outcome_events_workspace_isolation",))
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    _exec(
        connection,
        """
        CREATE POLICY outcome_events_workspace_isolation ON outcome_events
        USING (
            workspace_id = NULLIF(current_setting('app.current_workspace_id', true), '')::integer
            OR client_id = NULLIF(current_setting('app.current_client_id', true), '')::citext
            OR current_setting('app.is_admin', true) = 'true'
        );
        """,
    )


# --- workspace-only tables (verbatim: d4e7f1a2b5c8 / 251) ---


def _ensure_workspace_table(connection: sa.Connection, table: str) -> None:
    predicate = f"""
        {table}.workspace_id IS NOT DISTINCT FROM NULLIF(current_setting('app.workspace_id', true), '')::int
    """
    _drop_policies(
        connection,
        table,
        (f"{table}_tenant_read_policy", f"{table}_tenant_write_policy"),
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_read_policy ON {table}
            AS PERMISSIVE
            FOR SELECT
            TO PUBLIC
            USING ({predicate});
        """,
    )
    _exec(
        connection,
        f"""
        CREATE POLICY {table}_tenant_write_policy ON {table}
            AS PERMISSIVE
            FOR ALL
            TO PUBLIC
            USING ({predicate})
            WITH CHECK ({predicate});
        """,
    )
    _exec(connection, f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    _exec(connection, f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")


# --- step-2 enforcement: nowing_app needs DML rights on every table ---


def _ensure_app_role_grants(connection: sa.Connection) -> None:
    """Grant ``nowing_app`` DML rights on every public table/sequence/function.

    With ``DB_RLS_ENFORCE`` on, every ORM transaction impersonates
    ``nowing_app`` (see ``app.db.tenant_scope``), so the role needs rights
    beyond the RLS tables. Idempotent; ``ALTER DEFAULT PRIVILEGES`` covers
    objects created later by the same grantor role. Table-level RLS still
    applies — these grants only open the ACL door.
    """
    _exec(
        connection,
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT FROM pg_catalog.pg_roles WHERE rolname = 'nowing_app'
            ) THEN
                CREATE ROLE nowing_app NOLOGIN NOBYPASSRLS;
            END IF;
        END $$;
        """,
    )
    _exec(connection, "GRANT USAGE ON SCHEMA public TO nowing_app")
    _exec(
        connection,
        "GRANT SELECT, INSERT, UPDATE, DELETE "
        "ON ALL TABLES IN SCHEMA public TO nowing_app",
    )
    _exec(
        connection,
        "GRANT USAGE, SELECT "
        "ON ALL SEQUENCES IN SCHEMA public TO nowing_app",
    )
    _exec(
        connection,
        "GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO nowing_app",
    )
    _exec(
        connection,
        "ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        "GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO nowing_app",
    )
    _exec(
        connection,
        "ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        "GRANT USAGE, SELECT ON SEQUENCES TO nowing_app",
    )
    _exec(
        connection,
        "ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        "GRANT EXECUTE ON FUNCTIONS TO nowing_app",
    )


def ensure_rls(connection: sa.Connection) -> None:
    """Apply every RLS policy the raw-SQL migrations would have created.

    Idempotent: safe to call on bootstrap (empty or adopted schema) and
    from the repair migration on an already-stamped database. Tables
    that do not exist yet are skipped.
    """
    _exec(connection, "CREATE EXTENSION IF NOT EXISTS citext")

    if _table_exists(connection, "memories"):
        _ensure_memory_table(connection, "memories", include_memory_id=True)
    if _table_exists(connection, "memory_relations"):
        _ensure_memory_table(
            connection, "memory_relations", include_memory_id=False
        )
    if _table_exists(connection, "runs"):
        _ensure_runs(connection)
    if _table_exists(connection, "token_usage"):
        _ensure_token_usage(connection)
    if _table_exists(connection, "external_chat_entitlements"):
        _ensure_external_chat_entitlements(connection)
    if _table_exists(connection, "dm_topup_transactions"):
        _ensure_dm_topup_transactions(connection)
    for table in ("new_chat_threads", "research_threads"):
        if _table_exists(connection, table):
            _ensure_client_isolation(connection, table, include_owner=True)
    for table in ("vertical_clients", "agent_configs"):
        if _table_exists(connection, table):
            _ensure_client_isolation(connection, table, include_owner=False)
    if _table_exists(connection, "outcome_events"):
        _ensure_outcome_events(connection)
    for table in (
        "workspace_health_daily",
        "lead_campaigns",
        "campaign_runs",
        "campaign_leads",
    ):
        if _table_exists(connection, table):
            _ensure_workspace_table(connection, table)

    _ensure_app_role_grants(connection)
