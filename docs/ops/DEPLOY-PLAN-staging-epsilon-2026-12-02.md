# Kế hoạch deploy + test full trên staging server epsilon (2026-12-02)

PO: NowingPO. Phạm vi: đưa branch `feature/fix-batch-persist-credit-assignee` lên
staging server **epsilon** (Dokploy staging, project `nowing` / env `staging`)
và test full pipeline lead-generation end-to-end trước khi merge.

> Repo là open-source public — tài liệu này cố ý **không chứa secret/password**.
> Mọi giá trị nhạy cảm đặt trong env của Dokploy, không commit.

---

## 0. Trạng thái hiện tại (đã khảo sát trực tiếp 2026-12-02)

**Đã có sẵn trên epsilon:**
- Dokploy staging server `epsilon` (home server, tailnet-only) — status active.
- Project `nowing`, environment `staging` (`Q7fHHWEyW7x3yQLH1iCza`).
- Compose **`nowing-infra`** (`7rzLjWUWudYq_46gj7EEb`) đã deploy xong 05:14 UTC:
  - Postgres 17 (pgvector) — container `nowing-infra-mowpqb-db-1`, healthy, db `nowing` / user `nowing`.
  - Redis 8 — container `nowing-infra-mowpqb-redis-1`, healthy, appendonly + requirepass.
  - Cả hai trên network riêng **`nowing-staging`** (bridge), KHÔNG public port.
- Traefik của Dokploy nghe 80/443; cloudflared tunnel đang chạy (pattern giống chainlens-staging).
- SSH từ máy Luis vào epsilon qua tailnet hoạt động.

**Chưa có:** backend api/worker/beat, migration, seed data, domain, DNS.

**GAP quan trọng — network:** infra compose nằm trên network `nowing-staging`,
trong khi application do Dokploy deploy chạy trên **`dokploy-network`** (overlay).
Hiện db/redis của nowing **chưa join** `dokploy-network` → backend sẽ không
resolve được hostname db. Pattern đúng (theo chainlens-infra trên cùng máy):
service infra phải join thêm `dokploy-network`. Cần sửa compose `nowing-infra`:
thêm network external `dokploy-network` cho cả `db` và `redis` (hoặc đơn giản:
bỏ network riêng, dùng `dokploy-network` như chainlens). **Đây là bước blocking số 1.**

---

## 1. Quyết định kiến trúc staging

| Hạng mục | Quyết định | Lý do |
|---|---|---|
| Branch deploy | `feature/fix-batch-persist-credit-assignee` trước; sau khi QA close bug + merge thì trỏ lại `develop` | Staging là throwaway; test đúng thứ cần test. Merge theo git flow org (develop→staging→main) vẫn chờ Luis duyệt. |
| Dịch vụ deploy | 3 app Dokploy: `nowing-stg-api`, `nowing-stg-worker`, `nowing-stg-beat` (SERVICE_ROLE tương ứng) + chạy migration riêng trước | Mirror production (api/worker/beat tách rời); entrypoint đã hỗ trợ sẵn role. |
| Frontend + zero-cache | **KHÔNG deploy ở phase này** | Test full pipeline lead-gen chỉ cần API; consumer SanTram dùng API/PAT. Frontend thêm sau nếu cần. |
| Truy cập API | HTTP qua traefik trên tailnet, host `api-staging.nowing.net` khai báo domain trong Dokploy (certificateType none — giống chainlens), client thêm `/etc/hosts` trỏ về IP tailnet epsilon | Không đụng DNS public, không cần cert, không lộ service ra internet. `api-staging.nowing.net` hiện đang resolve về production VPS (wildcard) — **tuyệt đối không đổi DNS public trong phase này**. |
| DB name | `nowing` (mặc định infra) — DB fresh, chưa có bảng nào | Phù hợp điều kiện "DB fresh" mà seed scripts yêu cầu. |
| Epic 44 (`lead_campaigns`) | Chấp nhận **artifact mode**: branch này chưa có bảng `lead_campaigns`, campaign mẫu ghi vào `nowing_backend/.seed_artifacts/staging_campaign.json`, `campaign_id=None` | Theo đúng cảnh báo của NowingDev; khi Epic 44 merge về thì chạy lại seed là tự chuyển table mode. |
| Chi phí LLM | Chấp nhận chi phí nhỏ cho micro-extraction khi chạy hunt-cycle test (vài chục lead, cap credit $50) | Staging phải test được credit flow thật — đây là core của 3 bug đang fix. |

---

## 2. Thứ tự thực hiện (runbook)

### Phase A — chuẩn bị hạ tầng (blocking)

