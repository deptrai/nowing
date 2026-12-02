# QA STAGING dossier — epsilon, 2026-12-02 (độc lập, QA-gate)

**QA engineer:** NowingQA (BMAD TEA)
**Đối tượng:** branch `feature/fix-batch-persist-credit-assignee` @ `daa7b41d2` trên staging epsilon
**Phạm vi:** D1 (smoke API), D2 (seed state DB), D3 (seed integration test idempotent), anomaly watch
**Nguyên tắc:** mọi kết quả dưới đây do QA tự chạy lại — không dùng evidence của dev/PO.

---

## Môi trường QA dùng

| Hạng mục | Giá trị |
|---|---|
| API staging | `http://api-staging.nowing.net` qua `--resolve ...:100.81.148.73` (tailnet) |
| SSH | `epsilon@100.81.148.73` |
| Container API | `nowing-stg-api-ohlhpw.1.q8n7wi0xtkb0kcjgs46hwboco` (Up, healthy; start 2026-12-02T11:27:28Z) |
| DB | `nowing-infra-mowpqb-db-1` (psql -U nowing -d nowing) |
| Repo local | `/Users/luisphan/Documents/GitHub/nowing`, branch đúng, HEAD `daa7b41d2` |
| Runner D3 | `nowing_backend/.venv/bin/python -m pytest` từ máy QA |

**Cách kết nối DB cho D3:** DB container không publish port. QA mở SSH tunnel `192.168.1.10:5432 → 172.28.0.3:5432` (IP docker bridge của DB, port thật 5432) để guard `assert_engine_target` trong seed script khớp port. Tunnel đã đóng sau khi test xong. (Lần chạy đầu với tunnel port 15432/5433 **fail đúng thiết kế** của guard — `SystemExit: DATABASE_URL mismatch ... server reports nowing@port 5432` — xác nhận guard hoạt động, không phải bug.)

---

## KẾT QUẢ TỔNG

| # | Mục | Verdict | Evidence |
|---|---|---|---|
| D1 | Smoke API: health + JWT login + PAT resolve | **PASS** | 3/3 request 200, body đúng |
| D2 | Seed state DB: không duplicate | **PASS** | users=2, workspaces=2, PAT=1, ledger=1, grants=0 |
| D3 | `test_seed_staging_idempotent.py` trên DB staging thật | **PASS 3/3** | `3 passed, 12 warnings in 5.00s` |
| — | Anomaly watch logs container | **PASS (1 note)** | 1 lỗi LiteLLM Router pre-existing (cliproxy down — đã biết, blocker D4) |

---

## D1 — Smoke API (PASS)

```
GET  /health            → HTTP 200  {"status":"ok","build_id":"unknown","redis":"connected"}
POST /auth/jwt/login    → HTTP 200  {"authenticated":true,"access_expires_at":1796214688}
                          (form-encoded username/password; e2e-test@nowing.net)
GET  /users/me (PAT)    → HTTP 200  {"email":"e2e-test@nowing.net","is_active":true,
                          "credit_micros_balance":50000000,...}
```

Ghi chú: `/auth/login` (JSON) trả 404 và `/auth/jwt/login` với JSON body trả 422 — đó là 2 request thăm dò của QA lúc tìm đúng endpoint (fastapi-users dùng form `username`/`password`), không phải lỗi dịch vụ. Access log container xác nhận đúng chuỗi 404→422→200 là của QA.

## D2 — Seed state DB (PASS)

Query trực tiếp trên staging DB:

```
"user"                 = 2   (e2e-test@nowing.net, staging-owner@nowing.net — cả 2 balance 50000000 micros)
workspaces             = 2   (id 1 AnSang Hunt Workspace, id 2 Staging Owner Workspace)
personal_access_tokens = 1   (label santram-hunt-cycle-api-key, workspace_id 1)
credit_purchases       = 1   (session seed_staging_billing_45000000_50000000, granted 95000000)
credit_transactions    = 0   (grants=0)
```

Ledger row `seed_staging_billing_45000000_50000000` = user_grant 45M + workspace_grant 50M = 95M micros — phù hợp lịch sử seed từng phần (balance hiện đúng target 50M mỗi ví, không dư).

## D3 — Seed integration test trên staging DB thật (PASS 3/3)

Lệnh (từ repo local, branch `daa7b41d2`):

```bash
cd nowing_backend
TEST_DATABASE_URL='postgresql+asyncpg://nowing:***@192.168.1.10:5432/nowing' \
AUTH_TYPE=LOCAL .venv/bin/python -m pytest \
  tests/integration/seed_staging/test_seed_staging_idempotent.py -q -o addopts=''
```

Output: **`3 passed, 12 warnings in 5.00s`**
- `test_billing_seed_is_idempotent` — PASS
- `test_campaign_seed_is_idempotent` — PASS
- `test_campaign_seed_artifact_mode_without_epic44` — PASS (campaign_mode=artifact, đúng kỳ vọng branch chưa có `lead_campaigns`)

**Idempotency verify độc lập (QA tự query DB trước/sau):**

| Metric | Trước test | Sau test (2 lần seed trong mỗi test) |
|---|---|---|
| user / workspaces / PAT / credit_purchases / credit_transactions | 2 / 2 / 1 / 1 / 0 | 2 / 2 / 1 / 1 / 0 (không đổi) |
| e2e-test balance | 50000000 | 50000000 |
| staging-owner balance | 50000000 | 50000000 |

→ Seed chạy 2 lần (billing + campaign, mỗi test seed 2 lần = tổng nhiều lần) **không duplicate row, không cộng dồn credit**.

## Anomaly watch

- `docker logs` 30 phút gần nhất: chỉ 1 lỗi —
  `11:29:03 LiteLLM Router:ERROR lowest_tpm_rpm.py async_log_success_event(): 'NoneType' object has no attribute 'get'`
  - Thời điểm 11:29:03Z **trước** mọi request test của QA (bắt đầu ~11:31Z), không liên quan traffic QA (QA chỉ gọi health/auth/users-me, không gọi LLM).
  - Bản chất: cliproxy/LLM endpoint staging đang down — **đã biết, là blocker D4 hunt-cycle e2e** (ClipOps đang xử lý). Không phải regression của branch này.
- Container API restart lúc 11:27:28Z (ngay trước khi QA bắt đầu) — phù hợp deploy staging vừa xong; RestartCount=0.
- Không có 500/exception nào khác trong logs.

## Chưa verify (theo brief — không chặn)

- **D4 hunt-cycle e2e**: chờ ClipOps khôi phục cliproxy. Khi cliproxy lên, QA sẽ chạy D4.

## Kết luận

**D1 PASS · D2 PASS · D3 PASS 3/3 · anomaly: không có anomaly mới.**
Staging epsilon sẵn sàng cho bước tiếp theo (merge decision của Luis / D4 khi cliproxy sống lại).
