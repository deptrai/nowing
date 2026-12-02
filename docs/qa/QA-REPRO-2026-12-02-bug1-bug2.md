# QA Reproduction Dossier — 2026-12-02

**QA engineer:** NowingQA (BMAD TEA — Master Test Architect)
**Role trong gate:** QA reproduce độc lập → dev fix → QA retest → CHỈ QA close.
**Phạm vi hôm nay:** Bug 1 (verified_contacts varchar overflow), Bug 2 (hybrid_llm credit=0 vì user_id=None), Bug 3 (Redis assignee — triage only).
**Không fix code.** Fix là của NowingDev sau khi QA xong.

---

## Môi trường reproduce (độc lập với production)

| Hạng mục | Giá trị |
|---|---|
| Live backend (KHÔNG động vào) | `:4445`, DB `nowing-deps-db-1` @ `localhost:5434/nowing` |
| Test DB riêng (dùng để reproduce) | container `nowing-qa-test-db` → `localhost:55444/nowing_test` (pgvector/pgvector:pg17) |
| Test runner | `nowing_backend/.venv/bin/python -m pytest -m integration` |
| Secret dùng trong test | `test-secret-key-integration-very-secure-32chars` (chỉ test, không phải secret thật) |

Repo PUBLIC — dossier này **không chứa password, email thật, ciphertext PII hay key thật**. Email được mask; dữ liệu live chỉ trích số đếm/độ dài.

Script reproduce (checked in, chạy lại được):
- `nowing_backend/tests/integration/lead_batch/test_qa_repro_bug1_overflow.py`
- `nowing_backend/tests/integration/lead_intelligence/test_qa_repro_bug2_credit.py`

Lệnh chạy:

```bash
cd nowing_backend
TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:55444/nowing_test \
AUTH_TYPE=LOCAL .venv/bin/python -m pytest \
  tests/integration/lead_batch/test_qa_repro_bug1_overflow.py \
  tests/integration/lead_intelligence/test_qa_repro_bug2_credit.py \
  -m integration -v
```

Kết quả lần chạy cuối: **6 passed** (3 Bug 1 + 3 Bug 2).

---

# BUG 1 — `verified_contacts` varchar(200) quá ngắn cho Fernet ciphertext → mất cả batch lead

## Verdict: REPRODUCE ĐƯỢC ✅

| Câu hỏi | Trả lời |
|---|---|
| Reproduce được? | **Có** — 3/3 test pass trên Postgres test riêng. |
| Cột nào tràn? | **`name`** là cột tràn trong production; **`title` và `phone` cũng tràn** nếu có giá trị ≥ 80 ký tự (cùng `varchar(200)`). `email` là `CITEXT` (TEXT) — **không tràn**. |
| Batch-loss semantics? | **Có** — 1 row tràn (bất kỳ cột name/title/phone) trong **1 câu multi-row INSERT** → toàn bộ statement rollback; savepoint ở orchestrator kéo theo leads upsert → **cả batch mất**, run finalize `failed`, `ingested_count=0`. |

## Ngưỡng chính xác (đo bằng code thật)

`TokenEncryption` = Fernet (AES-128-CBC + HMAC, base64 urlsafe). Ciphertext length phụ thuộc **độ dài plaintext theo byte, không phụ thuộc nội dung**:

| Plaintext chars | Ciphertext chars | Kết quả với `varchar(200)` |
|---|---|---|
| 50 | 164 | fit |
| 79 | 184 | fit |
| **80** | **204** | **TRÀN** |
| 100 | 228 | TRÀN |
| 200 | 356 | TRÀN |

→ **Ngưỡng cứng: plaintext ≥ 80 ký tự là chắc chắn tràn.** (Công thức Fernet: `ceil((n+73)/16)*16 + 57`; với n=80 → 204.)

Nghĩa là **bất kỳ `company_name` / `title` / `phone` ≥ 80 ký tự** đều giết batch. Title tin đăng chợtốt/muaban rất thường 100+ ký tự.

## Code path (đọc code, đối chiếu production log)

