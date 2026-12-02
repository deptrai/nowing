#!/usr/bin/env python3
"""Idempotent staging seed: owner user + workspace + $50 credit.

Creates (or reuses) one owner account and its personal workspace, then tops the
wallet up to a fixed staging credit target. Safe to run repeatedly: every step
is check-then-insert keyed on a unique column (user email, workspace name +
owner), so a second run leaves the database unchanged.

What it seeds:
- User ``staging-owner@nowing.net`` (password ``StagingOwner2026!``) —
  staging-only test credential, not a production secret.
- Workspace ``Staging Owner Workspace`` owned by that user, with the default
  Owner/Editor/Viewer system roles and an owner membership.
- Wallet credit: ``user.credit_micros_balance`` and
  ``workspace.credit_micros_balance`` are topped up to ``--amount-usd``
  (default $50). Topping up never lowers an existing balance.

Usage::

    DATABASE_URL=postgresql+asyncpg://... python scripts/seed_staging_billing.py
    python scripts/seed_staging_billing.py --database-url postgresql+asyncpg://...

Run AFTER ``alembic upgrade head`` on the target database. No schema changes.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from _seed_staging_db import (  # noqa: E402
    add_database_url_arg,
    assert_engine_target,
    make_engine_and_sessionmaker,
    resolve_database_url,
    seed_session,
)
from fastapi_users.password import PasswordHelper  # noqa: E402
from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.db import (  # noqa: E402
    CreditPurchase,
    CreditPurchaseStatus,
    User,
    Workspace,
    WorkspaceMembership,
    WorkspaceRole,
)
from app.db.permissions import get_default_roles_config  # noqa: E402

OWNER_EMAIL = "staging-owner@nowing.net"
OWNER_PASSWORD = "StagingOwner2026!"
WORKSPACE_NAME = "Staging Owner Workspace"
DEFAULT_AMOUNT_USD = Decimal("50")
MICROS_PER_USD = 1_000_000
# Deterministic Stripe session id so the ledger row is unique per seed target
# and a re-run hits the unique constraint instead of duplicating the grant.
LEDGER_SESSION_PREFIX = "seed_staging_billing"


def _micros(amount_usd: Decimal) -> int:
    return int(amount_usd * MICROS_PER_USD)


async def _get_or_create_user(session: AsyncSession) -> tuple[User, bool]:
    result = await session.execute(select(User).where(User.email == OWNER_EMAIL))
    user = result.scalar_one_or_none()
    if user is not None:
        return user, False

    helper = PasswordHelper()
    user = User(
        email=OWNER_EMAIL,
        hashed_password=helper.hash(OWNER_PASSWORD),
        is_active=True,
        is_superuser=False,
        is_verified=True,
        display_name="Staging Owner",
    )
    session.add(user)
    await session.flush()
    return user, True


async def _get_or_create_workspace(
    session: AsyncSession, owner: User
) -> tuple[Workspace, bool]:
    result = await session.execute(
        select(Workspace).where(
            Workspace.name == WORKSPACE_NAME,
            Workspace.user_id == owner.id,
        )
    )
    workspace = result.scalar_one_or_none()
    if workspace is not None:
        return workspace, False

    workspace = Workspace(
        name=WORKSPACE_NAME,
        description="Seeded staging workspace for lead-generation smoke runs",
        user_id=owner.id,
        citations_enabled=True,
        api_access_enabled=True,
    )
    session.add(workspace)
    await session.flush()
    return workspace, True


async def _ensure_roles_and_owner_membership(
    session: AsyncSession, workspace: Workspace, owner: User
) -> None:
    result = await session.execute(
        select(WorkspaceRole).where(WorkspaceRole.workspace_id == workspace.id)
    )
    existing = {role.name: role for role in result.scalars().all()}

    owner_role_id: int | None = None
    for cfg in get_default_roles_config():
        role = existing.get(cfg["name"])
        if role is None:
            role = WorkspaceRole(
                name=cfg["name"],
                description=cfg["description"],
                permissions=cfg["permissions"],
                is_default=cfg["is_default"],
                is_system_role=cfg["is_system_role"],
                workspace_id=workspace.id,
            )
            session.add(role)
            await session.flush()
        if role.name == "Owner":
            owner_role_id = role.id

    membership_result = await session.execute(
        select(WorkspaceMembership).where(
            WorkspaceMembership.user_id == owner.id,
            WorkspaceMembership.workspace_id == workspace.id,
        )
    )
    membership = membership_result.scalar_one_or_none()
    if membership is None:
        session.add(
            WorkspaceMembership(
                user_id=owner.id,
                workspace_id=workspace.id,
                role_id=owner_role_id,
                is_owner=True,
                joined_at=datetime.now(UTC),
            )
        )
    elif not membership.is_owner:
        membership.is_owner = True
        if owner_role_id is not None:
            membership.role_id = owner_role_id


async def _top_up_wallets(
    session: AsyncSession,
    user: User,
    workspace: Workspace,
    target_micros: int,
) -> tuple[int, int]:
    """Top both wallets up to ``target_micros``; never lower an existing balance."""
    user_before = user.credit_micros_balance or 0
    workspace_before = workspace.credit_micros_balance or 0

    user_grant = max(0, target_micros - user_before)
    workspace_grant = max(0, target_micros - workspace_before)

    if user_grant > 0:
        user.credit_micros_balance = user_before + user_grant
    if workspace_grant > 0:
        workspace.credit_micros_balance = workspace_before + workspace_grant

    total_grant = user_grant + workspace_grant
    if total_grant > 0:
        # Ledger row keyed by the exact grant amounts so an identical re-run
        # hits the unique session id (no second grant) while a genuinely
        # different top-up still gets recorded.
        session_id = f"{LEDGER_SESSION_PREFIX}_{user_grant}_{workspace_grant}"
        existing = await session.execute(
            select(CreditPurchase).where(
                CreditPurchase.stripe_checkout_session_id == session_id
            )
        )
        if existing.scalar_one_or_none() is None:
            session.add(
                CreditPurchase(
                    user_id=user.id,
                    stripe_checkout_session_id=session_id,
                    quantity=1,
                    credit_micros_granted=total_grant,
                    currency="usd",
                    status=CreditPurchaseStatus.COMPLETED,
                    completed_at=datetime.now(UTC),
                )
            )

    return user_grant, workspace_grant


async def seed(database_url: str, amount_usd: Decimal) -> dict[str, object]:
    target_micros = _micros(amount_usd)
    engine, sessionmaker = make_engine_and_sessionmaker(database_url)
    try:
        await assert_engine_target(engine, database_url)
        async with seed_session(sessionmaker) as session:
            owner, user_created = await _get_or_create_user(session)
            workspace, workspace_created = await _get_or_create_workspace(
                session, owner
            )
            await _ensure_roles_and_owner_membership(session, workspace, owner)
            user_grant, workspace_grant = await _top_up_wallets(
                session, owner, workspace, target_micros
            )
            await session.commit()

            # Re-read after commit so printed balances reflect what was stored.
            await session.refresh(owner)
            await session.refresh(workspace)

            return {
                "user_id": str(owner.id),
                "user_email": OWNER_EMAIL,
                "user_created": user_created,
                "workspace_id": workspace.id,
                "workspace_name": workspace.name,
                "workspace_created": workspace_created,
                "target_micros": target_micros,
                "user_balance_micros": owner.credit_micros_balance,
                "workspace_balance_micros": workspace.credit_micros_balance,
                "user_grant_micros": user_grant,
                "workspace_grant_micros": workspace_grant,
            }
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Seed staging owner user, workspace and $50 credit (idempotent)."
    )
    add_database_url_arg(parser)
    parser.add_argument(
        "--amount-usd",
        default=str(DEFAULT_AMOUNT_USD),
        help="Credit target in USD (default: 50).",
    )
    args = parser.parse_args()

    amount = Decimal(args.amount_usd)
    if amount <= 0:
        raise SystemExit("--amount-usd must be positive")

    database_url = resolve_database_url(args.database_url)
    # app.config loads .env at import time and would otherwise re-point any
    # later os.environ lookup; pin the value the operator actually asked for.
    import os

    os.environ["DATABASE_URL"] = database_url

    result = asyncio.run(seed(database_url, amount))

    print("Staging billing seed complete:")
    print(f"  user:            {result['user_email']} (id={result['user_id']})")
    print(f"  user created:    {result['user_created']}")
    print(
        f"  workspace:       {result['workspace_name']} (id={result['workspace_id']})"
    )
    print(f"  workspace created: {result['workspace_created']}")
    print(f"  target credit:   ${Decimal(result['target_micros']) / MICROS_PER_USD}")
    print(f"  user balance:    {result['user_balance_micros'] / MICROS_PER_USD:.2f}")
    print(
        f"  workspace balance: {result['workspace_balance_micros'] / MICROS_PER_USD:.2f}"
    )
    print(
        f"  grants this run: user={result['user_grant_micros']} "
        f"workspace={result['workspace_grant_micros']} micros"
    )
    print(f"  login: {OWNER_EMAIL} / {OWNER_PASSWORD} (staging-only test cred)")
    print(f"  target db: {database_url.split('@')[-1]}")


if __name__ == "__main__":
    main()