**A1. Sửa network của `nowing-infra`** (Dokploy → compose `nowing-infra`):
- Thêm `dokploy-network` (external: true) vào networks của `db` và `redis`, redeploy compose.
- Verify: `docker network inspect dokploy-network` trên epsilon phải thấy
  `nowing-infra-mowpqb-db-1` và `nowing-infra-mowpqb-redis-1`.
- Rollback: infra không chứa data quý (fresh) — worst case recreate compose.

**A2. Lấy credentials infra** từ env của compose trong Dokploy UI
(`DB_USER`, `DB_PASSWORD`, `DB_NAME`, `REDIS_PASSWORD`) — ghi vào env của các
app backend trong Dokploy, không commit, không paste vào chat.

### Phase B — deploy backend

**B1. Tạo 3 applications** trong project `nowing` / env `staging`, server `epsilon`:

| App | appName gợi ý | SERVICE_ROLE | Port container |
|---|---|---|---|
| `nowing-stg-api` | api | 8000 |
| `nowing-stg-worker` | worker | — |
| `nowing-stg-beat` | beat | — |

Mỗi app:
- sourceType `git`, customGitUrl `https://github.com/deptrai/nowing.git` (repo public — không cần SSH key), branch `feature/fix-batch-persist-credit-assignee`, buildType `dockerfile`, dockerfile `nowing_backend/Dockerfile`, dockerContextPath `nowing_backend` — **kiểm tra lại context path theo đúng production** (`yqNCh43qjq9rqWAysLUQ` trên prod; copy nguyên env/config shape từ prod rồi sửa giá trị).
- `autoDeploy=false` (deploy tay trong phase test).
- Env bắt buộc (giá trị thật lấy từ `.env.local` local + secrets Dokploy):

```
NOWING_ENV=staging
NOWING_DEPLOYMENT_MODE=self_host
SERVICE_ROLE=api|worker|beat
DATABASE_URL=postgresql+asyncpg://<DB_USER>:<DB_PASSWORD>@nowing-infra-mowpqb-db-1:5432/nowing
REDIS_URL=redis://:<REDIS_PASSWORD>@nowing-infra-mowpqb-redis-1:6379/0
SECRET_KEY=<random staging secret>
AUTH_TYPE=local
REGISTRATION_ENABLED=false
OPENROUTER_API_KEY=<từ .env.local>
EMBEDDING_MODEL / EMBEDDING_BASE_URL=<theo .env.local>
CHAINLENS_AUTH_CONTEXT_SECRET=<từ .env.local nếu pipeline cần>
NEXT_FRONTEND_URL=http://localhost:3000   # staging không có frontend
STRIPE_CREDIT_BUYING_ENABLED=false        # staging không bán credit thật
```

  Lưu ý driver: backend dùng `postgresql+asyncpg://` — không nhầm thành `postgresql://` (bài học từ BOND).

**B2. Chạy migration** trước khi start api: deploy api 1 lần với `SERVICE_ROLE=migrate`
(job chạy `alembic upgrade head` + verify `zero_publication` rồi exit 0), hoặc đơn giản
để api role chạy lần đầu với `SERVICE_ROLE=all` một lần rồi chuyển — **khuyến nghị:
chạy migrate bằng một lần exec thủ công** cho rõ ràng:

```bash
ssh epsilon
docker run --rm --network dokploy-network \
  --env-file <env-file-api> -e SERVICE_ROLE=migrate \
  <image vừa build>   # hoặc docker exec vào container api trước khi traffic
```

Verify: `psql` (từ trong network) `SELECT count(*) FROM alembic_version` → head = revision 250
(gồm migration 250 `verified_contacts` TEXT — core của bug 1).

**B3. Start api/worker/beat**, check healthy: container api trả 200 `/health` từ trong network.

### Phase C — seed dữ liệu test (đúng thứ tự bắt buộc)

Trên DB fresh: **campaign TRƯỚC, billing SAU** — workspace id 1 phải thuộc e2e-test,
nếu billing chiếm id 1 trước thì campaign script fail-loud (đúng thiết kế).

```bash
# exec vào container api (hoặc chạy từ image với network dokploy-network)
python scripts/seed_staging_campaign.py --database-url "$DATABASE_URL"
python scripts/seed_staging_billing.py  --database-url "$DATABASE_URL"
```

Biên bản T7 script in ra phải có:
- `WORKSPACE_ID=1` (AnSang Hunt Workspace), `CAMPAIGN_ID=None` (artifact mode),
- `API_KEY` (PAT self-host 365 ngày) — **lưu vào chỗ an toàn, không commit**,
- `CREDIT` $50 user + workspace, login e2e `e2e-test@nowing.net`.