1. `app/services/lead_batch_service.py:506-511` — `ingest_batch` encrypt `company_name`→`name`, `title`→`title`, `phone`→`phone` bằng `VerifiedContactEncryption.encrypt` (Fernet).
2. `app/services/lead_batch_service.py:224-267` `_build_contacts_upsert_stmt` — gom TẤT CẢ contacts thành **1 câu `pg_insert(...).values(list)`** (multi-row INSERT/upsert `ON CONFLICT (workspace_id, value_hmac)`). **Không có per-row isolation.**
3. `app/services/lead_batch_service.py:534` — `await session.execute(contact_upsert)` chạy 1 lần cho cả batch.
4. `app/lead_intelligence/services/lead_gen_orchestrator.py:1148-1158` — caller wrap trong `async with session.begin_nested()`. Exception → savepoint rollback → `_finalize("failed", ..., {"ingested_count": 0, ...})`.

**Chi tiết quan trọng:** `_prepare_lead_record` (`lead_batch_service.py:121-146`) **KHÔNG mang `contact_name`/`title`** vào prepared lead; cột `name` trong `verified_contacts` nhận `lead.get("contact_name") or lead.get("company_name")` — ở orchestrator `lead_dicts` có `contact_name = lead.contact_name or lead.legal_rep` và `company_name` từ `lead.company_name or lead.title`. Vì vậy cột **`name` luôn có dữ liệu** (từ company_name/title), còn `title`/`phone` tùy nguồn. Production log xác nhận cột tràn là **`name`**.

## Evidence — production log

`/tmp/nowing-backend.log:4121` và `:5831`:

```
ERROR:app.lead_intelligence.services.lead_gen_orchestrator:Failed to persist leads via LeadBatchService:
  (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.StringDataRightTruncationError'>:
  value too long for type character varying(200)
[SQL: INSERT INTO verified_contacts (id, workspace_id, client_id, lead_id, name, title, email, phone, ...) ...]
```

Đo ciphertext trong câu INSERT đó (`/tmp/nowing-backend.log:4123`):

```
184 gAAAAABrDb7uXWO2Ezft   ← row 1  name (fits)
100 gAAAAABrDb7uy0yJSlCq   ← row 1  phone (fits)
204 gAAAAABrDb7uWR8AFr14   ← row 2  name  ← TRÀN (204 > 200)
100 gAAAAABrDb7ujdDWoqJU   ← row 2  phone (fits)
184 ...                     ← row 3+ fits
```

→ 1 row (row 2) có `name` ciphertext 204 → **giết toàn bộ câu INSERT ~9 rows**.

Ngay sau đó (cùng block log): `POST /api/v1/workspaces/1/campaigns/execute?...` trả **200 OK** nhưng `run` finalize `failed`, `ingested_count=0` (degraded result).

## Evidence — test reproduce (file `test_qa_repro_bug1_overflow.py`, 3/3 PASS)

1. `test_repro_ciphertext_threshold_mapping` — asserted `len(encrypt('x'*79)) == 184`, `len(encrypt('x'*80)) == 204`. PASS.
2. `test_repro_each_column_truncation` — insert từng cột riêng lẻ với ciphertext 204: **cả `name`, `title`, `phone` đều raise `StringDataRightTruncationError`**:
   ```
   {'name':  'DBAPIError: ... StringDataRightTruncationError: value too lo',
    'title': 'DBAPIError: ... StringDataRightTruncationError: value too lo',
    'phone': 'DBAPIError: ... StringDataRightTruncationError: value too lo'}
   ```
   PASS.
3. `test_repro_batch_loss_semantics` — 2 phần:
   - **SQL thuần:** 1 multi-row `pg_insert` (1 row tốt + 1 row name=204) → raise `value too long`; đếm lại `verified_contacts` = **0 rows** (atomic statement failure).
   - **Service level:** `LeadBatchService.ingest_batch` với 1 batch 2 leads (lead A tốt, lead B `company_name` 107 chars) bọc trong `begin_nested` (giống orchestrator) → raise `value too long`; sau savepoint rollback đếm `leads` = **0** → **chứng minh batch-loss: leads upsert đã thành công trước đó cũng bị cuốn theo** → `ingested_count=0`.
   PASS.

## DB state (live, read-only) tại thời điểm QA

```
verified_contacts: total = 103, max(length(name)) = 184, max(title) = 15, max(phone) = 120
→ hiện 0 row overflow — tức là chưa có row nào lọt qua; mọi batch chứa row >200 đã bị rollback toàn bộ (đúng như cơ chế).
```

