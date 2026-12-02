# RUNBOOK — Fix batch persist / credit / assignee (2026-12-02)

Phạm vi: 3 bug do NowingQA reproduce (dossier `docs/qa/QA-REPRO-2026-12-02-bug1-bug2.md`).
Branch: `feature/fix-batch-persist-credit-assignee` (chưa merge vào `develop`).

> **Không tự thực hiện trên live DB.** Bước 2–3 do PO/Luis thực hiện, có backup + forensics trước khi chạy.

---

## 1. Bug 1 — `verified_contacts` VARCHAR(200) overflow giết cả batch

**Nguyên nhân:** `_prepare_lead_record` gán `contact_name`/`title` bị drop → `name` nhận `company_name` (tên tin rao dài). Fernet ciphertext ~1.33× plaintext → plaintext ≥80 ký tự cho ciphertext ≥204 > VARCHAR(200) → INSERT batch lỗi, cả batch mất.

**Fix trong branch:**
- `app/models/leads/enrichment.py`: `name`, `title`, `phone` đổi `String(200)` → `Text`.
- `alembic/versions/250_verified_contacts_pii_text.py`: ALTER 3 cột sang TEXT (PG: metadata-only, không rewrite/lock).
- `app/services/lead_batch_service.py`: restore pass-through `contact_name`/`title`; thêm `_upsert_contacts_isolated` — nếu bulk upsert contacts lỗi thì retry từng dòng trong savepoint riêng, dòng xấu bị skip + log (không PII), batch vẫn giữ.

### Apply migration trên live DB (PO thực hiện)

```bash
# 1. Backup trước (bắt buộc)
pg_dump -h <host> -U <user> -Fc -f /backups/pre-250-$(date +%Y%m%d-%H%M).dump <db>

# 2. Ghi forensics trước khi migrate (read-only)
psql -c "SELECT column_name, data_type, character_maximum_length
          FROM information_schema.columns
          WHERE table_name='verified_contacts'
            AND column_name IN ('name','title','phone');" \
     > /tmp/forensics-verified-contacts-pre-250.txt

# 3. Chạy migration
cd nowing_backend
alembic upgrade head   # revision 249 -> 250

# 4. Xác nhận
psql -c "SELECT column_name, data_type
          FROM information_schema.columns
          WHERE table_name='verified_contacts'
            AND column_name IN ('name','title','phone');" \
     # kỳ vọng: cả 3 là 'text'
```

Downgrade (`alembic downgrade -1`) sẽ **fail** nếu đã có ciphertext dài >200 — đúng ý đồ, không nên downgrade khi đã có dữ liệu mới.

### Restart backend

Sau khi PO merge branch vào `develop` và deploy xong, restart backend theo quy trình deploy hiện có (log `/tmp/nowing-backend.log`). **Không** kill/restart bừa trong lúc dev đang test.

---

## 2. Bug 2 — micro-extraction BLOCKED vì `user_id=None`

**Nguyên nhân:** `lead_gen_orchestrator.py` hardcode `user_id=None` khi gọi `micro_batch` → `credit_reserve` query `User.id == NULL` → luôn BLOCKED (dù ví owner còn ~$99.36).

**Fix trong branch:**
- `_resolve_workspace_owner_id(workspace_id, db_session)` — resolve `Workspace.user_id`, raise `WorkspaceOwnerNotFound` nếu không có (AC-B2-3, trước khi gọi LLM).
- `_score_and_enrich` truyền owner id vào `micro_batch` (AC-B2-1).
- Thread `db_session` từ route/tool xuống để dùng đúng session caller (tránh session riêng không thấy dữ liệu uncommitted).
- `micro_extraction_worker._classify_degrade_reason`: log degrade với `reason=quota_denied|credit_exhausted|timeout|fallback_tier_unavailable` (AC-B2-4; chưa có metric infra — đã ghi nhận là debt).

**Không cần migration.**

---

## 3. Bug 3 — campaign 200 nhưng 0 lead được assign (Redis=None)

**Nguyên nhân:** 4 call site khởi tạo `LeadGenOrchestrator()` không truyền `redis` → `_assign_new_leads` nuốt `NoEligibleAssigneeError` → campaign trả 200, 1372/1372 lead workspace 1 unassigned.

**Fix trong branch (fail-visible, không DB fallback):**
- Truyền `redis` DI tại `campaign_routes.py`, `capabilities/leads/orchestrator/executor.py`, `orchestrator_tool.py`, `agents/chat/.../lead_generation.py`.
- `_assign_new_leads` trả về dict `assignment_status` (`assigned|skipped|failed`); khi fail → `execute_and_persist` đánh `assignment_failed` vào `degraded_sources`, **không** finalize `succeeded`.

**Không cần migration.** Yêu cầu Redis đang chạy (đã có trong infra production).

---

## 4. Test đã chạy (test DB riêng, KHÔNG phải live DB)

DB test: container tạm `nowing-dev-test-db` → `localhost:55444/nowing_test`.

```bash
cd nowing_backend
TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:55444/nowing_test \
AUTH_TYPE=LOCAL .venv/bin/python -m pytest -m integration -q
```

Kết quả (sau 2 commit `fe6bde7fe` + `790deb75f`):
- `tests/integration/lead_intelligence` + `tests/integration/lead_batch`: **73 passed, 1 failed**
  - `test_lead_scoring.py::test_lead_score_trend_compared_to_previous_score` — **fail có sẵn trên develop** (đã verify bằng stash, không liên quan fix này). QA xác nhận lại nếu cần.
- Repro harness QA: `test_qa_repro_bug1_overflow.py`, `test_qa_repro_bug2_credit.py` — pass.
- Test fix: `test_bug1_contact_overflow_fix.py`, `test_bug2_owner_credit_fix.py`, `test_bug3_assignment_fail_visible.py` — pass.
- Unit: `tests/unit/lead_intelligence` + `tests/unit/services/test_lead_batch_service.py` + `tests/unit/routes/test_lead_batch_ingest.py` + test gap mới — **330 passed**.
- Test gap mới: `tests/unit/test_health_redis_visibility.py`, `tests/unit/services/test_lead_batch_pii_cap.py` — **10 passed**.

### Review gap 2026-12-02 (commit `790deb75f`)

3 hạng mục bổ sung sau khi PO review diff `fe6bde7fe`:
- **Bug 1(b)**: cap plaintext PII (`name`/`title`) 120 ký tự trước khi encrypt — defense in depth cùng migration 250.
- **Bug 3(b)**: `/health` trả `redis=connected|missing` (ping timeout 2s, không bao giờ raise); orchestrator log `redis=connected|MISSING` lúc init.
- **Backfill**: `nowing_backend/scripts/backfill_lead_assignments.py` — idempotent, `--dry-run`, `--workspace-id`, `--batch-size`. Chạy tay một lần trong Phase 0.5 để gán 1372 lead tồn đọng của workspace 1.

## 5. Việc còn lại cho PO/Luis

1. Review + merge `feature/fix-batch-persist-credit-assignee` vào `develop` (staging/main cần Luis duyệt riêng).
2. Backup DB live + chạy migration 250 theo mục 1 (có backup + forensics trước).
3. Restart backend theo quy trình deploy.
4. Bàn giao NowingQA retest: repro harness + 3 file test mới; QA là người close bug, không tự close.
5. (Debt, không block) AC-B2-4 metric `micro_extraction_degraded_total` + alert rule chưa implement — hiện chỉ log structured; PO quyết định ưu tiên.
6. `test_lead_score_trend_compared_to_previous_score` fail pre-existing trên develop — cần QA/dev riêng xử lý.
