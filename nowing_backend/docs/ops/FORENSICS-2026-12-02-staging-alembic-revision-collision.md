# FORENSICS — staging alembic revision collision "250" (2026-12-02)

**Người thực hiện:** NowingPO · **Môi trường:** staging epsilon (`api-staging.nowing.net`, Dokploy app `nowing-stg-api`, id `Cd8skL2rBLKj1Z3qwItno`) · **Mức độ:** mất dữ liệu schema im lặng nếu deploy thẳng — đã phòng ngừa trước khi chạy.

## Bối cảnh

Branch `feature/fix-batch-persist-credit-assignee` base trên `develop`, thiếu 73 commit từ `main` (gồm Epic 44.1 persist fix). NowingDev merge `origin/main` (merge commit `5f0cceea9`), sau đó branch head `468cebd13` → tip `d9207c790`.

Trong lúc merge, phát hiện: **branch và main cùng khai báo alembic revision `250`**, nội dung khác nhau:

| | Revision `250` của branch | Revision `250` của main |
|---|---|---|
| File | `250_verified_contacts_pii_text.py` | `250_workspace_tables_key_and_orphan_backfill.py` |
| down_revision | `249` | `249` |
| Nội dung | `verified_contacts.name/title/phone` → `TEXT` | `workspace_tables.key` column + `uq_workspace_tables_workspace_key` + backfill orphan leads |

Dev xử lý đúng: renumber migration của branch thành `253`, chuỗi linear `250(main) → 251 → 252 → 253`. Repo sau merge có chain đúng.

## Lỗi tiềm ẩn — dev báo sai về state staging

NowingDev báo: *"Staging đang stamp ở 250 sẽ upgrade thuần 250→251→252→253 khi chạy migration — KHÔNG cần re-bootstrap."*

**Claim này SAI.** Staging được migrate lần đầu bằng **250 của branch** (pii_text), trước khi merge. Vì cả hai cùng id `250`, `alembic_version.version_num` trên staging đọc `250` — nhưng nội dung đã apply là của branch, không phải của main.

Nếu deploy thẳng (stamp 250 → chain 250→251→252→253):
- Alembic thấy version `250` đã "applied", nhảy sang `251`.
- **Nội dung 250 của main không bao giờ chạy**: thiếu `workspace_tables.key`, thiếu `uq_workspace_tables_workspace_key`, thiếu backfill.
- Ingest path (`lead_batch_service` get-or-create table) dùng `ON CONFLICT (workspace_id, key)` → **sập vì constraint không tồn tại**. Bug persist quay lại theo cách khó chẩn đoán hơn.

Đo thực trên staging trước khi fix:
```
SELECT version_num FROM alembic_version;        → 250
workspace_tables columns (có key?)              → KHÔNG
pg_constraint uq_workspace_tables_workspace_key → 0 rows
information_schema.tables lead_campaigns         → 0 rows
verified_contacts name/title/phone               → text  (tức 250-branch đã apply)
```

## Cách xử lý

**Backup trước (bắt buộc):**
```bash
ssh epsilon@100.81.148.73 "docker exec nowing-infra-mowpqb-db-1 \
  pg_dump -U nowing -d nowing -Fc -f /tmp/nowing-pre-merge-upgrade-20261202.dump"
# 736,768 bytes
```
Restore nếu cần: `docker exec -i nowing-infra-mowpqb-db-1 pg_restore -U nowing -d nowing --clean <dump>`

**Stamp xuống 249** để alembic replay toàn bộ chain 250→253:
```bash
docker exec nowing-infra-mowpqb-db-1 psql -U nowing -d nowing \
  -c "UPDATE alembic_version SET version_num='249';"
```

**Redeploy** (SERVICE_ROLE=all tự chạy `alembic upgrade head` lúc boot). Kết quả log:
```
Running upgrade 249 -> 250, workspace_tables.key column + unique (workspace_id, key) + orphan backfill (Story 42.7).
Running upgrade 250 -> 251, Lead campaign persistence tables (Epic 44.1).
Running upgrade 251 -> 252, 252 campaign updated_at + skipped_concurrent + token_usage run-cost index
Running upgrade 252 -> 253, Widen verified_contacts PII columns to TEXT.
Migrations completed successfully.
```

**Tại sao replay an toàn:**
- 250-main: `add_column` nullable + `create_unique_constraint` + backfill `ON CONFLICT DO NOTHING` — idempotent, staging mới có 0 leads thật nên backfill rỗng.
- 251/252: bảng mới, chưa tồn tại.
- 253: `ALTER COLUMN TYPE text` trên cột đã `TEXT` — Postgres no-op.
- Rủi ro giữa backup và stamp: không có write traffic (staging chưa dùng, SanTram đã được cảnh báo dừng hunt-cycle).

**Verify sau:**
```
alembic_version                     → 253
workspace_tables.key column         → 1
uq_workspace_tables_workspace_key   → 1
lead_campaigns+campaign_runs+campaign_leads → có
verified_contacts 3 cột              → text
lead_campaigns.updated_at            → có
index campaign_run_id                → 1
smoke: /health 200, JWT 200, PAT /users/me 200 (balance 49,997,518)
```

## Bài học

1. **Alembic revision id là duy nhất theo chuỗi, không theo số.** Hai branch cùng đánh số `250` khiến state DB không phân biệt được "250 nào đã apply". Dev renumber khi merge là đúng, nhưng state DB staging đã tạo bằng 250-cũ **không tự sửa theo repo**.
2. **Khi merge một branch có renumber migration đã apply, luôn query DB thật** để phát hiện drift theo *nội dung*, không tin `version_num` khớp số.
3. **Checklist trước redeploy branch đã renumber:** `pg_dump` → stamp về revision trước điểm phân kỳ → redeploy → verify schema theo từng migration.
4. Giá trị phụ: replay qua đường upgrade thật còn test đúng path production sẽ đi, hơn là drop/re-bootstrap.
