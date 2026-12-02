"""Integration tests for Bug 2 fix — workspace owner credit resolution.

QA-REPRO-2026-12-02 bug 2: the background pipeline called micro_batch with
user_id=None, so credit_reserve always returned BLOCKED and every
micro-extraction chunk degraded even though the owner wallet had funds.
Fix resolves the workspace owner once and bills them; missing owner raises
before any LLM call.

Covers AC-B2-5:
- T-owner: owner with balance → credit_reserve allowed; orchestrator passes
  the resolved owner id (not None) into micro_batch.
- T-none: workspace without owner → WorkspaceOwnerNotFound raised before LLM.
"""

from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest

from app.db import User
from app.lead_intelligence.services.lead_gen_orchestrator import (
    LeadGenOrchestrator,
    WorkspaceOwnerNotFound,
)
from app.services.token_quota_service import TokenQuotaService

pytestmark = [pytest.mark.integration]


@pytest.mark.asyncio
async def test_owner_with_balance_reserve_allowed(db_session, db_user, db_workspace):
    """T-owner: credit_reserve against the resolved owner succeeds."""
    db_user.credit_micros_balance = 99_358_560
    db_user.credit_micros_reserved = 0
    await db_session.flush()

    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=db_workspace.user_id,
        request_id="bug2-fix-owner",
        reserve_micros=216_000,
    )
    assert result.allowed is True


@pytest.mark.asyncio
async def test_score_and_enrich_passes_resolved_owner_to_micro_batch(
    db_session, db_user, db_workspace, monkeypatch
):
    """T-none (inverse): micro_batch receives the owner id, never None."""
    from app.lead_intelligence.adapters.base import NormalizedLead

    orchestrator = LeadGenOrchestrator()

    # Force every lead into the micro-candidate bucket (low completeness).
    lead = NormalizedLead(
        source_name="batdongsan",
        source_id="bds_bug2",
        company_name="Low Confidence Co",
        canonical_domain="lowconf.vn",
        confidence_score=10.0,
    )

    captured: dict = {}

    async def fake_micro_batch(records, workspace_id, user_id=None):
        captured["user_id"] = user_id
        captured["workspace_id"] = workspace_id
        return records

    # The orchestrator module holds its own MicroExtractionWorker binding.
    import app.lead_intelligence.services.lead_gen_orchestrator as lgo

    class _FakeWorker:
        async def micro_batch(self, records, workspace_id, user_id=None):
            return await fake_micro_batch(records, workspace_id, user_id)

    monkeypatch.setattr(lgo, "MicroExtractionWorker", _FakeWorker)

    await orchestrator._score_and_enrich(
        [lead], workspace_id=db_workspace.id, db_session=db_session
    )

    assert captured.get("user_id") == db_user.id
    assert captured.get("user_id") is not None


@pytest.mark.asyncio
async def test_missing_owner_raises_before_llm(db_session, db_workspace):
    """T-none: workspace without owner → WorkspaceOwnerNotFound, no LLM call."""
    orchestrator = LeadGenOrchestrator()

    # A workspace id that does not exist in DB.
    with pytest.raises(WorkspaceOwnerNotFound):
        await orchestrator._resolve_workspace_owner_id(999_999)
