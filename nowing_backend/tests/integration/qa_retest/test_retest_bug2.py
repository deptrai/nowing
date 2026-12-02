"""QA RETEST (independent) — Bug 2 regression.

Branch: feature/fix-batch-persist-credit-assignee @ fe6bde7fe + 790deb75f.
Dossier: docs/qa/QA-REPRO-2026-12-02-bug1-bug2.md.

Scope item 3 — Bug 2 regression:
  The micro-extraction path must debit the WORKSPACE OWNER's wallet, never
  user_id=NULL. When the owner has funds there must be no DENIED. When the
  workspace has no resolvable owner the pipeline must fail fast BEFORE any LLM
  call (AC-B2-3), not degrade silently per chunk.

These tests assert the actual money movement (credit_micros_reserved) and the
actual call arguments reaching MicroExtractionWorker, not just source text.
"""

from __future__ import annotations

import inspect
import uuid

import pytest

from app.db import User, Workspace
from app.lead_intelligence.adapters.base import NormalizedLead
from app.lead_intelligence.services.lead_gen_orchestrator import (
    LeadGenOrchestrator,
    WorkspaceOwnerNotFound,
)
from app.services.token_quota_service import TokenQuotaService

pytestmark = [pytest.mark.integration]

_RESERVE = 216_000  # same order of magnitude as production log: 216000 micro-USD


def _low_confidence_lead() -> NormalizedLead:
    """A lead that ConfidenceGate routes into the micro-candidate bucket."""
    return NormalizedLead(
        source_name="qa_retest",
        source_id=f"qa-b2-{uuid.uuid4().hex[:8]}",
        company_name="QA Low Confidence Co",
        canonical_domain=f"qa-b2-{uuid.uuid4().hex[:6]}.example",
        confidence_score=5.0,
    )


async def _wallet(session, user_id) -> tuple[int, int]:
    user = await session.get(User, user_id)
    return user.credit_micros_balance, user.credit_micros_reserved


# ---------------------------------------------------------------------------
# Baseline: user_id=None is still BLOCKED — this is the trap the fix must avoid.
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_user_none_reserve_is_blocked_baseline(db_session):
    """Sanity: the historical failure mode is real and unchanged at the quota layer."""
    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=None,
        request_id="qa-retest-b2-none",
        reserve_micros=_RESERVE,
    )
    assert result.allowed is False
    assert result.status.name == "BLOCKED"


# ---------------------------------------------------------------------------
# Owner resolution + money movement
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_owner_wallet_is_debited_not_null(db_session, db_user, db_workspace):
    """credit_reserve against the resolved owner actually moves money on THAT wallet."""
    db_user.credit_micros_balance = 99_358_560
    db_user.credit_micros_reserved = 0
    await db_session.flush()

    before_balance, before_reserved = await _wallet(db_session, db_user.id)

    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=db_workspace.user_id,
        request_id="qa-retest-b2-owner",
        reserve_micros=_RESERVE,
    )

    assert result.allowed is True, (
        f"owner with {before_balance} micro-USD must not be DENIED for {_RESERVE}"
    )

    after_balance, after_reserved = await _wallet(db_session, db_user.id)
    # Money-adjacent assertion: the hold is recorded exactly, no more no less.
    assert after_reserved == before_reserved + _RESERVE
    assert after_balance == before_balance  # reserve does not debit balance yet


@pytest.mark.asyncio
async def test_owner_resolution_returns_workspace_owner(db_session, db_user, db_workspace):
    """_resolve_workspace_owner_id must return the workspace's owner id."""
    orchestrator = LeadGenOrchestrator()
    resolved = await orchestrator._resolve_workspace_owner_id(
        db_workspace.id, db_session=db_session
    )
    assert resolved == db_workspace.user_id == db_user.id


@pytest.mark.asyncio
async def test_second_reserve_blocked_when_owner_out_of_money(db_session, db_user, db_workspace):
    """When the owner genuinely cannot cover the hold, DENIED is correct behaviour.

    This proves the fix did not just silence the error — the quota gate still
    enforces balance, so 'no DENIED when owner has money' is meaningful.
    """
    db_user.credit_micros_balance = _RESERVE - 1
    db_user.credit_micros_reserved = 0
    await db_session.flush()

    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=db_workspace.user_id,
        request_id="qa-retest-b2-poor",
        reserve_micros=_RESERVE,
    )
    assert result.allowed is False
    assert result.status.name == "BLOCKED"


