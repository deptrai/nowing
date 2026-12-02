"""QA RETEST (independent) — Bug 1 regression on branch feature/fix-batch-persist-credit-assignee.

Branch under test: fe6bde7fe + 790deb75f.
Dossier: docs/qa/QA-REPRO-2026-12-02-bug1-bug2.md (reproduce dossier).
Retest dossier: docs/qa/QA-RETEST-2026-12-02.md.

Written by QA from the acceptance criteria, NOT from the developer's tests.
Every assertion here stands on its own evidence (DB state before/after).

Scope item 1 — Bug 1 regression:
  1a. A long plaintext (>=80 chars, and the 500-char extreme) must not
      roll back the batch; sibling rows persist; the run does not go empty.
  1b. verified_contacts.name/title/phone hold the ciphertext (no truncation
      against the live column type).
  1c. Round-trip decrypt returns the *capped* plaintext (<=120 chars).

Scope item 2 — Bug 1(c) isolation:
  A single failing row (any DB-level error, e.g. FK violation) must not stop
  other rows in the same batch from committing.
"""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import func, select

from app.db import Lead, VerifiedContact
from app.services.lead_batch_service import LeadBatchService
from app.services.pii.verified_contact_encryption import VerifiedContactEncryption

pytestmark = [pytest.mark.integration]

_TEST_KEY = "test-secret-key-integration-very-secure-32chars"


def _lead(*, idx: int, **overrides) -> dict:
    base = {
        "source_url": f"https://qa-retest.local/b1/{idx}-{uuid.uuid4().hex[:8]}",
        "company_name": f"QA Retest Co {idx}",
        "domain": f"qa-retest-{idx}.example",
        "contact_name": f"QA Person {idx}",
        "title": f"Manager {idx}",
        "phone": f"+84908{idx:06d}"[:12],
        "email": f"qa-retest-{idx}-{uuid.uuid4().hex[:6]}@example.com",
        "fit_score": 0.9,
    }
    base.update(overrides)
    return base


async def _lead_count(session, workspace_id: int) -> int:
    return (
        await session.execute(
            select(func.count(Lead.id)).where(Lead.workspace_id == workspace_id)
        )
    ).scalar_one()


# ---------------------------------------------------------------------------
# Item 1a — long plaintext (80 chars, and the 500-char extreme) does not roll
# the batch back; sibling rows in the same batch still persist.
# ---------------------------------------------------------------------------


param_long = [
    pytest.param(80, id="80chars"),  # exactly the client's stated threshold
    pytest.param(500, id="500chars"),  # the brief's extreme case
]


@pytest.mark.parametrize("plaintext_len", param_long)
@pytest.mark.asyncio
async def test_long_title_and_name_do_not_kill_siblings(
    db_session, db_workspace, plaintext_len: int
):
    """Batch = 1 good row + 1 row with an ad-title/name of `plaintext_len` chars.

    Expects: both leads persist, both contacts persist, ciphertext fits the
    column without a raw DB truncation error. Latches the historical failure
    mode: a plaintext of 80+ chars used to produce 204+ char ciphertext, which
    overflowed the old VARCHAR(200) and rolled back the whole batch.
    """
    good = _lead(idx=1000)
    long_title = "Chính chủ bán gấp, sổ hồng riêng, " + ("A" * plaintext_len)
    long_name = "Nguyễn " + ("B" * plaintext_len)
    bad = _lead(
        idx=1001,
        contact_name=long_name,
        title=long_title,
        company_name="QA Long Title Co",
        # deliberately also push the phone past 80 chars
        phone="+84" + ("9" * plaintext_len),
    )

    before = await _lead_count(db_session, db_workspace.id)
    assert before == 0, "fixture expected empty leads table for this workspace"

    service = LeadBatchService()
    # Mirror the orchestrator: batch runs inside a savepoint.
    async with db_session.begin_nested():
        summary = await service.ingest_batch(db_session, db_workspace.id, [good, bad])

    # Core regression: the batch did NOT roll back.
    after = await _lead_count(db_session, db_workspace.id)
    assert after == 2, f"expected 2 leads persisted, got {after} (batch-loss regression)"
    assert summary["ingested_count"] == 2
    assert summary["contacts_skipped_count"] == 0

    # Both contacts present.
    contacts = (
        await db_session.execute(
            select(VerifiedContact).where(VerifiedContact.workspace_id == db_workspace.id)
        )
    ).scalars().all()
    assert len(contacts) == 2


