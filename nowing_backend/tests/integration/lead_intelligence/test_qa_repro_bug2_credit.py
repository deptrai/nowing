"""QA Repro 2026-12-02 — Bug 2: hybrid_llm credit=0 vì user_id=None.

INDEPENDENT REPRODUCTION (QA-gate, KHÔNG fix code). Chạy trên test Postgres
riêng. Không đụng DB live.

Code path production:
  lead_gen_orchestrator.py:586-592  micro_batch(..., user_id=None)
  → micro_extraction_worker.py:217  HybridLLMRequest(user_id=None)
  → hybrid_llm router → billable_calls.py:317-329 billable_call(user_id=None)
  → token_quota_service.py:536-582 credit_reserve: select(User).where(User.id == None)
    → user is None → QuotaResult(allowed=False, BLOCKED) → QuotaInsufficientError
  → micro_extraction_worker.py:111-119 chunk degraded (WARNING log), needs_enrichment=True

Chạy:
  cd nowing_backend && TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:55444/nowing_test \
    AUTH_TYPE=LOCAL uv run pytest tests/integration/lead_intelligence/test_qa_repro_bug2_credit.py -m integration -v
"""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import select

from app.db import User
from app.services.token_quota_service import TokenQuotaService

pytestmark = [pytest.mark.integration]


@pytest.mark.asyncio
async def test_repro_credit_reserve_user_none_is_blocked(db_session):
    """B2-AC1: credit_reserve(user_id=None) → allowed=False, BLOCKED, không tra được ví.

    Đây là lỗi code-path: user_id=None không resolve về workspace owner —
    select(User).where(User.id == None) trả None → BLOCKED vĩnh viễn, bất kể
    workspace owner có bao nhiêu tiền trong ví.
    """
    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=None,
        request_id="qa-repro-bug2",
        reserve_micros=216000,
    )
    assert result.allowed is False
    assert result.status.name == "BLOCKED"

    # Evidence quan trọng: owner của ví KHÔNG bị đụng tới — không có reservation
    # nào được ghi, không có user row nào bị lock. Đây là "tra ví sai, không phải
    # hết tiền" khi ví owner còn tiền.


@pytest.mark.asyncio
async def test_repro_owner_with_balance_would_pass_but_pipeline_never_resolves_it(db_session):
    """B2-AC2: ví owner CÒN TIỀN thì credit_reserve(user_id=owner_id) allowed=True.

    Chứng minh: QuotaInsufficientError trong log không phản ánh "hết tiền thật" —
    chỉ là pipeline không resolve owner. (Bug 2 là design flaw, không phải cạn ví.)
    """
    user = User(
        id=uuid.uuid4(),
        email="qa-bug2-owner@nowing.net",
        hashed_password="hashed",
        is_active=True,
        is_verified=True,
        credit_micros_balance=99358560,  # ~$99.36 — như workspace 1 trên live
        credit_micros_reserved=0,
    )
    db_session.add(user)
    await db_session.flush()

    result = await TokenQuotaService.credit_reserve(
        db_session=db_session,
        user_id=user.id,
        request_id="qa-repro-bug2-owner",
        reserve_micros=216000,
    )
    assert result.allowed is True
    assert result.balance == 99358560


@pytest.mark.asyncio
async def test_repro_orchestrator_resolves_owner_instead_of_user_none(db_session, db_user, db_workspace):
    """B2-AC3 (post-fix): orchestrator KHÔNG còn hardcode user_id=None.

    Trước fix: _score_and_enrich gọi micro_batch(..., user_id=None) →
    credit_reserve tra User.id=NULL → BLOCKED vĩnh viễn. Sau fix:
    _resolve_workspace_owner_id tra Workspace.user_id và truyền owner vào
    micro_batch; workspace không có owner → raise WorkspaceOwnerNotFound
    TRƯỚC khi gọi LLM (AC-B2-3).
    """
    import inspect

    from app.lead_intelligence.services import lead_gen_orchestrator
    from app.lead_intelligence.services.lead_gen_orchestrator import (
        LeadGenOrchestrator,
        WorkspaceOwnerNotFound,
    )

    src = inspect.getsource(LeadGenOrchestrator._score_and_enrich)
    assert "user_id=None" not in src, (
        "orchestrator still passes user_id=None literal — bug not fixed"
    )
    assert "_resolve_workspace_owner_id" in src

    # Owner resolve trả về user_id của workspace owner (db_workspace.user_id = db_user.id).
    orchestrator = LeadGenOrchestrator()
    resolved = await orchestrator._resolve_workspace_owner_id(
        db_workspace.id, db_session=db_session
    )
    assert resolved == db_user.id

    # Workspace không tồn tại → raise rõ ràng, không degrade im lặng.
    with pytest.raises(WorkspaceOwnerNotFound):
        await orchestrator._resolve_workspace_owner_id(999999)