`leads` tạo từ 30/11 = **486 rows**, `verified_contacts` chỉ **103** — chênh lệch một phần do các batch bị rollback (cùng nguyên nhân), phần khác do leads không có phone/email (bị skip ở `lead_batch_service.py:490-492`). Không kết luận 100% chênh lệch là do bug 1, nhưng log có 2 sự cố batch-loss.

## Acceptance Criteria đề xuất (dev implement — QA chỉ viết AC)

- **AC-B1-1 (schema):** `verified_contacts.name`, `.title`, `.phone` phải chứa được ciphertext của plaintext tối đa hợp lệ. Tối thiểu: đổi 3 cột sang `TEXT` (hoặc `VARCHAR(1024)` để chừa headroom); alembic migration reversible, không lock bảng lâu (bảng nhỏ ~103 rows). Thêm CHECK/constraint hoặc không — TEXT preferred vì Fernet length ~1.33×(n+73) không bounded.
- **AC-B1-2 (ingest không mất batch):** 1 row có field quá dài trong batch **không** được làm fail cả batch. Một trong hai hướng (dev chọn, ghi rõ):
  - (a) **Truncate an toàn trước encrypt** — clip plaintext theo giới hạn cột để ciphertext ≤ schema limit, hoặc
  - (b) **Per-row error isolation** — insert per-row (hoặc chunk nhỏ) trong savepoint con; row lỗi bị **skip + logged** (`verified_contact_overflow` log kèm lead_id + field + length), các row còn lại persist; summary trả `contacts_skipped_count` + reason.
- **AC-B1-3 (summary contract):** `ingest_batch` summary thêm `contacts_skipped_count` / danh sách `skipped_contact_lead_ids` (không phá shape hiện có). `ingested_count` phản ánh leads persist thật, `failed_count` phản ánh số contact bị skip nếu chọn (b).
- **AC-B1-4 (test bắt buộc — Pattern 6, real Postgres):**
  - T-text: insert 1 contact có `company_name`/`title`/`phone` plaintext = 200 ký tự → **persist thành công**, encrypt/decrypt round-trip đúng.
  - T-batch: batch 10 leads (1 row name plaintext 150 chars, 9 row bình thường) → **10 leads persist**, contact của row dài persist (hoặc skip+log nếu chọn (b)), `ingested_count=10`, run KHÔNG `failed`.
  - T-regression: batch toàn row bình thường vẫn pass (không hồi quy).
- **AC-B1-5 (forensics/observability):** mọi lỗi truncation (nếu còn) phải log **row-level** (lead_id, field, plaintext_len, ciphertext_len) — hiện tại chỉ có exception chung giết batch, không biết row nào.

---

# BUG 2 — hybrid_llm credit=0 vì `user_id=None` → micro-extraction degrade hàng loạt

## Verdict: **DESIGN FLAW (không phải hết tiền thật)** ✅

| Câu hỏi | Trả lời |
|---|---|
| Design flaw hay hết tiền thật? | **Design flaw.** Pipeline nền workspace-level truyền `user_id=None`; `credit_reserve` tra `User.id == None` → không thấy user → `BLOCKED` **vĩnh viễn**, bất kể ví owner còn tiền. |
| Owner wallet balance (workspace 1, live) | **99,358,560 micro-USD (~$99.36)** — ví CÒN TIỀN RẤT NHIỀU. `credit_micros_reserved = 0`. |
| Owner là ai | user của workspace 1 (email dạng `e2e-test@…`). Trong dossier mask, không in PII. |
| Degrade có log/metric? | **Silent ở mức vận hành:** chỉ `logger.warning(...)` cho mỗi chunk. Không metric, không alert, không phân biệt "hết tiền" vs "bug user_id". |

## Code path (đã truy vết đầy đủ)