# ---------------------------------------------------------------------------
# Item 1b / 1c — ciphertext fits, no truncation; round-trip decrypt returns the
# plaintext capped at <= 120 chars, and the cap is applied at the boundary value.
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_ciphertext_fits_and_roundtrip_is_capped(db_session, db_workspace):
    service = LeadBatchService()
    # Decrypt with the service's own cipher so the test does not depend on the
    # ambient SECRET_KEY (the conftest default is the same string, but an
    # operator .env may override it — the round-trip must hold either way).
    enc = service._cipher

    # Exact original values, to compare against the capped round-trip.
    name_orig = "Nguyễn Văn " + ("A" * 200)  # 211 chars
    title_orig = "Chính chủ bán gấp " + ("T" * 200)
    phone_orig = "+84" + ("9" * 150)

    lead = _lead(
        idx=2000,
        contact_name=name_orig,
        title=title_orig,
        phone=phone_orig,
    )
    await service.ingest_batch(db_session, db_workspace.id, [lead])

    contact = (
        await db_session.execute(
            select(VerifiedContact).where(VerifiedContact.workspace_id == db_workspace.id)
        )
    ).scalar_one()

    # 1b: ciphertext length is materialised in the TEXT column, full length
    # (>= 200 chars for a 120-char plaintext ciphertext; not silently clipped).
    assert contact.name is not None and len(contact.name) > 200
    assert enc.decrypt(contact.name) == name_orig[:120]
    assert enc.decrypt(contact.title) == title_orig[:120]
    # phone is NOT capped by the fix (only name/title) — confirm behaviour.
    assert enc.decrypt(contact.phone) == phone_orig

    # 1c: every round-tripped PII value stays within the stated cap contract.
    assert len(enc.decrypt(contact.name)) <= 120
    assert len(enc.decrypt(contact.title)) <= 120


@pytest.mark.asyncio
async def test_cap_boundary_values():
    """The cap is exactly 120 on `name`/`title`; shorter values pass untouched."""
    cap = LeadBatchService._PII_PLAINTEXT_CAP
    assert cap == 120
    assert LeadBatchService._cap_pii_plaintext("x" * 120) == "x" * 120  # untouched
    assert LeadBatchService._cap_pii_plaintext("x" * 121) == "x" * 120  # truncated
    assert LeadBatchService._cap_pii_plaintext("  padded  ") == "padded"  # trimmed
    assert LeadBatchService._cap_pii_plaintext(None) is None


# ---------------------------------------------------------------------------
# Item 1c (DB contract) — the live column type is TEXT, not VARCHAR(200).
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_verified_contacts_pii_columns_are_text(db_session):
    """Read the *actual* Postgres column type — not the model metadata.

    This catches the failure mode where the model says Text but the migration
    never ran, or vice versa.
    """
    from sqlalchemy import text

    rows = (
        await db_session.execute(
            text(
                """
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name = 'verified_contacts'
                  AND column_name IN ('name', 'title', 'phone')
                """
            )
        )
    ).all()
    dtypes = {name: dtype for name, dtype in rows}
    assert dtypes == {"name": "text", "title": "text", "phone": "text"}, dtypes


# ---------------------------------------------------------------------------
# Item 2 — Bug 1(c) isolation: one bad row does not stop the others.
#
# The historical bug was a single multi-row INSERT: one over-long row aborted
# the whole statement, and the orchestrator savepoint took the leads upsert
# down with it. The fix must guarantee that a row which still fails for *any*
# reason is skipped (and reported) while every other row commits.
#
# We force a genuine per-row DB failure — an FK violation on
# verified_contacts(lead_id, workspace_id) — by injecting one contact whose
# lead_id points at a lead that does not exist. That is a real Postgres error,
# not a mocked exception, so it exercises the actual savepoint path.
# ---------------------------------------------------------------------------


