---
tracker_id: ""
id: "epic-knowledge-base-long-term-memory"
type: epic
title: "Knowledge Base + Long-Term Memory"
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

# Knowledge Base + Long-Term Memory

## Description

_Đã DONE: 3.1 upload/index, 3.2 folders, 3.3 hybrid search, 3.4 citation panel, 3.5 AI-file-sort [REMOVED], 3.8 long-term memory storage/retrieval (FR-32, mig 177 + `memories_routes.py` + MCP)._ _Mới 2026-07-25 (readiness Nhóm 3): **3.13** first-run value (FR-40) · **3.14** memory injection bound (`AD-18`)._

## Outcome

_Đã DONE: 3.1 upload/index, 3.2 folders, 3.3 hybrid search, 3.4 citation panel, 3.5 AI-file-sort [REMOVED], 3.8 long-term memory storage/retrieval (FR-32, mig 177 + `memories_routes.py` + MCP)._ _Mới 2026-07-25 (readiness Nhóm 3): **3.13** first-run value (FR-40) · **3.14** memory injection bound (`AD-18`)._

## Requirements

- R141 (parent AR-1): Thêm **suite memory-recall** vào `nowing_evals` (**DONE**: suite + dataset + oracle + metrics + gate đã có; 168 tests passed; baseline ratified 2026-08-04).
- R142 (parent AR-2): Backfill/recovery markdown→`Memory` (mig 178 drop `memory_md`/`shared_memory_md` KHÔNG backfill; `downgrade` chỉ tạo cột rỗng → data-loss có thể đã xảy ra).
- R143 (parent AR-3): Dedupe/confidence *validation & tuning* (primitive đã có: `repository.py` cosine<0.08 + `update_on_duplicate`, đã wire vào auto-extract) — bench + tune qua eval.
- R144 (parent AR-4): Retention + right-to-delete cho `Memory`/versions/relations + scrape data (doc retention đã có mig 176 **[DONE]**; memory chưa).
- R147 (parent AR-7): Legacy memory bridge parity tests (`/…/memory`, `/users/me/memory` backed by `Memory`).
- R148 (parent AR-8): MCP tool contract/selfcheck CI (`EXPECTED_TOOLS`, e2e smoke), toggle-aware.
- R149 (parent AR-9): Memory security: verify `memory:*` RBAC enforced + workspace/user isolation + audit-log writes (hiện chỉ `logger.warning`).
- R37 (parent FR-11): Folders & Document Management — Người dùng tạo/thư mục, di chuyển, đổi tên, xóa documents/folders với permission check.
- R38 (parent FR-12): Hybrid Search over Knowledge Base — Workspace search kết hợp pgvector semantic, full-text, và reciprocal rank fusion. Có endpoint `/documents/search-semantic`.
- R39 (parent FR-13): Citation Panel for Knowledge-base Chunks — Click citation badge trong chat mở right panel hiển thị chunk được trích dẫn cùng chunk window (±5), chunk được highlight và auto-scroll trong panel.
- R3 (parent FR-3): Workspace Lifecycle — Người dùng có thể tạo, liệt kê, xem, cập nhật (tên, mô tả, `citations_enabled`, `qna_custom_instructions`), và xóa workspace.
- R40 (parent FR-32): Long-Term Research Memory  `[DONE — story 3-14; baseline ratified 2026-08-04]` — Workspace lưu trữ facts, decisions, observations, và kết quả research dưới dạng `Memory`, hỗ trợ hybrid search và truy xuất qua REST/MCP. Mỗi memory có lifecycle: create → update → correct → (decay/expire: post-MVP).
- R41 (parent FR-33): Research Continuity — Agent có thể tiếp tục một research thread đã có, tự động recall memory liên quan và citations trước đó.
- R42 (parent FR-34): Memory Correction — Người dùng/agent có thể update hoặc flag một memory là sai/không còn đúng; hệ thống lưu version history.
- R43 (parent FR-36): Legacy Memory Data-Loss Assessment & Recovery  `[RESOLVED 2026-07-25 — KHÔNG mất dữ liệu]` — > **✅ ĐÓNG 2026-07-25.** Ops đã verify: **migration 178 chưa apply trên prod** (`alembic_version` = 174), `memory_md`/`shared_memory_md` **rỗng**, snapshot đã tạo → **không có dữ liệu nào bị mất**. Story `3-10a-legacy-memory-data-safety-spike` = `done`. Recovery path cũng đã build phòng ngừa (`3-10b` = `done`): guard G1.2 trong `178.upgrade()` (raise nếu legacy data chưa backfill) + command app-level `scripts/backfill_legacy_memory.py` (embeddings không chạy được trong raw migration) + 5 integration te
- R44 (parent FR-40): First-Run Value — Research Runs Produce Memory  `[DONE — story 3-13]` — > **Vấn đề, đo bằng code.** `MemoryExtractionService` chỉ có **một** hàm extract: `extract_from_turn` (`app/services/memory/extraction.py:118`). **Không có đường nào extract từ scrape run, deep research, hay document upload.** Cộng với việc workspace mới **không seed gì** (`grep seed|sample|onboarding|welcome|starter|template app/routes/workspaces_routes.py` = **rỗng**; `scripts/` không có seed script), hệ quả là: > > **`nowing_recall` ở session đầu trả rỗng — không phải vì bug, mà vì cấu trúc.** Memory chỉ tồn tại sau khi
- R36 (parent FR-9): Document Upload, Parse & Index — Người dùng upload file hoặc URL; hệ thống parse, chunk, tạo embedding, lưu `Document`, `Chunk`, `DocumentVersion`, `DocumentFile`. Hỗ trợ 50+ định dạng.
- R125 (parent FR-99): Recall precision/noise gate before scale — → chốt ngưỡng precision và top-k noise trên `nowing_evals` trước khi mở rộng auto-extract (PRFAQ IQ1, Q8, RS-7).
- R79 (parent NFR-1): Performance — > **⚠️ Viết lại 2026-07-25 (readiness C-1 + P-5).** NFR-1 cũ chỉ có "CRUD < 500ms" — **không có bound nào cho memory**, trong khi memory là lõi sản phẩm. Việc verify code hôm nay tìm ra **hai đường recall khác nhau**, và chỉ một đường được PRD mô tả: > > | Đường | Nơi chạy | Chặn lượt chat? | PRD cũ mô tả? | Bound cũ | > |---|---|---|---|---| > | **Memory injection** | `MemoryInjectionMiddleware.abefore_agent` | ✅ **CÓ — mọi lượt** | ❌ **KHÔNG** | ❌ không có | > | **Recall tool** | `nowing_recall` · `/memories/search` | chỉ khi agent gọi | ✅ FR-32 (top_k ≤5 hybrid) | ✅ top_k | > 
- R118 (parent NFR-1b): Memory latency & injection bound — *(E3.14 done, AD-18)*.
- R119 (parent NFR-1c): Memory latency & injection bound — *(E3.14 done, AD-18)*.
- R120 (parent NFR-1d): Memory latency & injection bound — *(E3.14 done, AD-18)*.
- R85 (parent NFR-6): Citation Full-Editor Highlight  `[DONE — cải chính 2026-07-25]` — Click citation trong chat scroll/highlight được đoạn snippet tương ứng trong full document editor.
- R87 (parent NFR-8): Recall Quality (eval-gated) `[DONE — story 3-9]` — Chất lượng recall phải được đo và đạt ngưỡng **trước khi ship** lớp memory. Dùng harness `nowing_evals` chạy trên tập truy vấn thực để đo **precision@k** và **noise rate** của `nowing_recall`. Đặt ngưỡng tối thiểu (ví dụ precision@5 ≥ ngưỡng cấu hình; noise ≤ ngưỡng) — **không ship nếu chưa đạt**. Ngưỡng cụ thể chốt cùng SM-10.
- R164 (parent RS-6): right-to-delete + self-host/cloud split
- R165 (parent RS-7): eval-gated launch + chốt số SM
- R166 (parent RS-8): data export

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 3)

## Notes

- Migrated from v6 epics.md Epic 3; stories: 14.