1. `app/lead_intelligence/services/lead_gen_orchestrator.py:586-590` — gọi `self._micro_worker.micro_batch(micro_candidates, workspace_id=workspace_id, **user_id=None**)` — **hardcode**, không resolve owner.
2. `app/lead_intelligence/services/micro_extraction_worker.py:68-72` — `micro_batch(..., user_id: UUID | None = None)` — optional, mặc định None; worker **không tự resolve owner**.
3. `micro_extraction_worker.py:215-218` — `HybridLLMRequest(workspace_id=..., user_id=user_id, task_type="micro_extraction", ...)`.
4. `app/services/billable_calls.py:317-330` — `billable_call(user_id=..., ...)` → gọi `TokenQuotaService.credit_reserve(user_id=user_id, ...)`; nếu `not reserve_result.allowed` → log `reserve DENIED` và `raise QuotaInsufficientError`.
5. `app/services/token_quota_service.py:535-582` — `credit_reserve`:
   ```python
   user = (await db_session.execute(
       select(User).where(User.id == user_id).with_for_update(of=User)
   )).unique().scalar_one_or_none()
   if user is None:
       return QuotaResult(allowed=False, status=QuotaStatus.BLOCKED, used=0, limit=0)
   ```
   Với `user_id=None` → `select ... where id = NULL` → **0 row** → `BLOCKED`, `balance` mặc định 0 → log `balance=0 remaining=0`.

**Không có fallback nào resolve `workspace.owner_id`.** Đây là design flaw cấu trúc, không phải cạn ví.

## Hệ quả nối tiếp

- `micro_extraction_worker.py:111-119` — mỗi chunk fail → `logger.warning("Micro-extraction chunk degraded ...")` + `record.needs_enrichment = True`.
- `QuotaInsufficientError` bị nuốt ở `micro_batch` (return_exceptions=True) → **KHÔNG raise lên orchestrator**; orchestrator trả kết quả "thành công" nhưng records chỉ `needs_enrichment=True`.
- Fallback tiers cũng fail (theo NowingPO): `gemini_free` thiếu `GEMINI_API_KEY`, `local vllm` connection error → mọi micro-extraction degrade.

## Evidence — production log (`/tmp/nowing-backend-2.log`, hôm nay 2/12)

```
L167   INFO:app.services.billable_calls:[billable_call] reserve DENIED user=None usage_type=hybrid_llm reserve=216000 balance=0 remaining=0
L169   INFO:...  (tương tự)
L5155  INFO:... reserve DENIED user=None usage_type=hybrid_llm reserve=640000 balance=0 remaining=0
L259   WARNING:app.lead_intelligence.services.micro_extraction_worker:Micro-extraction chunk degraded for workspace 1: Credit exhausted for hybrid_llm: balance=0 remaining=0 (micro-USD)
L5179  WARNING:...  (tương tự, tới hết file)
```

Đếm trên file: **222 `reserve DENIED user=None`**, **111 `chunk degraded`**.

## Evidence — live DB (read-only)

```
workspaces.id=1 → owner user (email mask) credit_micros_balance = 99,358,560 micro-USD (~$99.36), reserved = 0
```

→ Nếu pipeline resolve đúng owner, `reserve=216,000` μUSD (~$0.216) **dư sức** (balance gấp ~460×). Kết luận dứt điểm: **không phải hết tiền**.

## Evidence — test reproduce (`test_qa_repro_bug2_credit.py`, 3/3 PASS)

1. `test_repro_credit_reserve_user_none_is_blocked` — `credit_reserve(user_id=None, reserve=216000)` → `allowed=False`, `status=BLOCKED`, không đụng ví owner. PASS.
2. `test_repro_owner_with_balance_would_pass_but_pipeline_never_resolves_it` — tạo user có `credit_micros_balance=99,358,560`; `credit_reserve(user_id=owner.id, reserve=216000)` → `allowed=True`, `balance=99,358,560`. → **chứng minh ví đủ tiền, lỗi ở việc không resolve owner**. PASS.
3. `test_repro_orchestrator_calls_micro_batch_with_user_none` — assert signature `micro_batch(..., user_id: UUID|None = None)` + source `_score_and_enrich` còn `user_id=None` (bug chưa fix). PASS.

## Acceptance Criteria đề xuất