def _contact_dict(workspace_id: int, lead_id, *, name: str, cipher) -> dict:
    """Build a verified_contacts row exactly as ingest_batch would."""
    import uuid as _uuid

    from app.lead_intelligence.dnc.normalizer import (
        compute_email_hmac,
        compute_phone_hmac,
        compute_verified_contact_hmac,
        normalize_email,
        normalize_phone_e164,
    )

    email = f"iso-{_uuid.uuid4().hex[:8]}@example.com"
    phone = "+84908123456"
    return {
        "id": _uuid.uuid4(),
        "workspace_id": workspace_id,
        "client_id": None,
        "lead_id": lead_id,
        "name": cipher.encrypt(name),
        "title": None,
        "email": cipher.encrypt(email),
        "phone": cipher.encrypt(phone),
        "verification_status": "verified",
        "confidence": 0.0,
        "source_provider": "qa_retest",
        "consent": True,
        "consent_status": "legitimate_interest",
        "legal_basis": "legitimate_interest",
        "is_valid": True,
        "is_unlocked": False,
        "pii_access_audit_logs": [],
        "value_hmac": compute_verified_contact_hmac(phone, email, "iso.example"),
        "phone_hmac": compute_phone_hmac(normalize_phone_e164(phone)),
        "email_hmac": compute_email_hmac(normalize_email(email)),
    }


@pytest.mark.asyncio
async def test_single_bad_row_is_skipped_others_commit(db_session, db_workspace):
    """3 contacts: good, BAD (FK violation), good → 2 persist, 1 reported skipped."""
    service = LeadBatchService()

    # Two real leads so their FK is valid.
    good_leads = [_lead(idx=3000), _lead(idx=3001)]
    summary = await service.ingest_batch(db_session, db_workspace.id, good_leads)
    assert summary["ingested_count"] == 2
    lead_ids = [
        row[0]
        for row in (
            await db_session.execute(
                select(Lead.id).where(Lead.workspace_id == db_workspace.id)
            )
        ).all()
    ]
    assert len(lead_ids) == 2

    contacts_before = (
        await db_session.execute(
            select(func.count(VerifiedContact.id)).where(
                VerifiedContact.workspace_id == db_workspace.id
            )
        )
    ).scalar_one()

    # One contact pointing at a lead that does NOT exist → FK violation.
    bad = _contact_dict(db_workspace.id, uuid.uuid4(), name="QA Bad Row", cipher=service._cipher)
    extra_good = _contact_dict(
        db_workspace.id, lead_ids[0], name="QA Extra Good", cipher=service._cipher
    )

    skipped = await service._upsert_contacts_isolated(
        db_session, [bad, extra_good]
    )

    assert len(skipped) == 1, f"expected exactly 1 skipped row, got {len(skipped)}"
    assert skipped[0]["lead_id"] == bad["lead_id"]

    contacts_after = (
        await db_session.execute(
            select(func.count(VerifiedContact.id)).where(
                VerifiedContact.workspace_id == db_workspace.id
            )
        )
    ).scalar_one()
    # The good extra row committed; the bad one did not.
    assert contacts_after == contacts_before + 1


@pytest.mark.asyncio
async def test_ingest_batch_reports_skipped_contacts_in_summary(
    db_session, db_workspace, monkeypatch
):
    """ingest_batch must surface per-row skips in its summary contract."""
    import app.services.lead_batch_service as lbs

    service = LeadBatchService()
    leads = [_lead(idx=3100), _lead(idx=3101), _lead(idx=3102)]

    real_isolated = service._upsert_contacts_isolated

    async def _spy_isolated(session, contacts):
        # Force the bulk upsert to fail so the per-row path runs, then let the
        # real isolation logic decide what commits.
        result = await real_isolated(session, contacts)
        return result

    monkeypatch.setattr(service, "_upsert_contacts_isolated", _spy_isolated)

    # Make the bulk contact upsert raise by monkeypatching the builder to emit
    # a statement that Postgres rejects (unknown column), which is exactly the
    # shape of the historical truncation failure. Per-row calls (len == 1) use
    # the real builder, so good rows still commit.
    real_builder = lbs._build_contacts_upsert_stmt

    def _failing_bulk(contacts):
        if len(contacts) > 1:
            from sqlalchemy import text as _text

            return _text(
                "INSERT INTO verified_contacts (id, workspace_id, lead_id, "
                "no_such_column) VALUES (gen_random_uuid(), 0, gen_random_uuid(), 1)"
            )
        return real_builder(contacts)

    monkeypatch.setattr(lbs, "_build_contacts_upsert_stmt", _failing_bulk)

    summary = await service.ingest_batch(db_session, db_workspace.id, leads)

    # All 3 leads must persist — the batch is not lost.
    assert summary["ingested_count"] == 3
    assert await _lead_count(db_session, db_workspace.id) == 3
    # Summary contract carries the skip fields (AC-B1-3).
    assert "contacts_skipped_count" in summary
    assert "skipped_contact_lead_ids" in summary
    assert summary["contacts_skipped_count"] == len(
        summary["skipped_contact_lead_ids"]
    )
