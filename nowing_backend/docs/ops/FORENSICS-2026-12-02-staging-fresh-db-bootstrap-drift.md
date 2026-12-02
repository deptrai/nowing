# Forensics — fresh-DB bootstrap drift trên staging epsilon (2026-12-02)

PO: NowingPO. Bối cảnh: deploy branch `feature/fix-batch-persist-credit-assignee`
lên staging epsilon (Dokploy) trên DB **fresh**. Ba drift cùng một class bug
"fresh-DB bootstrap divergence" khiến deploy không thể boot nếu không vá tay.
File này là evidence cho bug report giao NowingDev/QA — các vá tay dưới đây là
**workaround staging-only**, KHÔNG phải fix; fix thật phải vào repo.

## Drift 1 — thiếu extension `postgis` ở fresh-create_all path

- `alembic/env.py::_fast_forward_fresh_db` (fast path cho DB fresh) chỉ tạo
  extensions `vector`, `pg_trgm`, `citext` (lines ~97-99) — **không có postgis**.
- `app/proprietary/platforms/spatial_planning/models.py` dùng
  `Geometry(MULTIPOLYGON, srid=4326)` → `create_all` raise
  `asyncpg.exceptions.UndefinedObjectError: type "geometry" does not exist`.
- Migration `208_add_spatial_planning_zones_table.py` có
  `CREATE EXTENSION IF NOT EXISTS postgis` — nhưng replay path không chạy trên
  fresh DB fast-forward.
- **Gap thứ hai cùng gốc**: image `pgvector/pgvector:pg17` (repo docker-compose.yml
  đang dùng) KHÔNG cài postgis binaries — `CREATE EXTENSION postgis` fail cả khi
  chạy tay (control file missing). Bất kỳ fresh deploy nào từ image này đều chết.
- Workaround staging: build image custom `nowing-postgres:pg17-vector-postgis`
  (pgvector/pgvector:pg17 + postgresql-17-postgis-3 + scripts) trên epsilon
  (/tmp/nowing-pg-build/Dockerfile), swap vào infra compose `nowing-infra`.
- Fix đề xuất cho repo: (a) thêm postgis vào extension list của
  `_fast_forward_fresh_db`; (b) đổi docker-compose.yml sang image có postgis
  (hoặc build image riêng như trên + publish); (c) test integration fresh-DB
  phải cover spatial_planning_zones.

## Drift 2 — model `meeting_minutes` thiếu `updated_at` so với migration + canonical

- `app/models/presentations.py::MeetingMinutes` kế thừa `TimestampMixin` — mixin
  này chỉ có `created_at` (app/db/base.py:30-39). Mọi bảng khác trong repo đều
  khai báo thêm `updated_at = Column(...)` tường minh; `MeetingMinutes` không.
- Migration `233_add_meeting_minutes_table.py` CÓ `updated_at TIMESTAMPTZ NOT NULL
  DEFAULT now()` → replay path đúng, fresh create_all path thiếu cột.
- `app/zero_publication.py::MEETING_MINUTES_COLS` canonical gồm `updated_at`
  → `_format_table_entry` omit cả table khỏi publication → verify strict fail:
  `zero_publication shape mismatch: meeting_minutes: missing from publication`
  → entrypoint exit 1 → crash loop.
- Workaround staging (đã apply tay trên db staging, khớp shape migration 233):
  ```sql
  ALTER TABLE meeting_minutes ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT now();
  ALTER PUBLICATION zero_publication ADD TABLE meeting_minutes (id, workspace_id, thread_id, status, title, error, created_at, updated_at);
  ```
- Fix đề xuất cho repo: thêm `updated_at = Column(TIMESTAMP(timezone=True),
  nullable=False, server_default=text("now()"), onupdate=...)` vào model
  MeetingMinutes (shape khớp migration 233). Không cần migration mới — prod DB
  đã có cột từ 233; chỉ cần align model. Nên thêm test fresh-create_all soi
  canonical zero_publication để chặn regression class này.

## Drift 3 — extension bị drop khi reset schema (ghi nhận, không phải bug repo)

Trong quá trình debug tôi `DROP SCHEMA public CASCADE` để reset fresh DB — hành
động này xoá luôn extensions. Đã recreate tay: postgis, vector, pg_trgm, citext.
Bài học runbook: reset schema phải recreate extensions ngay sau đó, hoặc dùng
drop+create database thay vì schema.

## Trạng thái sau vá (11:20 UTC)

- Migrations pass: 133 tables, alembic_version head (250).
- `zero_publication shape verified` — entrypoint pass, api+worker+beat healthy.
- Workaround chỉ tồn tại trên staging epsilon; deploy fresh chỗ khác sẽ lặp lại
  lỗi cho tới khi fix repo land.
