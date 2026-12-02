#!/usr/bin/env python3
"""Idempotent staging seed for the AnSang hunt-cycle environment.

Seeds exactly what ``AnSang/automation/nowing_hunt_cycle.py`` expects:
- User ``e2e-test@nowing.net`` / ``E2eTestPassword123!`` (credential already
  public in the AnSang repo — staging reuses it so the hunter script needs no
  edit).
- A workspace for that user. The hunt cycle hardcodes ``WORKSPACE_ID = 1``, so
  the script FAILS LOUDLY when the seeded workspace id is not 1 instead of
  letting automation silently write into the wrong workspace.
- One sample campaign row (``lead_campaigns``) + a workspace-scoped PAT
  ("API key") for SanTram, printed masked at the end.

Idempotent: check-then-insert on the user email, the (workspace, name,
direction) campaign unique key, and the PAT label. Re-running prints the same
identifiers and never duplicates rows.

Usage::

    DATABASE_URL=postgresql+asyncpg://... python scripts/seed_staging_campaign.py
    python scripts/seed_staging_campaign.py --database-url postgresql+asyncpg://...

Run AFTER ``alembic upgrade head`` and (for workspace_id == 1) on a fresh
database where the seeded workspace is the first one ever created — i.e. run
THIS script BEFORE ``seed_staging_billing.py`` on a fresh database, otherwise
the billing workspace takes id 1 and this script refuses to continue. No
schema changes; if the environment requires more tables/columns, STOP and
report rather than migrating here.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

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

# Credit billing for lead-gen resolves ``Workspace.user_id`` and debits THAT
# user's wallet, so the hunt-cycle account needs credit of its own — the
# billing seed only funds the staging owner. Reuse its top-up helper.
from seed_staging_billing import (  # noqa: E402
    DEFAULT_AMOUNT_USD,
    _micros,
    _top_up_wallets,
)
from sqlalchemy import select  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

from app.db import (  # noqa: E402
    PersonalAccessToken,
    User,
    Workspace,
    WorkspaceMembership,
    WorkspaceRole,
)
from app.db.permissions import get_default_roles_config  # noqa: E402
from app.utils.pat import generate_pat, hash_pat, token_prefix  # noqa: E402

E2E_EMAIL = "e2e-test@nowing.net"
E2E_PASSWORD = "E2eTestPassword123!"
E2E_WORKSPACE_NAME = "AnSang Hunt Workspace"
REQUIRED_WORKSPACE_ID = 1
CAMPAIGN_NAME = "AnSang B2B — shop trầm & đồ thờ (HN)"
CAMPAIGN_DIRECTION = "demand"
CAMPAIGN_QUERY = (
    "Shop trầm hương, cửa hàng nhang trầm, cửa hàng đồ thờ cúng "
    "có thông tin liên hệ tại Hà Nội"
)
PAT_LABEL = "santram-hunt-cycle-api-key"
PAT_DAYS = 365


class WorkspaceIdMismatchError(RuntimeError):
    """Raised when the seeded workspace id is not the hardcoded hunter id."""


def _mask(value: str) -> str:
    if len(value) <= 10:
        return value[:4] + "…"
    return f"{value[:8]}…{value[-4:]}"


async def _get_or_create_user(session: AsyncSession) -> tuple[User, bool]:
    result = await session.execute(select(User).where(User.email == E2E_EMAIL))
    user = result.scalar_one_or_none()
    if user is not None:
        return user, False

    helper = PasswordHelper()
    user = User(
        email=E2E_EMAIL,
        hashed_password=helper.hash(E2E_PASSWORD),
        is_active=True,
        is_superuser=False,
        is_verified=True,
        display_name="E2E Test",
    )
    session.add(user)
    await session.flush()
    return user, True


async def _get_or_create_workspace(
    session: AsyncSession, owner: User
) -> tuple[Workspace, bool]:
    result = await session.execute(
        select(Workspace).where(
            Workspace.name == E2E_WORKSPACE_NAME,
            Workspace.user_id == owner.id,
        )
    )
    workspace = result.scalar_one_or_none()
    if workspace is not None:
        return workspace, False

    workspace = Workspace(
        name=E2E_WORKSPACE_NAME,
        description="Seeded workspace for the AnSang hunt cycle (WORKSPACE_ID=1)",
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


async def _get_or_create_campaign(
    session: AsyncSession, workspace_id: int, owner_id: UUID
) -> tuple[object, bool, str]:
    """Get-or-create the sample campaign via the unique (workspace, name, direction) key.

    Returns ``(campaign_id, created, mode)`` where mode is ``"table"`` when the
    ``lead_campaigns`` table exists (Epic 44.1+) or ``"artifact"`` when this
    branch predates Epic 44 — in which case the campaign spec is written to a
    JSON artifact and ``campaign_id`` is None. Never raises for a missing table:
    the seed must still deliver the workspace + credentials the hunter needs.
    """
    from sqlalchemy.dialects.postgresql import insert as pg_insert

    from app.db.base import Base

    lead_campaigns = Base.metadata.tables.get("lead_campaigns")
    if lead_campaigns is None:
        return None, False, "artifact"

    stmt = (
        pg_insert(lead_campaigns)
        .values(
            id=uuid4(),
            workspace_id=workspace_id,
            name=CAMPAIGN_NAME,
            direction=CAMPAIGN_DIRECTION,
            source="created",
            created_by=owner_id,
            input_payload={
                "name": CAMPAIGN_NAME,
                "workspace_id": workspace_id,
                "direction": CAMPAIGN_DIRECTION,
                "query": CAMPAIGN_QUERY,
            },
        )
        .on_conflict_do_nothing(index_elements=["workspace_id", "name", "direction"])
        .returning(lead_campaigns.c.id)
    )
    result = await session.execute(stmt)
    row = result.first()
    if row is not None:
        return row[0], True, "table"

    existing = await session.execute(
        select(lead_campaigns.c.id).where(
            lead_campaigns.c.workspace_id == workspace_id,
            lead_campaigns.c.name == CAMPAIGN_NAME,
            lead_campaigns.c.direction == CAMPAIGN_DIRECTION,
        )
    )
    found = existing.scalar_one_or_none()
    if found is None:
        raise RuntimeError("campaign insert lost the race and re-select found nothing")
    return found, False, "table"


async def _get_or_create_pat(
    session: AsyncSession, user: User, workspace_id: int
) -> tuple[str | None, bool]:
    """Create a workspace-scoped self_host PAT for SanTram (shown once).

    Returns ``(token, created)``; token is None when the PAT already exists —
    plaintext is never stored, so a re-run cannot re-print the original value.
    Delete the row (or pass --rotate-pat) to mint a new one.
    """
    result = await session.execute(
        select(PersonalAccessToken).where(
            PersonalAccessToken.user_id == user.id,
            PersonalAccessToken.label == PAT_LABEL,
        )
    )
    existing = result.scalars().first()
    if existing is not None:
        return None, False

    token = generate_pat()
    session.add(
        PersonalAccessToken(
            user_id=user.id,
            token_hash=hash_pat(token),
            token_prefix=token_prefix(token),
            label=PAT_LABEL,
            expires_at=datetime.now(UTC) + timedelta(days=PAT_DAYS),
            token_kind="self_host",
            workspace_id=workspace_id,
        )
    )
    await session.flush()
    return token, True


async def _rotate_pat(session: AsyncSession, user: User) -> None:
    result = await session.execute(
        select(PersonalAccessToken).where(
            PersonalAccessToken.user_id == user.id,
            PersonalAccessToken.label == PAT_LABEL,
        )
    )
    for pat in result.scalars().all():
        await session.delete(pat)


async def seed(
    database_url: str, rotate_pat: bool, credit_usd: Decimal
) -> dict[str, object]:
    engine, sessionmaker = make_engine_and_sessionmaker(database_url)
    try:
        await assert_engine_target(engine, database_url)
        async with seed_session(sessionmaker) as session:
            owner, user_created = await _get_or_create_user(session)
            workspace, workspace_created = await _get_or_create_workspace(
                session, owner
            )
            await _ensure_roles_and_owner_membership(session, workspace, owner)

            if rotate_pat:
                await _rotate_pat(session, owner)

            credit_grant = (0, 0)
            if credit_usd > 0:
                credit_grant = await _top_up_wallets(
                    session, owner, workspace, _micros(credit_usd)
                )

            (
                campaign_id,
                campaign_created,
                campaign_mode,
            ) = await _get_or_create_campaign(session, workspace.id, owner.id)
            pat_token, pat_created = await _get_or_create_pat(
                session, owner, workspace.id
            )
            await session.commit()
            await session.refresh(owner)
            await session.refresh(workspace)

            return {
                "user_email": E2E_EMAIL,
                "user_created": user_created,
                "workspace_id": workspace.id,
                "workspace_created": workspace_created,
                "workspace_name": workspace.name,
                "campaign_id": (str(campaign_id) if campaign_id is not None else None),
                "campaign_created": campaign_created,
                "campaign_mode": campaign_mode,
                "pat_created": pat_created,
                "pat_token": pat_token,
                "credit_grant_micros": sum(credit_grant),
                "user_balance_micros": owner.credit_micros_balance,
                "workspace_balance_micros": workspace.credit_micros_balance,
            }
    finally:
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Seed the AnSang hunt-cycle environment "
            "(e2e user, workspace_id=1, campaign, API key) — idempotent."
        )
    )
    add_database_url_arg(parser)
    parser.add_argument(
        "--rotate-pat",
        action="store_true",
        help="Delete the existing hunt-cycle PAT first so a new token is minted.",
    )
    parser.add_argument(
        "--credit-usd",
        default=str(DEFAULT_AMOUNT_USD),
        help=(
            "Credit target for the e2e user + its workspace wallet in USD "
            "(default: 50). Lead-gen billing debits Workspace.user_id's wallet, "
            "so the hunt-cycle account needs its own credit."
        ),
    )
    parser.add_argument(
        "--campaign-artifact",
        type=Path,
        default=None,
        help=(
            "Where to write the campaign spec JSON when the lead_campaigns "
            "table is absent on this branch (default: "
            "nowing_backend/.seed_artifacts/staging_campaign.json)."
        ),
    )
    args = parser.parse_args()

    credit_usd = Decimal(args.credit_usd)
    if credit_usd < 0:
        raise SystemExit("--credit-usd must be >= 0")

    database_url = resolve_database_url(args.database_url)
    import os

    os.environ["DATABASE_URL"] = database_url

    result = asyncio.run(
        seed(database_url, rotate_pat=args.rotate_pat, credit_usd=credit_usd)
    )

    workspace_id = result["workspace_id"]
    if workspace_id != REQUIRED_WORKSPACE_ID:
        raise SystemExit(
            f"FAIL: seeded workspace id is {workspace_id}, but the hunt cycle "
            f"hardcodes WORKSPACE_ID={REQUIRED_WORKSPACE_ID}. Run this script "
            "on a fresh database (or clean non-1 workspaces) — refusing to "
            "continue silently wrong."
        )

    artifact_path: Path | None = None
    if result["campaign_mode"] == "artifact":
        artifact_path = args.campaign_artifact or (
            _PROJECT_ROOT / ".seed_artifacts" / "staging_campaign.json"
        )
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        artifact_path.write_text(
            json.dumps(
                {
                    "campaign_id": None,
                    "workspace_id": workspace_id,
                    "name": CAMPAIGN_NAME,
                    "direction": CAMPAIGN_DIRECTION,
                    "query": CAMPAIGN_QUERY,
                    "note": (
                        "lead_campaigns table not on this branch (Epic 44 lives "
                        "on main); campaign spec recorded as an artifact."
                    ),
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    print("Staging campaign seed complete:")
    print(f"  target db:  {database_url.split('@')[-1]}")
    print(f"  user:      {result['user_email']} (created={result['user_created']})")
    print(
        f"  workspace: {result['workspace_name']} id={workspace_id} "
        f"(created={result['workspace_created']})"
    )
    if artifact_path is not None:
        print(
            "  campaign:  ARTIFACT — lead_campaigns table is not on this "
            "branch (Epic 44 is on main)"
        )
        print(f"             spec written to {artifact_path}")
    else:
        print(
            f"  campaign:  id={result['campaign_id']} "
            f"(created={result['campaign_created']})"
        )
    print(f"             name={CAMPAIGN_NAME!r}")
    print(
        f"  e2e wallet: user={result['user_balance_micros'] / 1_000_000:.2f} "
        f"workspace={result['workspace_balance_micros'] / 1_000_000:.2f} "
        f"(granted {result['credit_grant_micros']} micros this run)"
    )
    if result["pat_created"]:
        token = result["pat_token"]
        assert isinstance(token, str)
        print(f"  API key:   {token}")
        print(f"             masked: {_mask(token)}")
    else:
        print(
            "  API key:   (already exists — plaintext is not stored; "
            "rerun with --rotate-pat to mint a new one)"
        )
    print()
    print("Copy vào biên bản T7:")
    print(f"  WORKSPACE_ID = {workspace_id}")
    print(f"  CAMPAIGN_ID  = {result['campaign_id'] or '(artifact — see path above)'}")
    print(
        f"  CREDIT       = ${Decimal(int(result['user_balance_micros'])) / 1_000_000:.2f} "
        "(user wallet)"
    )
    if result["pat_created"]:
        token = result["pat_token"]
        assert isinstance(token, str)
        print(f"  API_KEY      = {token}")
    print(f"  E2E login    = {E2E_EMAIL} / {E2E_PASSWORD}")


if __name__ == "__main__":
    main()
