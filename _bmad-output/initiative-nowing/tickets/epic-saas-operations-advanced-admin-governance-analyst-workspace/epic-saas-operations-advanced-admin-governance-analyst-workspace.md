---
tracker_id: ""
id: "epic-saas-operations-advanced-admin-governance-analyst-workspace"
type: epic
title: "SaaS Operations, Advanced Admin Governance & Analyst Workspace"
parent: "initiative-nowing"
covers: []
sources: []
companions: []
after: []
assignee: ""
status: done
refined: false
hitl: false
risk: low
---

# SaaS Operations, Advanced Admin Governance & Analyst Workspace

## Description

Nowing nâng cấp từ single-tenant ops lên SaaS operations console: superadmin quản lý workspace/tenant, subscription tier/quota, bulk operations, audit; owner/admin/analyst có dashboard health/adoption và memory browser/research timeline.

## Outcome

Nowing nâng cấp từ single-tenant ops lên SaaS operations console: superadmin quản lý workspace/tenant, subscription tier/quota, bulk operations, audit; owner/admin/analyst có dashboard health/adoption và memory browser/research timeline.

## Requirements

- R141 (parent AR-1): Thêm **suite memory-recall** vào `nowing_evals` (**DONE**: suite + dataset + oracle + metrics + gate đã có; 168 tests passed; baseline ratified 2026-08-04).
- R157 (parent AR-17): Admin console nâng cấp cho SaaS operations: custom workspace roles, tenant subscription tier, bulk operations, workspace health analytics, memory browser/research timeline (PRFAQ Q9, PRD FR-10, admin/SaaS/analyst upgrade — **Epic 29**).
- R143 (parent AR-3): Dedupe/confidence *validation & tuning* (primitive đã có: `repository.py` cosine<0.08 + `update_on_duplicate`, đã wire vào auto-extract) — bench + tune qua eval.
- R148 (parent AR-8): MCP tool contract/selfcheck CI (`EXPECTED_TOOLS`, e2e smoke), toggle-aware.
- R74 (parent FR-100): Custom Workspace Roles — Workspace Owner có thể tạo, sao chép và xoá các vai trò tuỳ chỉnh (`is_system_role=False`) dựa trên mẫu `Viewer`, `Editor`, `Analyst`, `Billing`, hoặc `Custom`. Mỗi vai trò là một bản ghi `WorkspaceRole` với tập quyền `permissions` là tập con của quyền `Owner` cho workspace đó. Chuỗi `"Admin"` bị cấm đặt tên. Thay đổi vai trò được ghi `audit_events`.
- R75 (parent FR-101): Workspace Health Dashboard — Workspace Owner hoặc user có quyền `analytics_read` có thể xem dashboard sức khoẻ workspace: số thành viên hoạt động (DAU/WAU), tốc độ tăng trưởng memory, số truy vấn recall/research/remember, credit tiêu thụ, chi phí mỗi turn, nguồn dữ liệu hàng đầu, và khoảng trống nguồn (source type đã kích hoạt nhưng không có memory mới trong 30 ngày). Dashboard sử dụng bảng/materialized view `workspace_health_daily` được làm mới hàng ngày; ngưỡng quota so sánh với `WorkspaceLimit` của workspace.
- R76 (parent FR-102): Subscription Tier & Quota Management — Superadmin (qua `User.is_superuser` + `require_superuser()`) có thể quản lý các định nghĩa plan (Free/Team/Growth/Enterprise) dưới dạng các bản ghi `WorkspaceLimit` với `plan_tier` và `workspace_id IS NULL`. Workspace Owner có thể yêu cầu đổi tier, ghi vào `subscription_change` với `effective_at` mặc định = now()+7 ngày, trừ khi `immediate=true` và Owner xác nhận. Downgrade bị từ chối `409 Conflict` nếu số memory, thành viên hoặc credit hiện tại vượt quá giới hạn mới. Grandfathering được bảo toàn: cập nhật plan definition không retroactively thay đổi `Wor
- R77 (parent FR-103): Admin Bulk Operations — Superadmin hoặc workspace Owner có thể thực hiện các thao tác hàng loạt trên một tập đối tượng được chọn qua structured filter builder (không NLP query). Mỗi yêu cầu phải có `Idempotency-Key`; backend lưu hash SHA-256 của body trong `idempotency_keys` với TTL 24h. Dry-run trả về số dòng sẽ bị ảnh hưởng trước khi thực thi. Thực thi được lên lịch qua `bulk_op_job` và polling bằng `job_id`. Mỗi dòng bị lỗi ghi vào `bulk_op_errors`; mỗi dòng thành công ghi `audit_events`.
- R78 (parent FR-104): Memory Browser & Research Timeline — Người dùng có quyền `memory_read` và `analytics_read` có thể duyệt toàn bộ memory của workspace qua trình duyệt chuyên dụng tại `/dashboard/[workspace_id]/memory-browser`, với lọc theo `source_type`, `confidence`, `created_at`, `user_id`, tìm kiếm toàn văn, và drill-down vào `MemoryVersion`, `ResearchThread`, `MemoryRelation`. "Research timeline" nhóm memory theo `ResearchThread` và hiển thị branch/merge markers. "Flag for review" tạo row `memory_review_queue` (`status=open`) và thông báo Owner/Editor. v1 không có approval-edit workflow.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 29)

## Notes

- Migrated from v6 epics.md Epic 29; stories: 6.