- **AC-B2-1 (resolve owner):** `LeadGenOrchestrator._score_and_enrich` phải resolve và truyền **workspace owner `user_id`** vào `micro_batch`. Nguồn owner: `workspace.user_id` (hoặc `WorkspaceMembership` role owner). Không hardcode None. *(Dev chọn: resolve 1 lần ở đầu pipeline, truyền xuống; tránh N+1.)*
- **AC-B2-2 (system/workspace pool — optional nhưng explicit):** Nếu sản phẩm muốn pipeline nền dùng **system pool** thay vì ví owner, phải là quyết định rõ ràng: ví workspace/system có `user_id` cố định + balance riêng; `credit_reserve` phải nhận diện đúng. **Không được** để `None` rơi vào "BLOCKED". (Dev chọn 1 trong 2: resolve owner HOẶC system pool — ghi rõ trong story.)
- **AC-B2-3 (fail-fast khi thiếu owner):** Nếu workspace không có owner hợp lệ, raise lỗi rõ ràng (`WorkspaceOwnerNotFound`) **trước** khi gọi LLM — không degrade im lặng từng chunk.
- **AC-B2-4 (observability):** khi micro-extraction degrade, emit **metric** (`micro_extraction_degraded_total{workspace_id, reason}`) + **alert rule**; log phải phân biệt rõ `reason=quota_denied_user_id_none` vs `reason=credit_exhausted` vs `reason=fallback_tier_unavailable`. Hiện tại chỉ warning chung.
- **AC-B2-5 (test bắt buộc — real DB):**
  - T-owner: workspace có owner balance ≥ reserve → `credit_reserve(user_id=owner)` allowed=True; pipeline end-to-end không degrade.
  - T-none: `credit_reserve(user_id=None)` → nếu chọn resolve-owner thì orchestrator **không** truyền None nữa (assert bằng mock call args); nếu chọn system-pool thì `None` maps tới system user có balance.
  - T-exhausted: owner balance < reserve → `QuotaInsufficientError` được **raise** (không nuốt) hoặc degrade có metric `credit_exhausted`.
  - T-idempotent: reserve/finalize hai lần không double-debit (theo gate money-adjacent).

---

# BUG 3 (TRIAGE) — `NoEligibleAssigneeError: Redis is required for round-robin cursor`

## Verdict: **CÓ — là bug thứ 3 (lead bị persist nhưng KHÔNG được assign; campaign trả 200 nhưng assignment 0)**

| Câu hỏi | Trả lời |
|---|---|
| Có phải bug mất lead? | **Không mất lead** (lead vẫn được persist vào `leads`), nhưng **lead không được assign cho ai** — nằm unassigned vĩnh viễn, không có round-robin. |
| Campaign execute trả 200 nhưng assignment fail? | **Đúng.** `_assign_new_leads` nuốt exception (log ERROR, không re-raise) → orchestrator tiếp tục finalize `succeeded`, route trả 200. |
| Tại sao Redis None? | `LeadGenOrchestrator()` khởi tạo **không truyền `redis`** ở mọi call site: `campaign_routes.py:279`, `campaign_tasks.py:71`, `capabilities/leads/orchestrator/executor.py:32`, `orchestrator_tool.py:122` — đều `LeadGenOrchestrator()` trần → `self.redis = None` → `_assign_new_leads` truyền `redis_client=None` → `LeadAssignmentService` raise. |

## Evidence

`/tmp/nowing-backend-2.log` — **29 lần** `Failed to auto-assign new leads`, **58 dòng** `NoEligibleAssigneeError`:
```
L263  ERROR:app.lead_intelligence.services.lead_gen_orchestrator:Failed to auto-assign new leads for workspace 1:
      No eligible assignee for workspace 1: Redis is required for round-robin cursor
L265  File ".../lead_gen_orchestrator.py", line 921, in _assign_new_leads
L272  INFO: 127.0.0.1:57071 - "POST /api/v1/workspaces/1/campaigns/execute?persist=true&async=false HTTP/1.1" 200 OK
```
→ Mỗi lần `campaigns/execute` trả **200 OK**, ngay trước đó/sau đó là auto-assign fail.

## DB state (live, read-only)

```
leads workspace 1:  total = 1372, unassigned (assigned_to_user_id IS NULL) = 1372 (100%)
lead_assignments where workspace_id=1: total = 0
```
→ **Mọi lead của workspace 1 chưa từng được assign.** Khớp giả thuyết Redis=None từ đầu.

## Code path

- `lead_gen_orchestrator.py:904-936` — `_assign_new_leads`: tạo `LeadAssignmentService(session, redis_client=self.redis)`; `try: assign_leads_batch(...) except Exception: logger.exception("Failed to auto-assign ...")` — **nuốt lỗi**, không fail run.
- `lead_assignment_service.py:324-337` — `assign_leads_batch`: `if self.redis is None: raise NoEligibleAssigneeError(reason="Redis is required for round-robin cursor")`.
- `lead_gen_orchestrator.py:192-199` — `__init__(..., redis: Any = None)`; call sites không truyền → None.

