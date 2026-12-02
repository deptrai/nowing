# QA RETEST dossier — bug persist + micro-extraction + D4 full — 2026-12-02

**QA engineer:** NowingQA (BMAD TEA — Master Test Architect)
**Loại:** retest độc lập theo QA-gate — QA tự chạy lại, không dùng evidence của dev/PO.
**Đối tượng:** staging epsilon redeploy từ `feature/fix-batch-persist-credit-assignee` tip **`d9207c790`**
(merge `5f0cceea9` gồm Epic 44.1 `81607ed32c`; fix `468cebd13` timeout 10s + fresh-DB drift).
**Bug gốc:** PERSIST-FAIL-001 — reproduce bởi QA tại `docs/qa/QA-REPRO-PERSIST-2026-12-02.md` (commit `a24fc47c9`).

## KẾT QUẢ TỔNG

| # | Mục | Verdict | Số liệu thật |
|---|---|---|---|
| R1 | Retest bug persist | **PASS** | `assigned=38` → `leads(ws1)` 0 → **38** (delta khớp chính xác) |
| R2 | Retest micro-extraction timeout | **PASS** | **0** "chunk failed after 2 retries" (trước: nhiều); LLM latency 1.68–4.70s < 10s |
| R3 | D4 full hunt cycle | **PASS** | 2 run: R3 dedup-đúng (43/43 trùng, `assign=0`, DB không đổi); R3b plan HCM `assigned=12`, `leads` 38 → **69** (+31) |

**Quyết định: QA CLOSE bug PERSIST-FAIL-001.**

---

## 0. Verify môi trường deploy (trước khi test)

| Hạng mục | Giá trị |
|---|---|
| Container API | `nowing-stg-api-ohlhpw.1.w1gyy8pr94rvhaa5y9soem61i` — Up, healthy (start lúc ~13:03Z) |
| `alembic_version` | **253** (QA tự query) |
| Fix có trong image (QA `grep` trực tiếp trong container) | `lead_gen_orchestrator.py:1135 await session.commit()` ✔ · `micro_extraction_worker.py:43 _PER_CALL_TIMEOUT = 10.0` ✔ |
| DB baseline (QA query trước mọi run) | leads 0 · verified_contacts 0 · lead_assignments 0 · lead_scores 0 · lead_pipeline_stages 0 · lead_campaigns 0 · campaign_runs 0 · campaign_leads 0 |

→ Fix được deploy thật vào container đang chạy, không chỉ nằm trên branch.

## R1 — Retest bug persist: **PASS**

Payload hunt plan HN (`evidence-persist-retest-2026-12-02/payload-r1.json`), limit=8.
Run: `2026-12-02T13:08:32Z → 13:09:01Z` (28.7s), HTTP 200.

| Field | Trước (bug run `a24fc47c9`) | Sau fix (R1) |
|---|---|---|
| `total_discovered` | 51 | 48 |
| `total_deduplicated` | 47 | 44 |
| `assigned_count` | 42 | **38** |
| `assignment_status` | assigned | assigned |
| `leads` trong response | 47 | 44 |

DB sau run (QA tự query `nowing-infra-mowpqb-db-1`):

| Bảng | Trước | Sau |
|---|---|---|
| `leads` (ws1) | 0 | **38** ← khớp `assigned_count=38` |
| `verified_contacts` | 0 | **10** |
| `lead_assignments` | 0 | **38** |
| `lead_scores` | 0 | 0 |
| `lead_pipeline_stages` | 0 | 0 |
| `lead_campaigns` | 0 | **1** |
| `campaign_runs` | 0 | **1** (`succeeded`, ingested_count=44) |
| `campaign_leads` | 0 | **38** |

**Pass criteria `leads` tăng > 0 khớp `assigned`** → đạt (38 = 38).
Bảng mới sau Epic 44.1 (`lead_campaigns` / `campaign_runs` / `campaign_leads`) đều có row từ run này → bookkeeping campaign hoạt động.

## R2 — Retest micro-extraction timeout: **PASS**

Cùng run R1 (+ R3/R3b). Log window `13:08:30Z–13:09:30Z` (`r1-logs-full.txt`):

| Metric | Trước fix (bug run) | Sau fix (R1) |
|---|---|---|
| `Micro-extraction chunk failed after 2 retries` | 2+ dòng (mỗi chunk multi-tier) | **0 dòng** |
| LLM call latency (`[TokenTracking] Captured`) | timeout (chunk bị `CancelledError` → `TimeoutError`) | 1.680s / 2.714s / 4.696s — đều < 10s |
| `needs_enrichment=true` trong leads response | (không đo được vì persist fail) | **0 / 44** |
| `LiteLLM Router:ERROR lowest_tpm_rpm` | có (11:29:03Z) | **không xuất hiện** trong cửa sổ test |

