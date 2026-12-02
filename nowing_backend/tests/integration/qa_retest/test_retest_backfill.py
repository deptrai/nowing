"""QA RETEST (independent) — Scope item 6: backfill script.

Branch: feature/fix-batch-persist-credit-assignee @ 790deb75f.
Script: nowing_backend/scripts/backfill_lead_assignments.py

Verifies, on a real Postgres:
  - --dry-run reports the correct count of unassigned leads.
  - real run creates lead_assignments; running twice is idempotent (no dupes).
  - member lead_capacity is honoured (overflow reported unassigned).

The script owns its own session (async_session_maker); the integration fixture
wraps an outer transaction, so a separate session cannot see uncommitted
fixtures. We exercise the script's real functions (_candidates, _member_summary,
LeadAssignmentService.assign_leads_batch) against the shared db_session — the
same code paths run() uses — and assert the outcomes the CLI reports.
"""

from __future__ import annotations

import importlib.util
import sys
import uuid
from pathlib import Path

import pytest
from sqlalchemy import func, select

from app.db import Lead, LeadAssignment, WorkspaceMembership

pytestmark = [pytest.mark.integration]


def _load_script_module():
    path = (
        Path(__file__).resolve().parents[3]
        / "scripts"
        / "backfill_lead_assignments.py"
    )
    spec = importlib.util.spec_from_file_location("qa_backfill_script", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["qa_backfill_script"] = module
    spec.loader.exec_module(module)
    return module


def _mk_lead(workspace_id: int, i: int) -> Lead:
    return Lead(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        source="qa_retest_backfill",
        company_name=f"QA Backfill Co {i}",
        value_hmac=f"qa-backfill-{uuid.uuid4().hex}",
        status="new",
    )


async def _enable_member(db_session, workspace_id, user_id, capacity: int):
    membership = (
        await db_session.execute(
            select(WorkspaceMembership).where(
                WorkspaceMembership.workspace_id == workspace_id,
                WorkspaceMembership.user_id == user_id,
            )
        )
    ).scalar_one()
    membership.status = "ACTIVE"
    membership.is_accepting_leads = True
    membership.lead_capacity = capacity
    await db_session.flush()
    return membership


def _redis():
    """Dedicated redis DB index so the cursor is isolated."""
    import redis.asyncio as aioredis

    return aioredis.from_url("redis://localhost:6379/14", decode_responses=True)


@pytest.mark.asyncio
async def test_dry_run_counts_unassigned_leads(db_session, db_user, db_workspace):
    """_candidates (the dry-run count source) reports exactly the unassigned leads."""
    mod = _load_script_module()
    await _enable_member(db_session, db_workspace.id, db_user.id, capacity=100)

    leads = [_mk_lead(db_workspace.id, i) for i in range(5)]
    db_session.add_all(leads)
    await db_session.flush()

    candidates = await mod._candidates(db_session, db_workspace.id)
    assert len(candidates) == 5, f"dry-run count should be 5, got {len(candidates)}"

    # Already-assigned leads are excluded.
    leads[0].assigned_to_user_id = db_user.id
    await db_session.flush()
    candidates = await mod._candidates(db_session, db_workspace.id)
    assert len(candidates) == 4
    assert leads[0].id not in candidates


@pytest.mark.asyncio
async def test_member_summary_reports_capacity(db_session, db_user, db_workspace):
    mod = _load_script_module()
    await _enable_member(db_session, db_workspace.id, db_user.id, capacity=7)
    members, capacity = await mod._member_summary(db_session, db_workspace.id)
    assert members >= 1
    assert capacity >= 7


@pytest.mark.asyncio
async def test_backfill_is_idempotent(db_session, db_user, db_workspace):
    """Running the assignment twice must not create duplicate assignments."""
    mod = _load_script_module()
    from app.services.lead_assignment_service import LeadAssignmentService

    await _enable_member(db_session, db_workspace.id, db_user.id, capacity=100)

    leads = [_mk_lead(db_workspace.id, i) for i in range(4)]
    db_session.add_all(leads)
    await db_session.flush()

    r = _redis()
    await r.flushdb()
    service = LeadAssignmentService(session=db_session, redis_client=r)

    # First run — the "backfill".
    candidates = await mod._candidates(db_session, db_workspace.id)
    first = await service.assign_leads_batch(
        workspace_id=db_workspace.id, lead_ids=candidates
    )
    await db_session.flush()
    assert first.total_assigned == 4

    count1 = (
        await db_session.execute(
            select(func.count(LeadAssignment.id)).where(
                LeadAssignment.workspace_id == db_workspace.id
            )
        )
    ).scalar_one()
    assert count1 == 4

    # Second run — candidates should now be empty (all assigned).
    candidates2 = await mod._candidates(db_session, db_workspace.id)
    assert candidates2 == [], "idempotency: no unassigned candidates after first run"

    # Even if we force the same ids through again, no duplicate active rows.
    second = await service.assign_leads_batch(
        workspace_id=db_workspace.id, lead_ids=[l.id for l in leads]
    )
    await db_session.flush()
    active = (
        await db_session.execute(
            select(func.count(LeadAssignment.id)).where(
                LeadAssignment.workspace_id == db_workspace.id,
                LeadAssignment.status == "assigned",
            )
        )
    ).scalar_one()
    assert active == 4, f"duplicate assignments created: {active} active rows (expected 4)"
    assert second.total_assigned == 0  # already assigned → nothing new


@pytest.mark.asyncio
async def test_backfill_honours_lead_capacity(db_session, db_user, db_workspace):
    """Capacity-limited members absorb only `capacity` leads; the rest stay unassigned."""
    mod = _load_script_module()
    from app.services.lead_assignment_service import LeadAssignmentService

    await _enable_member(db_session, db_workspace.id, db_user.id, capacity=2)

    leads = [_mk_lead(db_workspace.id, i) for i in range(5)]
    db_session.add_all(leads)
    await db_session.flush()

    r = _redis()
    await r.flushdb()
    service = LeadAssignmentService(session=db_session, redis_client=r)

    candidates = await mod._candidates(db_session, db_workspace.id)
    result = await service.assign_leads_batch(
        workspace_id=db_workspace.id, lead_ids=candidates
    )
    await db_session.flush()

    assert result.total_assigned == 2, (
        f"capacity=2 must cap assignment at 2, got {result.total_assigned}"
    )
    assert len(result.unassigned_lead_ids) == 3

    assigned_total = (
        await db_session.execute(
            select(func.count(Lead.id)).where(
                Lead.workspace_id == db_workspace.id,
                Lead.assigned_to_user_id.isnot(None),
            )
        )
    ).scalar_one()
    assert assigned_total == 2
