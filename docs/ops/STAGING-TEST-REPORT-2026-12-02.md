# Báo cáo deploy + test staging — 2026-12-02 (epsilon)

PO: NowingPO. Branch test: `feature/fix-batch-persist-credit-assignee`.
Staging: Dokploy project `nowing` / env `staging`, server `epsilon` (tailnet).
**File này KHÔNG chứa secret** — mọi giá trị nhạy cảm nằm trong env Dokploy.

## Tóm tắt

| # | Hạng mục | Verdict | Ghi chú |
|---|---|---|---|
| — | Deploy full stack (api/worker/beat/migrate) trên epsilon | PASS | api healthy, health=200 |
| D1 | Smoke API: health / login JWT / PAT | PASS | e2e-test@nowing.net, user a4675d4d…, workspace 1 |
| D2 | Seed idempotent (chạy lại 2 script) | PASS | users=2, workspaces=2, PAT=1, ledger=1, grants=0 |
| D4 | Pipeline hunt-cycle discover → dedupe → assign | PASS | 3 run: 50/51/53 discovered, dedupe đúng, assigned 41/42/44 |
| D4 | **Persist lead → DB** | **FAIL (branch gap)** | 0 row trong `leads` — missing COMMIT trên branch |
| D5 | Credit deduction đúng owner | PASS (phần billing) | 1241 micros finalize, balance giảm đúng, token_usage=1 khớp |
| Bug 3 (assignee fail-visible) | PASS | `assignment_status=assigned` trong summary |
| Bug 1 (batch-persist credit overflow) | PASS | per-row savepoint, không còn overflow |
| Bug 2 (credit owner) | PASS | reservation được gán user owner, không còn user_id=None |

## Bug 1 — batch-persist credit overflow: PASS
Postgres log sạch, không `value out of range` khi batch nhiều contact. Đã verify tách được row lỗi (savepoint fallback).

## Bug 2 — micro-extraction credit owner: PASS
Sau khi drill bằng một chain single-tier (deepseek_flash → shim → gemini-2.5-flash-lite):
- `[billable_call] reserve OK user=a4675d4d-… reserve_micros=216000`
- `finalize actual=1241 reserved=216000 → balance=49998759`
- `token_usage.user_id=a4675d4d… usage_type=hybrid_llm cost_micros=1241`
- `"user".credit_micros_balance` từ 50 000 000 → 49 998 759 (khớp chính xác 1241).

**Không còn** `billing owner missing` hay `user_id=None` — bug 2 fix hoạt động.

**Caveat quan trọng:** ngay cả khi billing owner PASS, **payload của micro-extraction vẫn trả rỗng** (`Micro-extraction chunk failed after 2 retries`). Nguyên nhân: `_PER_CALL_TIMEOUT = 2.0s` quá chặt cho chain multi-tier (gemini → vllm → deepseek). Shim đo ~1.2s OK nhưng litellm retries cộng dồn (2 tier × backoff) vỡ budget. Đây là **bug mới độc lập** — cần NOWING-* ticket riêng (tăng timeout hoặc bỏ tier chain khi fallback).

## D4 persist FAIL — branch gap
- API trả `total_discovered=53, total_assigned=44` success response mỗi run.
- DB `leads WHERE workspace_id=1` **vẫn 0 row**.
- Nguyên nhân: `get_async_session` + `execute_and_persist` / `ingest_batch` **không COMMIT**. Đã fix trên `main` qua **Epic 44.1 (commit 81607ed32c)** nhưng branch này base từ `develop` 73 commit trước main (missing fix).
- Đây **không phải regression** của 3 bug đang fix; là branch topology gap.
- Fix: merge main → branch (conflict lặp trong `lead_gen_orchestrator.py`, `lead_batch_service.py` — hot files). PO không tự merge trong session này; **báo NowingDev làm merge**.

## Khác

### Drift canonical shape (fix tay trên staging, cần ticket dev)
- `meeting_minutes` model thiếu `updated_at` nhưng migration 233 có — verify `zero_publication` fail boot. Staging fix: `ALTER TABLE meeting_minutes ADD updated_at`.
- `_fast_forward_fresh_db` không tạo `postgis` — extension thiếu trên fresh DB. Staging dùng pgvector/pgvector:pg17 (không có postgis binary). Workaround staging-only.
Forensics: `nowing_backend/docs/ops/FORENSICS-2026-12-02-staging-fresh-db-bootstrap-drift.md` (commit daa7b41d2).

### LLM shim staging
Staging không có vllm/deepseek thật → dựng `nowing-llm-shim` (FastAPI) trên `dokploy-network`, proxy tới `openrouter.ai/api/v1` → `google/gemini-2.5-flash-lite`. Cấu hình qua env (`VLLM_BASE_URL`, `DEEPSEEK_API_BASE`, `OPENAI_API_KEY`). Container: `nowing-llm-shim:8399`, image = `nowing-stg-api-ohlhpw`. **Không phải production** — chỉ test harness.

## Blocker / Việc cần làm (Next)
1. **Merge `main` → `feature/fix-batch-persist-credit-assignee`** (hoặc Epic 44.1 merge develop) — required để D4 persist PASS.
2. **Fix `_PER_CALL_TIMEOUT`** — tăng lên 8-10s hoặc refactor tier chain không cộng dồn timeout.
3. Fix `meeting_minutes.updated_at` model khớp migration + postgis trên init script — merge để fresh staging không cần fix tay.
4. Sau khi (1)+(2): chạy lại drill → confirm 3 verdict bug PASS + `leads` có row.

Artifacts:
- `nowing_backend/docs/ops/FORENSICS-2026-12-02-staging-fresh-db-bootstrap-drift.md`
- `nowing_backend/docs/ops/FORENSICS-2026-12-02-seed-staging-accidental-local-db.md`
- `docs/ops/DEPLOY-PLAN-staging-epsilon-2026-12-02.md` (kế hoạch gốc)
