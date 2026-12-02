# Forensics — seed script ghi nhầm vào DB local :5434 (2026-12-02)

## Chuyện gì xảy ra
Lần chạy đầu của `scripts/seed_staging_billing.py` (15:05) truyền
`--database-url postgresql+asyncpg://...@localhost:5432/nowing_seed_fresh`, nhưng
`seed()` lại gọi `resolve_database_url(None)` — rơi về `os.environ["DATABASE_URL"]`.
`app.config` nạp `.env` (`override=False`) nên giá trị đó là DB local **:5434/nowing**.

⇒ 1 user, 1 workspace, 3 system roles, 1 membership, 1 credit_purchases row và
credit balance $50 trên **cả** user + workspace bị ghi vào DB local đang chạy.

## Dữ liệu bị ghi (DB local :5434/nowing)
- user id  `2ebcd1c5-3ff5-4cd7-bff1-348a6a04c87f`  email staging-owner@nowing.net
- workspace id 6  "Staging Owner Workspace"  credit_micros_balance = 50_000_000
- workspace_roles: Owner / Editor / Viewer (workspace_id=6)
- workspace_memberships: (user, ws 6, is_owner=true)
- credit_purchases: stripe_checkout_session_id
  `seed_staging_billing_45000000_50000000`, granted 95_000_000 micros
- user.credit_micros_balance = 50_000_000 (trước đó 5_000_000 default)

## Sửa
- `seed_staging_billing.py` / `seed_staging_campaign.py`: truyền URL đã resolve
  từ CLI/env xuống engine, không đọc lại os.environ sau khi import app.config.
- Xóa đúng 6 row trên bằng id/email cụ thể (không xóa gì khác).

## Bài học
Script seed KHÔNG được import `app.config`/`app.db` trước khi chốt DATABASE_URL,
và phải assert host/db của engine khớp URL người dùng truyền.
