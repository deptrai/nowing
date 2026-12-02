# QA REPRO dossier — Bug persist (API success nhưng leads=0) — 2026-12-02

**QA engineer:** NowingQA (BMAD TEA — Master Test Architect)
**Loại:** reproduce độc lập theo QA-gate (không fix code — fix là của NowingDev)
**Đối tượng:** staging epsilon, branch `feature/fix-batch-persist-credit-assignee` @ `531b6df8e` (code giống `daa7b41d2`, chỉ khác commit docs)
**Verdict: REPRODUCED ✅** — API trả success đầy đủ nhưng DB không có row nào được ghi.

---

## 1. Môi trường QA dùng (độc lập)

| Hạng mục | Giá trị |
|---|---|
| API staging | `http://api-staging.nowing.net` qua `--resolve ...:100.81.148.73` (tailnet) |
| SSH | `epsilon@100.81.148.73` |
| Container API | `nowing-stg-api-ohlhpw.1.k7w4n2qt3s4houlfzj1ekwr20` (image created 2026-12-02T11:57:06Z, RestartCount=0) |
| DB | `nowing-infra-mowpqb-db-1` (`psql -U nowing -d nowing`) |
| Auth | cookie login `POST /auth/jwt/login` (form username/password), user `e2e-test@nowing.net`, workspace_id=1 |

## 2. Thao tác reproduce

Một lần `POST /api/v1/workspaces/1/campaigns/execute?persist=true&async=false`, payload = hunt plan HN của AnSang hunter (repo `AnSang/automation/nowing_hunt_cycle.py`, PLANS[0]) với `limit=8`, `adapter_timeout_seconds=55` (xem `evidence-persist-2026-12-02/payload.json`).

- Run start: `2026-12-02T12:14:43Z` — Run end: `2026-12-02T12:15:11Z` (27.9s)

## 3. Evidence — response API (success giả)

HTTP **200 OK**, body (`evidence-persist-2026-12-02/response-summary.json`):

```
status                    = partial
total_discovered          = 51
total_deduplicated        = 47
execution_time_ms         = 27396.46
deduplication_summary     = {raw_count:51, deduplicated_count:47, dnc_suppressed_count:0,
                             failed_count:0, assignment_status:"assigned", assigned_count:42}
degraded_sources          = [enterprise, muaban_bds, muasamcong, social, telegram, websets]
leads (trong response)    = 47 phần tử
```

→ API báo "đã tìm 51, dedupe còn 47, assign 42" — nhìn như persist thành công.

## 4. Evidence — DB count trước/sau (KHÔNG đổi)

Query trực tiếp trên staging DB (`evidence-persist-2026-12-02/db-counts.txt`):

| Bảng | Trước execute | Sau execute (12:15:2xZ) |
|---|---|---|
| `leads` (toàn bộ) | 0 | **0** |
| `leads WHERE workspace_id=1` | 0 | **0** |
| `verified_contacts` | 0 | **0** |
| `lead_assignments` | 0 | **0** |
| `lead_scores` | 0 | **0** |
| `lead_pipeline_stages` | 0 | **0** |

Billing thì CÓ ghi (session riêng commit độc lập):
- `token_usage` +1 row: `hybrid_llm, cost_micros=1241, created_at=2026-12-02 12:15:08Z`
- balance `e2e-test@nowing.net`: 49 998 759 → **49 997 518** (−1241 micros, khớp finalize trong log)

→ Tiền bị trừ, lead thì không tồn tại. Đây là bug nghiêm trọng nhất: user trả credit cho kết quả không lưu được.

## 5. Evidence — container logs quanh thời điểm persist

`docker logs --since 12:14:40Z --until 12:15:30Z nowing-stg-api-ohlhpw.1.k7w4n2qt3s4houlfzj1ekwr20` (excerpt trong `evidence-persist-2026-12-02/log-excerpt.txt`):

```
[billable_call] finalize ... actual=1241 reserved=216000 → balance=49997518
[billable_call] audit commit OK label=premium usage_type=hybrid_llm ...
Micro-extraction chunk failed after 2 retries:            ← bug timeout riêng (đã biết)
Auto-assigned 42 of 47 new leads in workspace 1           ← orchestrator báo thành công
POST /api/v1/workspaces/1/campaigns/execute?persist=true&async=false HTTP/1.1" 200 OK
```

**Không có bất kỳ dòng log nào** về `ingest_batch` / `LeadBatchService` / commit / rollback / savepoint — tức là persist path chạy xong "êm" nhưng không để lại dấu vết durable. Không có exception, không có error — fail im lặng.

## 6. Root cause (đọc code branch, không phải suy đoán)

1. `nowing_backend/app/routes/campaign_routes.py:151-156` — `execute_campaign` gọi `orchestrator.execute_and_persist(session=session, ...)` với session từ `get_async_session`.
2. `nowing_backend/app/db/base.py:198-200` — `get_async_session` chỉ `yield session`, **không commit** khi teardown.
3. `nowing_backend/app/lead_intelligence/services/lead_gen_orchestrator.py:879` (`execute_and_persist`) → `:954` gọi `LeadBatchService.ingest_batch(session, ...)`.
4. `nowing_backend/app/services/lead_batch_service.py` — **0 occurrence của `commit`** trong toàn file (chỉ có `begin_nested` savepoint ở dòng 342, 589 — savepoint không phải commit).
5. Fix đã có trên `main` qua **Epic 44.1 (commit `81607ed32c`)**: thêm `await session.commit()` trong `_finalize` của `_execute_and_persist_impl`. QA verify: `git merge-base --is-ancestor 81607ed32c daa7b41d2` → **NOT ancestor** — branch thiếu fix.

→ Session đóng khi request kết thúc → SQLAlchemy rollback → mọi INSERT (leads, verified_contacts, lead_assignments) mất. Billing đi qua session/billable_calls riêng nên vẫn commit được — giải thích vì sao credit bị trừ mà leads=0.

## 7. Kết luận & đề xuất

- **Bug QA-tracked: PERSIST-FAIL-001** — "campaign execute trả success nhưng không ghi DB". Reproduce 1/1 lần trên staging, deterministic (không phụ thuộc dữ liệu — leads=0 mọi bảng liên quan).
- **Chặn D4 pass criteria** (`new_in_db > 0`). D4 full chỉ chạy sau khi dev merge Epic 44.1 (commit `81607ed32c`) vào branch + QA retest.
- Fix path: merge `main` → `feature/fix-batch-persist-credit-assignee` (dev đang làm — working tree có MERGE_HEAD với conflict ở `lead_gen_orchestrator.py`, `lead_batch_service.py`).
- **Lưu ý phụ:** log cho thấy `Micro-extraction chunk failed after 2 retries` (timeout `_PER_CALL_TIMEOUT`) — bug riêng đã biết, không liên quan persist, nhưng làm response `status=partial`.

## 8. Evidence files

`docs/qa/evidence-persist-2026-12-02/`:
- `payload.json` — request body gửi lên API
- `response-summary.json` — response API (đã trim `leads`/`subtask_plans` chi tiết, giữ mọi field tổng)
- `db-counts.txt` — query DB trước/sau + billing
- `log-excerpt.txt` — dòng log container quanh persist
- `run-start-utc.txt` / `run-end-utc.txt`
