"""Idempotency integration tests for the staging seed scripts.

Each seed is run twice against the shared integration test database and the
second run must leave the row counts and balances identical (check-then-insert
on unique keys — no duplicates, no re-granted credit).
"""

from __future__ import annotations

import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from tests.integration.conftest import TEST_DATABASE_URL

_SCRIPTS_DIR = Path(__file__).resolve().parents[3] / "scripts"
# seed_staging_campaign imports the billing helpers as a sibling module.
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))


def _load_script(module_name: str, script_name: str):
    spec = importlib.util.spec_from_file_location(
        module_name, _SCRIPTS_DIR / f"{script_name}.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def billing_seed():
    return _load_script("seed_staging_billing_idem", "seed_staging_billing")


@pytest.fixture
def campaign_seed():
    return _load_script("seed_staging_campaign_idem", "seed_staging_campaign")


async def _counts(session: AsyncSession) -> dict[str, int]:
    rows = (
        await session.execute(
            text(
                "SELECT 'user', count(*) FROM \"user\" WHERE email IN "
                "(:billing_email, :campaign_email) UNION ALL "
                "SELECT 'workspace', count(*) FROM workspaces WHERE name IN "
                "(:billing_ws, :campaign_ws) UNION ALL "
                "SELECT 'pat', count(*) FROM personal_access_tokens WHERE "
                "label = :pat_label UNION ALL "
                "SELECT 'ledger', count(*) FROM credit_purchases WHERE "
                "stripe_checkout_session_id LIKE :ledger_prefix"
            ),
            {
                "billing_email": "staging-owner@nowing.net",
                "campaign_email": "e2e-test@nowing.net",
                "billing_ws": "Staging Owner Workspace",
                "campaign_ws": "AnSang Hunt Workspace",
                "pat_label": "santram-hunt-cycle-api-key",
                "ledger_prefix": "seed_staging_billing%",
            },
        )
    ).all()
    return {name: int(count) for name, count in rows}


async def _balances(session: AsyncSession) -> dict[str, int]:
    rows = (
        await session.execute(
            text(
                'SELECT u.email, u.credit_micros_balance FROM "user" u '
                "WHERE u.email IN (:billing_email, :campaign_email)"
            ),
            {
                "billing_email": "staging-owner@nowing.net",
                "campaign_email": "e2e-test@nowing.net",
            },
        )
    ).all()
    return {email: int(balance or 0) for email, balance in rows}


@pytest.mark.integration
async def test_billing_seed_is_idempotent(db_session: AsyncSession, billing_seed):
    # The test DB may already hold earlier seed rows; capture the "after first
    # run" state and require the second run to reproduce it exactly.
    await billing_seed.seed(TEST_DATABASE_URL, Decimal("50"))
    counts_after_first = await _counts(db_session)
    balances_after_first = await _balances(db_session)

    result = await billing_seed.seed(TEST_DATABASE_URL, Decimal("50"))

    assert result["user_created"] is False
    assert result["workspace_created"] is False
    assert result["user_grant_micros"] == 0
    assert result["workspace_grant_micros"] == 0
    assert await _counts(db_session) == counts_after_first
    assert await _balances(db_session) == balances_after_first
    assert balances_after_first["staging-owner@nowing.net"] >= 50_000_000


@pytest.mark.integration
async def test_campaign_seed_is_idempotent(db_session: AsyncSession, campaign_seed):
    await campaign_seed.seed(
        TEST_DATABASE_URL, rotate_pat=False, credit_usd=Decimal("50")
    )
    counts_after_first = await _counts(db_session)
    balances_after_first = await _balances(db_session)

    result = await campaign_seed.seed(
        TEST_DATABASE_URL, rotate_pat=False, credit_usd=Decimal("50")
    )

    assert result["user_created"] is False
    assert result["workspace_created"] is False
    assert result["campaign_mode"] in {"table", "artifact"}
    assert result["credit_grant_micros"] == 0
    assert result["pat_created"] is False  # plaintext never re-issued
    assert await _counts(db_session) == counts_after_first
    assert await _balances(db_session) == balances_after_first
    assert balances_after_first["e2e-test@nowing.net"] >= 50_000_000
    assert isinstance(result["workspace_id"], int)


@pytest.mark.integration
async def test_campaign_seed_artifact_mode_without_epic44(
    db_session: AsyncSession, campaign_seed
):
    """Branches without Epic 44 must not raise — campaign ships as an artifact."""
    from app.db.base import Base

    if Base.metadata.tables.get("lead_campaigns") is not None:
        pytest.skip("Epic 44 lead_campaigns table present — artifact mode N/A")

    result = await campaign_seed.seed(
        TEST_DATABASE_URL, rotate_pat=False, credit_usd=Decimal("0")
    )
    assert result["campaign_mode"] == "artifact"
    assert result["campaign_id"] is None
    assert isinstance(result["workspace_id"], int)