# ---------------------------------------------------------------------------
# The pipeline actually passes the owner id into micro_batch
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_score_and_enrich_passes_owner_id_to_micro_batch(
    db_session, db_user, db_workspace, monkeypatch
):
    """End-to-end at the orchestrator boundary: micro_batch receives the owner id.

    We replace MicroExtractionWorker with a recorder so no LLM is called, but the
    argument that would reach credit_reserve is captured verbatim.
    """
    import app.lead_intelligence.services.lead_gen_orchestrator as lgo

    captured: dict = {}

    class _Recorder:
        async def micro_batch(self, records, workspace_id, user_id=None):
            captured["user_id"] = user_id
            captured["workspace_id"] = workspace_id
            captured["n_records"] = len(records)
            return records

    monkeypatch.setattr(lgo, "MicroExtractionWorker", _Recorder)

    orchestrator = LeadGenOrchestrator()
    await orchestrator._score_and_enrich(
        [_low_confidence_lead()],
        workspace_id=db_workspace.id,
        db_session=db_session,
    )

    assert captured.get("n_records") == 1, "lead should have reached micro-candidates"
    assert captured.get("user_id") == db_user.id, (
        f"micro_batch got user_id={captured.get('user_id')!r}; "
        "expected the workspace owner id, never None"
    )
    assert captured.get("user_id") is not None


@pytest.mark.asyncio
async def test_score_and_enrich_without_db_session_still_resolves_owner(
    db_session, db_user, db_workspace, monkeypatch
):
    """The request-less path (self.db) must also resolve the owner.

    execute_multi_source_lead_gen is called with db_session=None by some call
    sites; the resolver must fall back to its own session rather than crash.
    """
    import app.lead_intelligence.services.lead_gen_orchestrator as lgo

    captured: dict = {}

    class _Recorder:
        async def micro_batch(self, records, workspace_id, user_id=None):
            captured["user_id"] = user_id
            return records

    monkeypatch.setattr(lgo, "MicroExtractionWorker", _Recorder)

    orchestrator = LeadGenOrchestrator(db=db_session)
    await orchestrator._score_and_enrich(
        [_low_confidence_lead()], workspace_id=db_workspace.id
    )
    assert captured.get("user_id") == db_user.id


# ---------------------------------------------------------------------------
# Fail-fast when there is no owner (AC-B2-3)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_missing_owner_fails_fast_before_any_llm_call(
    db_session, db_workspace, monkeypatch
):
    """A workspace with no owner must raise BEFORE micro_batch is invoked.

    We assert the worker was never constructed/called — the whole point of
    fail-fast is that no LLM spend happens on an unbillable pipeline.
    """
    import app.lead_intelligence.services.lead_gen_orchestrator as lgo

    called = {"n": 0}

    class _Exploding:
        def __init__(self, *a, **k):
            called["n"] += 1

        async def micro_batch(self, *a, **k):  # pragma: no cover - must not run
            raise AssertionError("micro_batch must not be called without an owner")

    monkeypatch.setattr(lgo, "MicroExtractionWorker", _Exploding)

    orchestrator = LeadGenOrchestrator()
    # Workspace id that does not exist → no owner row.
    with pytest.raises(WorkspaceOwnerNotFound):
        await orchestrator._score_and_enrich(
            [_low_confidence_lead()],
            workspace_id=999_999,
            db_session=db_session,
        )
    assert called["n"] == 0, "worker was constructed before the owner check"


@pytest.mark.asyncio
async def test_workspace_without_owner_row_raises(db_session):
    """Direct resolver check: unknown workspace id → WorkspaceOwnerNotFound."""
    orchestrator = LeadGenOrchestrator()
    with pytest.raises(WorkspaceOwnerNotFound) as excinfo:
        await orchestrator._resolve_workspace_owner_id(999_999, db_session=db_session)
    assert "no resolvable owner" in str(excinfo.value)


# ---------------------------------------------------------------------------
# Source-level guard: the hardcoded user_id=None must be gone.
# ---------------------------------------------------------------------------


def test_no_hardcoded_user_none_in_score_and_enrich():
    src = inspect.getsource(LeadGenOrchestrator._score_and_enrich)
    assert "user_id=None" not in src
    assert "_resolve_workspace_owner_id" in src


def test_workspace_owner_not_found_is_exported():
    """Callers must be able to catch the fail-fast error by name."""
    assert issubclass(WorkspaceOwnerNotFound, Exception)
