"""Backfill auto-assignment for leads that never got a round-robin assignment.

Bug 3 (QA-REPRO-2026-12-02): the orchestrator was constructed without Redis,
so every ``assign_leads_batch`` call failed silently and no ``lead_assignments``
rows were ever written (1372/1372 leads in workspace 1). The code fix makes
future runs fail-visible; this script repairs the existing backlog.

Idempotent: it only picks leads that are still unassigned and have no active
assignment row, and ``LeadAssignmentService.assign_leads_batch`` skips anything
already assigned. Re-running is safe.

    python scripts/backfill_lead_assignments.py --dry-run
    python scripts/backfill_lead_assignments.py --workspace-id 1
    python scripts/backfill_lead_assignments.py --workspace-id 1 --batch-size 200

Capacity note: the round-robin service honours each member's ``lead_capacity``.
If the backlog exceeds total capacity, the overflow is reported as unassigned
rather than force-assigned; raise capacity first if that is not wanted.
"""

from __future__ import annotations

import argparse
import asyncio
import logging

from sqlalchemy import func, select

from app.db import Lead, LeadAssignment, WorkspaceMembership, async_session_maker
from app.redis_client import get_redis_client
from app.services.lead_assignment_service import LeadAssignmentService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("backfill_lead_assignments")


async def _candidates(session, workspace_id: int) -> list:
    """Leads in the workspace that are unassigned and lack an active assignment."""
    active_assignment = (
        select(LeadAssignment.lead_id)
        .where(
            LeadAssignment.workspace_id == workspace_id,
            LeadAssignment.status == "assigned",
        )
    )
    stmt = (
        select(Lead.id)
        .where(
            Lead.workspace_id == workspace_id,
            Lead.assigned_to_user_id.is_(None),
            Lead.status.notin_(["lost", "won"]),
            Lead.id.notin_(active_assignment),
        )
        .order_by(Lead.created_at.asc())
    )
    return list((await session.execute(stmt)).scalars().all())


async def _member_summary(session, workspace_id: int) -> tuple[int, int]:
    stmt = select(func.count(WorkspaceMembership.user_id)).where(
        WorkspaceMembership.workspace_id == workspace_id,
        WorkspaceMembership.status == "ACTIVE",
        WorkspaceMembership.is_accepting_leads.is_(True),
    )
    members = (await session.execute(stmt)).scalar() or 0
    cap_stmt = select(
        func.coalesce(func.sum(WorkspaceMembership.lead_capacity), 0)
    ).where(
        WorkspaceMembership.workspace_id == workspace_id,
        WorkspaceMembership.status == "ACTIVE",
        WorkspaceMembership.is_accepting_leads.is_(True),
    )
    capacity = (await session.execute(cap_stmt)).scalar() or 0
    return members, int(capacity)


async def run(workspace_id: int, batch_size: int, dry_run: bool) -> int:
    async with async_session_maker() as session:
        candidates = await _candidates(session, workspace_id)
        members, capacity = await _member_summary(session, workspace_id)
        logger.info(
            "workspace=%s candidates=%d eligible_members=%d nominal_capacity=%d",
            workspace_id,
            len(candidates),
            members,
            capacity,
        )
        if dry_run:
            logger.info("dry-run: no writes")
            return 0
        if not candidates:
            return 0
        if members == 0:
            logger.error(
                "workspace=%s has no ACTIVE member accepting leads; assignments "
                "will all be reported unassigned",
                workspace_id,
            )

        redis = await get_redis_client()
        service = LeadAssignmentService(session=session, redis_client=redis)

        total_assigned = 0
        total_unassigned = 0
        for start in range(0, len(candidates), batch_size):
            chunk = candidates[start : start + batch_size]
            result = await service.assign_leads_batch(
                workspace_id=workspace_id, lead_ids=chunk
            )
            await session.commit()
            total_assigned += result.total_assigned
            total_unassigned += len(result.unassigned_lead_ids)
            logger.info(
                "batch %d-%d: assigned=%d unassigned=%d",
                start,
                start + len(chunk) - 1,
                result.total_assigned,
                len(result.unassigned_lead_ids),
            )
        if total_unassigned:
            logger.warning(
                "unassigned=%d — check member capacity (nominal=%d) or lead state",
                total_unassigned,
                capacity,
            )
        logger.info("backfill done: assigned=%d unassigned=%d", total_assigned, total_unassigned)
        return total_assigned


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace-id", type=int, default=1)
    parser.add_argument("--batch-size", type=int, default=200)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    asyncio.run(run(args.workspace_id, args.batch_size, args.dry_run))


if __name__ == "__main__":
    main()