**Lưu ý về `status=partial` (không phải R2 fail):** response vẫn `status=partial` nhưng nguyên nhân là **6 scraper degraded** — `enterprise` (empty), `muaban_bds` (Chrome binary thiếu trong image), `muasamcong` (404), `social`, `telegram` (no live results), `websets` (ChainLens unreachable). Đây là hạ tầng adapter có sẵn từ trước, **không liên quan micro-extraction**. Micro-extraction chunk chạy đúng: 3 LLM call, không retry exhaustion, lead vẫn persist đủ.

## R3 — D4 full hunt cycle: **PASS**

D4 pass criteria: `new_in_db > 0` trong response VÀ DB. QA chạy 2 run:

### R3 (plan HN lặp lại, limit=30) — kiểm tra dedup
`13:10:56Z → 13:11:26Z` (29.5s), HTTP 200: `discovered=47, dedup=43, assigned=0`.
- Overlap với R1: **43/43 lead trùng 100%** (so khớp `(source, source_id)`).
- DB `leads(ws1)`: 38 → **38** (không đổi) — **đúng kỳ vọng**: toàn bộ lead là upsert trùng, round-robin skip lead đã assigned (`lead_assignment_service.py:349`), cộng capacity 50/member chưa tràn.
- `campaign_runs` thêm 1 row `succeeded` (43 accepted) → bookkeeping đúng cho cả run không có lead mới.

### R3b (plan HCM "spa & quán trà", limit=30) — lead hoàn toàn mới
`13:15:41Z → 13:16:05Z` (16.8s), HTTP 200: `discovered=45, dedup=37, assigned=12`.

| Bảng | Trước R3b | Sau R3b |
|---|---|---|
| `leads` (ws1) | 38 | **69** (+31) |
| `verified_contacts` | 10 | **23** (+13) |
| `lead_assignments` | 38 | **50** (+12) |
| `campaign_leads` | 38 | **69** (+31) |
| `campaign_runs` | 2 | **3** (succeeded, 37 accepted) |

- Lead mới trong DB: **31** (QA query `created_at > 13:15Z` = 31).
- `value_hmac` đúng: 69 row / 69 distinct (dedup không ghi trùng).
- **Lưu ý (không phải bug):** `assigned=12`/37 vì assignee duy nhất (`a4675d4d…`) đạt **capacity 50** (`lead_capacity` default 50, `lead_assignment_service.py:40`). QA confirmed: assigned=50, null=19, total=69. Assignment chạy đúng, chỉ thiếu member thứ 2 trên staging.

→ **`new_in_db = 31 > 0`** (trước bug: 0 với bất kỳ `assigned=N` nào). D4 UNBLOCK.

## Anomaly watch

Log container scan `13:08Z–13:17Z` (cả 3 run):
- **Không có HTTP 5xx, không có exception nào trong persist/billing path.**
- 3 Traceback duy nhất: đều là `muaban_bds` scraper `BrowserType.launch_persistent_context: Chromium distribution 'chrome' is not found at /opt/google/chrome/chrome` — **pre-existing infra issue** của image (chrome không cài), không phải regression; adapter degrade đúng (`degraded_sources`).
- `ChainLens create_webset connection error` (webset adapter) — pre-existing, non-blocking.
- `LiteLLM Router:ERROR lowest_tpm_rpm` — **không tái xuất hiện** trong cửa sổ test.

## Kết luận

- **R1 PASS** — bug PERSIST-FAIL-001 đã được fix thật (`commit` ở `lead_gen_orchestrator.py:1135` trong container live). **CLOSE**.
- **R2 PASS** — micro-extraction dùng đủ 10s timeout, 0 chunk fail.
- **R3 PASS** — `new_in_db > 0` cả response và DB, dedup + capacity đúng. **D4 UNBLOCK**.
- Còn open (ngoài scope persist): `status=partial` do `muaban_bds`/`muasamcong`/`social`/`telegram`/`websets` degraded; Chrome binary thiếu trong image; assignee thứ 2 chưa seed trên staging. Đề xuất PO/Dev xem có cần ticket riêng cho staging adapter coverage không.

## Evidence files

`docs/qa/evidence-persist-retest-2026-12-02/`:
- `payload-r1.json`, `payload-r3.json`, `payload-r3b.json` — request bodies
- `r1-response-summary.json`, `r3-response-summary.json`, `r3b-response-summary.json` — response (trim `leads`/`subtask_plans` chi tiết)
- `r1-logs-full.txt`, `r3-logs-full.txt`, `r3b-logs-full.txt` — container logs mỗi run
- `r3b-count-before.txt` — leads count baseline R3b
- `r1-start.txt`/`r1-end.txt`/`r3-start.txt`/`r3-end.txt`/`r3b-start.txt`/`r3b-end.txt` — timestamps