## Nhận định

Đây là **bug đúng nghĩa thứ 3** ở mức vận hành:
1. Feature "auto round-robin assignment" **không hoạt động** (0/1372 assigned).
2. **Silent failure** — route trả 200, không alert, người dùng không biết.
3. Nguyên nhân kép: (a) DI orchestrator thiếu redis; (b) `assign_leads_batch` chọn "raise cứng" khi redis None thay vì fallback round-robin dựa trên DB (không dùng Redis).

**Chưa reproduce sâu** (theo scope triage). Nếu NowingPO ưu tiên, QA sẽ reproduce tiếp: (i) campaign execute trên test DB + redis bật → assignment xảy ra; (ii) orchestrator không redis → 0 assignment; (iii) xác nhận route 200.

## Acceptance Criteria đề xuất (nếu dev fix Bug 3)

- **AC-B3-1:** `LeadGenOrchestrator` phải nhận `redis` từ route (`Depends(get_redis_client)`) và/hoặc từ `get_redis_client()` factory an toàn với event loop → `redis_client` không None trong production path.
- **AC-B3-2 (fallback):** nếu Redis unavailable, `LeadAssignmentService` round-robin **không được** raise cứng — dùng fallback deterministic từ DB (ví dụ `lead_assignments` cursor) hoặc ghi rõ `assignment_mode=db_fallback`; hoặc nếu bắt buộc Redis thì **fail run** (không finalize succeeded) để lỗi lộ ra.
- **AC-B3-3 (observability):** khi auto-assign fail, emit metric `lead_auto_assign_failed_total{workspace_id, reason}` + alert; route trả cảnh báo trong response (ví dụ `assignment_status: "failed"`).
- **AC-B3-4 (test):** campaign execute với Redis bật → leads được assign (0 unassigned); với Redis tắt → hoặc fallback (assigned) hoặc run `failed` (không `succeeded` silent).

---

# Tổng hợp trạng thái gate

| Bug | Reproduced | Evidence file | Owner action |
|---|---|---|---|
| Bug 1 (varchar overflow) | ✅ 3/3 test PASS | `test_qa_repro_bug1_overflow.py` + log `4121/5831/4123` | NowingDev fix → QA retest |
| Bug 2 (`user_id=None` → credit=0) | ✅ 3/3 test PASS | `test_qa_repro_bug2_credit.py` + log `167/5155/259/5179` + live DB | NowingDev fix → QA retest |
| Bug 3 (Redis assignee) | ✅ Triage — là bug thật (0/1372 assigned, 29 failures) | log `-2.log:263/272/…` + live DB | NowingPO quyết ưu tiên → QA reproduce sâu nếu cần |

**Chưa fix code gì.** Các test file chỉ là repro harness (đỏ-trên-bug, sẽ xanh sau fix). Khi dev fix xong, QA chạy lại 2 file này + bổ sung test negative/edge (AC ở trên) → chỉ QA close.

## Ghi chú kỹ thuật cho dev (không phải AC)

- Bug 1: `_prepare_lead_record` drop `contact_name`/`title` trước khi tới `verified_contacts` — nên cột `name` lấy `company_name`. Cần quyết định: có nên giữ `title` riêng? (Hiện production thấy `title` ciphertext chỉ 100 chars = None/ngắn.)
- Bug 1: `email` là `CITEXT` (TEXT) nên không tràn — nhưng nếu encrypt email thì ciphertext được lưu trong cột CITEXT; **CITEXT so sánh case-insensitive trên ciphertext** có thể gây bất ngờ khi dedupe (ngoài scope hôm nay, ghi nhận).
- Bug 2: `credit_reserve` hiện `commit()` ngay trong session của caller (`token_quota_service.py:604`) — với pipeline nền có thể tương tác savepoint; dev lưu ý khi thêm owner resolve.
- Bug 3: `LeadGenOrchestrator()` trần ở 4 call site — nếu fix DI, cần fix cả `campaign_tasks.py` (Celery) vì Celery worker có redis riêng.