Verify idempotent: chạy lại cả 2 script lần nữa → `created=False`, không duplicate.

### Phase D — test full (ai làm gì)

| # | Test | Ai | Pass khi |
|---|---|---|---|
| D1 | Smoke API: `/health`, login JWT `POST /auth/jwt/login` bằng e2e-test account, PAT resolve đúng user+workspace 1 | NowingQA | 200 + authenticated:true (theo evidence dev đã có trên local — làm lại trên staging) |
| D2 | Seed idempotent trên staging (chạy lại scripts, đếm rows) | NowingQA | users=2, workspaces=2, PAT=1, ledger=1, grants=0 |
| D3 | 3 integration test seed (`pytest tests/integration/seed_staging/`) trỏ vào DB staging — hoặc chạy bản copy với TEST_DATABASE_URL staging | NowingQA | 3/3 PASS |
| D4 | **Hunt-cycle end-to-end thật**: chạy `automation/nowing_hunt_cycle.py` (repo AnSang) với `NOWING_BACKEND` trỏ staging + PAT staging | NowingQA điều phối, SanTram hỗ trợ consumer | `new_in_db > 0` hoặc dedup đúng; **không còn batch-persist fail** (bug 1); micro-extraction có credit owner (bug 2); assignee fail-visible (bug 3) |
| D5 | Credit deduction: sau hunt cycle, query `credit_purchases`/usage — micros bị trừ đúng owner workspace 1, không BLOCKED vì `user_id=None` | NowingQA | ledger khớp, không null-user |
| D6 | Regression nhanh unit+integration core lead modules trên branch (chạy local/CI, không phải staging) | NowingQA | không hồi quy so baseline |

**Client config cho D4:** máy chạy hunt cycle thêm `/etc/hosts`:
`<ip-tailnet-epsilon>  api-staging.nowing.net` rồi `NOWING_BACKEND=http://api-staging.nowing.net`
(traefik trên epsilon nghe port 80 qua tailnet). Xong test thì gỡ dòng hosts.

### Phase E — kết thúc vòng

1. NowingQA viết báo cáo retest độc lập (theo QA-gate: chỉ QA close bug).
2. Nếu PASS: NowingPO merge `feature/fix-batch-persist-credit-assignee` → `develop`
   (quyền PO), trỏ staging apps sang branch `develop`, redeploy, chạy lại D1+D4 smoke.
3. Merge `develop`→`staging`→`main` và deploy production: **escalate Luis duyệt từng lần** (git flow org).
4. Migration 250 trên production: theo `docs/ops/RUNBOOK-fix-2026-12-02.md` — backup trước, forensics trước khi migrate.

---

## 3. Rủi ro & lưu ý

- **R1 — network gap** (mục 0): không sửa thì backend không thấy db. Blocking, làm đầu tiên.
- **R2 — artifact mode campaign**: test D4 chạy được nhưng không có `campaign_id` thật trong DB.
  Nếu hunt cycle bắt buộc campaign row (Epic 44 API), cần merge Epic 44 vào branch trước —
  quyết định lúc đọc kết quả D4 đầu tiên.
- **R3 — cost**: micro-extraction tốn credit thật qua OpenRouter; cap ví $50 và số lead nhỏ.
- **R4 — secrets**: repo public. Tuyệt đối không commit `.env`, PAT, DB password.
  File artifact `.seed_artifacts/` đã gitignore — giữ nguyên.
- **R5 — DNS public**: `api-staging.nowing.net` hiện resolve về production VPS (wildcard
  `*.nowing.net`). Không ai được trỏ domain này lung tung; phase này chỉ dùng `/etc/hosts`.
- **R6 — đừng đụng project khác trên epsilon**: chainlens/medirus/drew/elizaos/postiz đang
  chạy chung máy. Chỉ thao tác trong project `nowing`.

## 4. Definition of Done (cho cả kế hoạch này)

- [ ] Infra join `dokploy-network`, verify bằng `docker network inspect`.
- [ ] api/worker/beat healthy trên epsilon, migration head = 250.
- [ ] Seed chạy đúng thứ tự, biên bản T7 lưu lại, idempotent verify pass.
- [ ] 3/3 test seed integration PASS trên staging.
- [ ] Hunt-cycle e2e: evidence `discovered/new_in_db`, credit ledger, không lặp lại 3 bug.
- [ ] Báo cáo QA retest độc lập; bug được QA close.
- [ ] Merge develop (PO) — staging/main escalate Luis.
