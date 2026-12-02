"""Shared DB plumbing for the staging seed scripts.

Kept next to ``seed_staging_billing.py`` / ``seed_staging_campaign.py`` so both
accept ``--database-url`` and build their own engine/session maker. The app's
own ``app.db`` engine binds to ``app.config.DATABASE_URL`` at import time, so
re-pointing it from a script would race every other import; an explicit engine
per script is simpler and keeps idempotent tests honest about which DB they hit.
"""

from __future__ import annotations

import argparse
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def add_database_url_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--database-url",
        default=None,
        help=(
            "SQLAlchemy asyncpg URL. Defaults to $DATABASE_URL. "
            "Never hardcode the staging connection here."
        ),
    )


def resolve_database_url(cli_value: str | None) -> str:
    url = cli_value or os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit(
            "DATABASE_URL is not set. Pass --database-url or export DATABASE_URL."
        )
    if not url.startswith("postgresql+asyncpg://"):
        raise SystemExit(
            "DATABASE_URL must use the asyncpg driver "
            f"(postgresql+asyncpg://...), got: {url.split('://', 1)[0]}://..."
        )
    return url


def make_engine_and_sessionmaker(
    url: str,
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(url, pool_pre_ping=True)
    return engine, async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def seed_session(
    sessionmaker: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with sessionmaker() as session:
        yield session


async def assert_engine_target(engine: AsyncEngine, url: str) -> None:
    """Fail loudly if the engine is not talking to the database we were given.

    ``app.config`` loads ``.env`` at import time, so an env var can silently
    re-point a connection. Comparing the live server identity against the
    requested URL turns that silent wrong-target write into a hard error.
    """
    from urllib.parse import urlparse

    from sqlalchemy import text

    parsed = urlparse(url.replace("+asyncpg", ""))
    expected_db = parsed.path.lstrip("/")
    expected_port = parsed.port or 5432

    async with engine.connect() as conn:
        row = (
            await conn.execute(
                text("SELECT current_database(), COALESCE(inet_server_port(), 5432)")
            )
        ).one()
    actual_db, actual_port = row[0], int(row[1])
    if actual_db != expected_db or actual_port != expected_port:
        raise SystemExit(
            "DATABASE_URL mismatch: requested "
            f"{expected_db}@port {expected_port} but the server reports "
            f"{actual_db}@port {actual_port}. Refusing to seed the wrong database."
        )
