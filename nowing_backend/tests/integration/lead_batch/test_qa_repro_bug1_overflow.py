"""QA Repro 2026-12-02 — Bug 1: verified_contacts varchar(200) overflow.

INDEPENDENT REPRODUCTION (QA-gate, KHÔNG fix code). Chạy trên test Postgres
riêng (TEST_DATABASE_URL override), không đụng DB live :5434/nowing.

Mục tiêu:
1. Confirm StringDataRightTruncationError khi ciphertext Fernet > 200 ký tự.
2. Xác định CHÍNH XÁC cột nào tràn (name/title/phone).
3. Chứng minh batch-loss semantics: 1 row tràn trong bulk upsert đơn
   (_build_contacts_upsert_stmt → 1 câu INSERT multi-row) giết TOÀN BỘ batch —
   leads đã upsert thành công cũng bị rollback (savepoint ở caller
   lead_gen_orchestrator.py:1148 begin_nested).

Chạy:
  cd nowing_backend && TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:55444/nowing_test \
    AUTH_TYPE=LOCAL uv run pytest tests/integration/lead_batch/test_qa_repro_bug1_overflow.py -m integration -v
"""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import func, select

from app.db import Lead, VerifiedContact
from app.lead_intelligence.dnc.normalizer import compute_verified_contact_hmac
from app.services.lead_batch_service import LeadBatchService
from app.services.pii.verified_contact_encryption import (
    VerifiedContactEncryption,
)

pytestmark = [pytest.mark.integration]

_TEST_KEY = "test-secret-key-integration-very-secure-32chars"


def _ciphertext_len(plaintext_len: int) -> int:
    enc = VerifiedContactEncryption(secret_key=_TEST_KEY)
    return len(enc.encrypt("x" * plaintext_len))


@pytest.mark.asyncio
async def test_repro_ciphertext_threshold_mapping():
    """B1-AC1: plaintext >= 80 chars -> Fernet ciphertext > 200 (varchar tràn).

    Đây là mốc KHÔNG phụ thuộc nội dung (Fernet ciphertext length chỉ phụ thuộc
    plaintext byte length): 79 chars -> 184 (fit), 80 chars -> 204 (overflow).
    """
    assert _ciphertext_len(79) == 184  # fit varchar(200)
    assert _ciphertext_len(80) == 204  # OVERFLOW varchar(200)


@pytest.mark.asyncio
async def test_repro_each_column_no_longer_truncates(db_session, db_workspace):
    """B1-AC2 (post-fix): name/title/phone là TEXT — ciphertext dài persist OK.

    Trước fix: cả 3 cột varchar(200) đều raise StringDataRightTruncationError
    với ciphertext 204 ký tự. Sau fix (migration 250 + model Text): cả 3 cột
    nhận được ciphertext dài — regression guard cho schema change.
    """
    enc = VerifiedContactEncryption(secret_key=_TEST_KEY)
    for col in ("name", "title", "phone"):
        # verified_contacts FK is composite (lead_id, workspace_id) → needs a
        # real lead row; the truncation used to fire before the FK check.
        lead_id = uuid.uuid4()
        db_session.add(
            Lead(
                id=lead_id,
                workspace_id=db_workspace.id,
                client_id="default",
                source="qa_repro",
                company_name=f"Lead for {col}",
                value_hmac=f"hmac-{col}-{lead_id}".replace("-", "")[:32],
            )
        )
        await db_session.flush()

        ct = enc.encrypt("y" * 100)  # 204 chars — trước fix tràn varchar(200)
        assert len(ct) > 200
        contact = VerifiedContact(
            id=uuid.uuid4(),
            workspace_id=db_workspace.id,
            lead_id=lead_id,
            value_hmac=compute_verified_contact_hmac(
                None, f"{col}-{uuid.uuid4()}@x.com", None
            ),
            **{col: ct},
        )
        db_session.add(contact)
        await db_session.flush()  # không còn StringDataRightTruncationError
        await db_session.delete(contact)
        await db_session.flush()


@pytest.mark.asyncio
async def test_repro_batch_loss_semantics_fixed(db_session, db_workspace):
    """B1-AC3 (post-fix): 1 row tràn KHÔNG còn giết cả batch.

    Trước fix: 1 câu multi-row INSERT với 1 row name=204 chars raise
    StringDataRightTruncationError → savepoint rollback cuốn cả leads upsert
    → ingested_count=0. Sau fix: cột TEXT + per-row isolation → cả batch
    persist, contact của row dài vẫn round-trip đúng.
    """
    leads = [
        {
            "source_url": "https://example.com/qa-ok",
            "company_name": "Good Co",
            "domain": "goodco.com",
            "contact_name": "Alice Good",
            "phone": "+84908111111",
            "email": "alice@goodco.com",
            "fit_score": 0.9,
        },
        {
            "source_url": "https://example.com/qa-bad",
            # Row này từng giết cả batch: company_name 107 chars → ciphertext
            # name 204 > varchar(200). Giờ TEXT + pass-through contact_name.
            "company_name": "Bad Co " + "B" * 100,
            "domain": "badco.com",
            "contact_name": "Bob Bad",
            "title": "T" * 100,
            "phone": "+84908222222",
            "email": "bob@badco.com",
            "fit_score": 0.9,
        },
    ]
    service = LeadBatchService()
    # Mirror orchestrator: ingest trong begin_nested — không còn raise.
    async with db_session.begin_nested():
        summary = await service.ingest_batch(db_session, db_workspace.id, leads)

    assert summary["ingested_count"] == 2
    assert summary["contacts_skipped_count"] == 0

    lead_count = (
        await db_session.execute(
            select(func.count(Lead.id)).where(Lead.workspace_id == db_workspace.id)
        )
    ).scalar_one()
    assert lead_count == 2, f"expected 2 leads persisted, got {lead_count}"

    contact_count = (
        await db_session.execute(
            select(func.count(VerifiedContact.id)).where(
                VerifiedContact.workspace_id == db_workspace.id
            )
        )
    ).scalar_one()
    assert contact_count == 2, f"expected 2 contacts persisted, got {contact_count}"
