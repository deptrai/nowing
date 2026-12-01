---
tracker_id: ""
id: ""
type: initiative
title: "nowing"
parent: ""
covers: []
sources: []
companions: []
after: []
assignee: ""
refined: false
hitl: false
risk: low
---

# nowing

## Description

Initiative migrate từ BMAD v6: toàn bộ planning artifacts của nowing.

## Outcome

Xem epic tree trong `tickets/`.

## Requirements

1. **R1 (FR-1):** User Authentication — Người dùng có thể đăng ký, đăng nhập, refresh/revoke token, logout-all, và dùng Google OAuth. Desktop có endpoint session riêng.
2. **R2 (FR-2):** API Access for External Clients — Desktop, browser extension, Obsidian plugin, MCP server xác thực bằng Personal Access Token (`nw_pat_...`) hoặc API key.
3. **R3 (FR-3):** Workspace Lifecycle — Người dùng có thể tạo, liệt kê, xem, cập nhật (tên, mô tả, `citations_enabled`, `qna_custom_instructions`), và xóa workspace.
4. **R4 (FR-4):** Workspace Invites & Memberships — Owner/Editor có quyền mời thành viên; membership gắn với `WorkspaceRole`; invite có mã, hạn, số lần dùng.
5. **R5 (FR-10):** RBAC với ba system roles — System roles mặc định chỉ có **Owner**, **Editor**, **Viewer**. Migration 72 đã xóa role `Admin` và chuyển thành viên Admin sang Editor; migration downgrade có thể tạo lại nhưng production không chạy downgrade. Role Admin không còn tồn tại trong danh sách system roles hiện tại.
6. **R6 (FR-6):** Built-in Scraper Connectors — Backend cung cấp các endpoint scraper cho Reddit, YouTube, Instagram, TikTok, Google Search, Google Maps, Amazon, web crawl. Mỗi scraper là một capability tự đăng ký route.
7. **R7 (FR-7):** External OAuth Connectors — Người dùng có thể thêm connector Notion, Slack, Linear, Jira, Google Drive/Calendar/Gmail, Dropbox, OneDrive, Confluence, ClickUp, Airtable, Discord, Luma, … qua OAuth.
8. **R8 (FR-8):** External MCP Connectors — Người dùng có thể thêm MCP server bên ngoài vào workspace thông qua OAuth/composio, cho phép agent sử dụng tool của MCP server đó.
9. **R9 (FR-43):** VietnamWorks Scraper (Vietnam Job Market) — Cung cấp capability `vietnamworks.scrape` gọi `POST https://ms.vietnamworks.com/job-search/v1.0/search` (no auth) để lấy job postings từ VietnamWorks.
10. **R10 (FR-44):** TopCV Scraper (Vietnam Job Market) — Cung cấp capability `topcv.scrape` để lấy job postings từ `https://www.topcv.vn` qua HTML scraping + anti-bot.
11. **R11 (FR-45):** ITviec Scraper (Vietnam Job Market) — Cung cấp capability `itviec.scrape` để lấy job postings từ `https://itviec.com` qua HTML server-rendered parsing.
12. **R12 (FR-46):** Vietnam Job Market Aggregator (`vn_jobs.aggregate`) — Cung cấp capability `vn_jobs.aggregate` để gom dữ liệu từ FR-43, FR-44, FR-45, chuẩn hóa, dedupe, tính confidence score, phát hiện conflict, rồi **gửi `Chunk[]` tới `chainlens-research` qua `POST /v1/ingest/scraper`** để indexing và search. Nowing không giữ local search corpus.
13. **R13 (FR-47):** PII Redaction for Job Data — Pipeline xử lý dữ liệu từ job scrapers **trước khi gửi `Chunk[]` tới `chainlens-research`** (hoặc lưu vào private `Memory`) để phát hiện và loại bỏ/mask thông tin cá nhân (phone, email, names) trong `jobDescription` / `jobRequirement`.
14. **R14 (FR-48):** Canonical Entity Storage & Multi-Domain Indexing (Epic 13) `[REMOVED 2026-08-08 — moved to chainlens-research]` — Canonical entity storage, multi-domain indexing, and unified search now belong to `chainlens-research`, not Nowing. Nowing domain scrapers/aggregators output `Chunk[]` to `chainlens-research` via `POST /v1/ingest/scraper`; `chainlens-research` handles deduplication, embedding, full-text/vector search, and merge history.
15. **R15 (FR-49):** News Aggregation (Epic 14) `[RE-SCOPED 2026-08-08 — feed to chainlens-research]` — As a researcher, I want news from major Vietnamese portals available in my workspace, So that I can search and reference news articles via the Nowing chat agent.
16. **R16 (FR-50):** Financial Data Integration (Epic 15) `[RE-SCOPED 2026-08-08 — feed to chainlens-research]` — As an investment researcher, I want stock prices, financial statements, and market news from CafeF and Vietstock, So that I can analyze company fundamentals via the Nowing chat agent.
17. **R17 (FR-51):** Company Data Integration (Epic 16) `[RE-SCOPED 2026-08-08 — feed to chainlens-research]` — As a business researcher, I want access to 2M+ Vietnamese company profiles with tax codes and registration data, So that I can verify business partners and research market players via the Nowing chat agent.
18. **R18 (FR-52):** E-commerce Intelligence (Epic 17) `[RE-SCOPED 2026-08-08 — feed to chainlens-research]` — As a product researcher, I want product data from Lazada and Shopee Vietnam, So that I can perform pricing analysis and competitor tracking via the Nowing chat agent.
19. **R19 (FR-53):** Social Media Integration (Epic 18 — REMOVED, feature covered by E10) — As a social media analyst, I want public content data from YouTube, Reddit, Instagram, and TikTok, So that I can track sentiment, trends, and influencer content.
20. **R20 (FR-54):** Search Intelligence (Epic 19 — REMOVED, feature covered by ChainLens) — As a researcher, I want Google Search and Maps data integrated, So that I can search the web and find local businesses within Nowing.
21. **R21 (FR-55):** Global E-commerce (Epic 20 — REMOVED, feature covered by E2) — As a product researcher, I want product data from Amazon and Walmart, So that I can perform product research on global markets.
22. **R22 (FR-56):** Public Agent-Chat API for Vertical Clients — As a vertical client, I want to create chat threads and send messages via public API with PAT authentication, So that I can integrate Nowing chat into my application.
23. **R23 (FR-57):** Agent Registry — As a platform administrator, I want to register agents with custom system prompts and tool configurations, So that different vertical clients can have specialized chat agents.
24. **R24 (FR-58):** Scraper Feed to chainlens-research (Ecosystem Integration) — As a platform engineer, I want every Nowing domain scraper and aggregator to feed `chainlens-research` via a canonical ingest endpoint, So that public/vertical search data is indexed in a single canonical index owned by the research engine.
25. **R25 (FR-59):** Gap-Fill Trigger via chainlens-research — As a workspace user, I want the chat agent to trigger a gap-fill research run when the canonical index lacks data for my query, So that the system can fetch missing data on-demand without building a local search corpus.
26. **R26 (FR-60):** Private Data Provider (NowingPrivateProvider) — As a workspace user, I want my private documents and connectors to be searchable by the chat agent without being pre-indexed in `chainlens-research`, So that private data stays in Nowing but can still answer cross-corpus queries.
27. **R27 (FR-61):** Cross-Project Service Auth & Cost Allocation — As a platform operator, I want service-to-service calls between Nowing and `chainlens-research` to be authenticated and metered, So that cost and usage can be attributed correctly and the services cannot be spoofed.
28. **R28 (FR-62):** Canonical Chunk Metadata Schema (`source` enum) — As a platform engineer, I want a strict `Chunk.metadata` schema and `source` enum shared between Nowing and `chainlens-research`, So that ingestion, search, and citation are consistent across the ecosystem.
29. **R29 (FR-63):** Intent Signal Detection `[IN-PROGRESS]` — As a salesperson, I want to detect buying signals from companies (funding, hiring, tech stack changes, executive moves), so that I can reach out at the right moment.
30. **R30 (FR-64):** Lead Scoring & Prioritization `[IN-PROGRESS]` — As a sales manager, I want leads scored and ranked by conversion likelihood, so that my team focuses on the highest-value prospects.
31. **R31 (FR-65):** Enriched Contact Data `[IN-PROGRESS]` — As an SDR, I want verified contact data (email, phone) for my target accounts, so that I can reach out to the right decision-makers.
32. **R32 (FR-66):** Outbound Prospecting Automation `[IN-PROGRESS]` — As a sales team, I want to automate personalized outreach across channels, so that I can scale outbound without sacrificing quality.
33. **R33 (FR-67):** CRM Integration & Write-Back `[IN-PROGRESS]` — As a sales operations manager, I want lead intelligence data synced with our CRM, so that reps work from a single source of truth.
34. **R34 (FR-68):** Zalo Integration (Vietnam Market) `[IN-PROGRESS]` — As a Vietnamese salesperson, I want to communicate with leads via Zalo, because 81% of Vietnamese professionals use Zalo as their primary messaging platform.
35. **R35 (FR-8.1):** Exa MCP Search Connector `[DONE 2026-08-05]` — As a workspace user, I want to connect the Exa AI MCP server as a first-class search connector, So that the agent can answer questions with up-to-date web search and full-page fetch without human-in-the-loop approval.
36. **R36 (FR-9):** Document Upload, Parse & Index — Người dùng upload file hoặc URL; hệ thống parse, chunk, tạo embedding, lưu `Document`, `Chunk`, `DocumentVersion`, `DocumentFile`. Hỗ trợ 50+ định dạng.
37. **R37 (FR-11):** Folders & Document Management — Người dùng tạo/thư mục, di chuyển, đổi tên, xóa documents/folders với permission check.
38. **R38 (FR-12):** Hybrid Search over Knowledge Base — Workspace search kết hợp pgvector semantic, full-text, và reciprocal rank fusion. Có endpoint `/documents/search-semantic`.
39. **R39 (FR-13):** Citation Panel for Knowledge-base Chunks — Click citation badge trong chat mở right panel hiển thị chunk được trích dẫn cùng chunk window (±5), chunk được highlight và auto-scroll trong panel.
40. **R40 (FR-32):** Long-Term Research Memory  `[DONE — story 3-14; baseline ratified 2026-08-04]` — Workspace lưu trữ facts, decisions, observations, và kết quả research dưới dạng `Memory`, hỗ trợ hybrid search và truy xuất qua REST/MCP. Mỗi memory có lifecycle: create → update → correct → (decay/expire: post-MVP).
41. **R41 (FR-33):** Research Continuity — Agent có thể tiếp tục một research thread đã có, tự động recall memory liên quan và citations trước đó.
42. **R42 (FR-34):** Memory Correction — Người dùng/agent có thể update hoặc flag một memory là sai/không còn đúng; hệ thống lưu version history.
43. **R43 (FR-36):** Legacy Memory Data-Loss Assessment & Recovery  `[RESOLVED 2026-07-25 — KHÔNG mất dữ liệu]` — > **✅ ĐÓNG 2026-07-25.** Ops đã verify: **migration 178 chưa apply trên prod** (`alembic_version` = 174), `memory_md`/`shared_memory_md` **rỗng**, snapshot đã tạo → **không có dữ liệu nào bị mất**. Story `3-10a-legacy-memory-data-safety-spike` = `done`. Recovery path cũng đã build phòng ngừa (`3-10b` = `done`): guard G1.2 trong `178.upgrade()` (raise nếu legacy data chưa backfill) + command app-level `scripts/backfill_legacy_memory.py` (embeddings không chạy được trong raw migration) + 5 integration te
44. **R44 (FR-40):** First-Run Value — Research Runs Produce Memory  `[DONE — story 3-13]` — > **Vấn đề, đo bằng code.** `MemoryExtractionService` chỉ có **một** hàm extract: `extract_from_turn` (`app/services/memory/extraction.py:118`). **Không có đường nào extract từ scrape run, deep research, hay document upload.** Cộng với việc workspace mới **không seed gì** (`grep seed|sample|onboarding|welcome|starter|template app/routes/workspaces_routes.py` = **rỗng**; `scripts/` không có seed script), hệ quả là: > > **`nowing_recall` ở session đầu trả rỗng — không phải vì bug, mà vì cấu trúc.** Memory chỉ tồn tại sau khi
45. **R45 (FR-5):** AI File Sorting `[REMOVED]` — Tính năng sắp xếp file tự động bằng AI đã từng được thêm cờ `ai_file_sort_enabled` ở migration 124 nhưng đã bị gỡ bỏ hoàn toàn ở migration 172.
46. **R46 (FR-14):** Chat Threads & Messages — Người dùng tạo thread, gửi message, nhận streaming response. Thread có `title`, `archived`, `visibility`, `workspace_id`, `created_by_id`.
47. **R47 (FR-15):** Multi-agent Runtime with Tools `[BUILT — DONE per sprint-status: core multi-agent + tools + auto-extract]` — Main agent gọi tools (scraper, filesystem, memory, report, podcast, …); có subagents chuyên biệt (chainlens, …); recall workspace memory (agent gọi `nowing_recall`); dùng `AgentFeatureFlags` để bật/tắt middleware.
48. **R48 (FR-16):** Real-time Collaborative Chat — Nhiều người dùng cùng xem/cập nhật thread qua Zero sync; hỗ trợ comments, mentions.
49. **R49 (FR-17):** Anonymous Chat with Quota — Người dùng chưa đăng nhập có thể chat với một document upload và quota giới hạn.
50. **R50 (FR-42):** Chat Response Benchmark — Hệ thống cung cấp benchmark trong `nowing_evals` để đo chat response với dữ liệu thực tế hoặc curated.
51. **R51 (FR-21):** Report Generation & Export — Tạo report từ document/folder; hỗ trợ export ZIP/PDF/DOCX/HTML/LaTeX/EPUB/ODT/plain text.
52. **R52 (FR-22):** Podcast & Video Presentation — Tạo podcast 2 host từ document/folder dưới 20 giây; tạo video presentation với slides/scenes.
53. **R53 (FR-23):** Image Generation — Tạo ảnh từ prompt, model, size, style, quality, response_format.
54. **R54 (FR-18):** Automation Action Types  `[DONE — cải chính 2026-07-25]` — Automation action registry có action `agent_task` (chạy một turn của multi_agent_chat), **direct write-back actions riêng cho Notion/Slack/Linear/Jira**, và `continue_research`.
55. **R55 (FR-19):** Automation Triggers — Hỗ trợ trigger `schedule` (cron) và `event` (webhook/connector event).
56. **R56 (FR-20):** Automation Runs & Retries — Mỗi lần kích hoạt tạo `AutomationRun` với status, error, progress; có retry policy.
57. **R57 (FR-35):** Memory-Driven Automations  `[DONE — cải chính 2026-07-25]` — Automation có thể kích hoạt khi memory thay đổi (ví dụ: có fact mới về competitor) hoặc tiếp tục một research thread đã lưu.
58. **R58 (FR-25):** Web Client (Next.js) — Frontend chính: landing, dashboard, chat, connectors, settings, docs (Fumadocs). Server proxy tới backend qua `/api/v1/[...path]`.
59. **R59 (FR-26):** Desktop Client (Electron) — Bọc web app, thêm global shortcut, quick assist, screenshot assist, folder watcher.
60. **R60 (FR-27):** Browser Extension (Plasmo) — Thu thập lịch sử duyệt web và gửi về backend.
61. **R61 (FR-28):** Obsidian Plugin — Đồng bộ vault qua REST API `/obsidian/*`.
62. **R62 (FR-29):** MCP Server — MCP server expose scraper, KB, **memory**, và research tools qua Model Context Protocol. Client gọi bằng `Authorization: Bearer <NOWING_API_KEY>`.
63. **R63 (FR-30):** Token Usage Tracking — Mỗi assistant turn ghi `TokenUsage` với `prompt_tokens`, `completion_tokens`, `total_tokens`, `cost_micros`, `model_breakdown`, `usage_type`, `thread_id`, `message_id`, `workspace_id`, `user_id`.
64. **R64 (FR-31):** Credit Wallet & Purchases — `User.credit_micros_balance` và `credit_micros_reserved` là ví tín dụng. `CreditPurchase` và `PagePurchase` theo dõi Stripe; `UserIncentiveTask` thưởng credit.
65. **R65 (FR-41):** Admin UI cho Global LLM Model Configuration  `[DONE — story 8-11]` — Platform admin (không phải workspace Owner/Editor/Viewer — một vai trò mới, cấp toàn hệ thống) có thể xem, thêm, sửa, xoá, bật/tắt các **global chat model** (model dùng chung cho Auto mode/toàn platform, hiện chỉ cấu hình được qua `global_llm_config.yaml` hoặc biến môi trường `GLOBAL_LLM_CONFIG_B64`) thông qua một trang settings trên web UI, **không cần** sửa file/env và restart backend.
66. **R66 (FR-41b):** Third-Party Health & Operations Dashboard — As a platform superadmin, I want a unified health dashboard that monitors all third-party integrations (LLM/embedding models, scrapers, proxies, connectors, messaging, payments, storage, infrastructure) so that I can detect and respond to outages, degradation, and cost anomalies before users are affected.
67. **R67 (FR-69):** Outcome-Based Pricing Option `[IN-PROGRESS]` (mới 2026-08-10) — As a sales team, I want to pay per qualified meeting booked (not just per seat), so that cost is tied to actual pipeline value delivered.
68. **R68 (FR-24):** Deep Open-Web Research via ChainLens Engine  `[DONE — contract + regression guard in place; mode default quality→balanced còn 9.3]` — Người dùng và agent có thể chạy truy vấn deep research đa nguồn (web / discussions / academic) và nhận câu trả lời tổng hợp **có trích dẫn**, qua cả REST capability và MCP tool.
69. **R69 (FR-37):** Deep-Research Cost Metering  `[DONE — parser + fallback updated; ChainLens costDollars real observed 2026-08-02]` — Chi phí mỗi lần gọi Deep-Research Engine phải được ghi nhận theo **cost thật do engine báo về**, không theo giá phẳng phỏng đoán.
70. **R70 (FR-38):** Research Degradation & Self-Host Independence  `[DONE — P0, tiền đề trước khi public repo]` — Nowing **không được hard-fail** khi Deep-Research Engine không khả dụng. Nowing phải dùng được mà không cần ChainLens.
71. **R71 (FR-39):** Memory → Scraper-Run Provenance & Source Re-Validation  `[DONE — story 9-6]` — Một `Memory` sinh ra từ dữ liệu scrape phải trỏ được về **đúng lần scrape** đã tạo ra nó, và hệ thống phải chạy lại được truy vấn đó để kiểm fact còn đúng không.
72. **R72 (FR-93):** Full-Stack Web App Builder & Instant Hosting — Người dùng có thể mô tả một ứng dụng web bằng ngôn ngữ tự nhiên, agent sinh project Next.js/React + Tailwind CSS vào `/workspace/web-app`, và deploy 1-click lên `https://[app-name].apps.nowing.net` với HTTPS qua Traefik/Caddy.
73. **R73 (FR-94):** Design View Mark Tool & Presentation Studio — Người dùng có thể chỉnh sửa UI đã sinh bằng công cụ khoanh vùng trực quan (Mark Tool) để AST-mutate JSX, và có thể tạo/xuất slide deck PPTX/Marp từ prompt cùng bản ghi cuộc họp có speaker diarization.
74. **R74 (FR-100):** Custom Workspace Roles — Workspace Owner có thể tạo, sao chép và xoá các vai trò tuỳ chỉnh (`is_system_role=False`) dựa trên mẫu `Viewer`, `Editor`, `Analyst`, `Billing`, hoặc `Custom`. Mỗi vai trò là một bản ghi `WorkspaceRole` với tập quyền `permissions` là tập con của quyền `Owner` cho workspace đó. Chuỗi `"Admin"` bị cấm đặt tên. Thay đổi vai trò được ghi `audit_events`.
75. **R75 (FR-101):** Workspace Health Dashboard — Workspace Owner hoặc user có quyền `analytics_read` có thể xem dashboard sức khoẻ workspace: số thành viên hoạt động (DAU/WAU), tốc độ tăng trưởng memory, số truy vấn recall/research/remember, credit tiêu thụ, chi phí mỗi turn, nguồn dữ liệu hàng đầu, và khoảng trống nguồn (source type đã kích hoạt nhưng không có memory mới trong 30 ngày). Dashboard sử dụng bảng/materialized view `workspace_health_daily` được làm mới hàng ngày; ngưỡng quota so sánh với `WorkspaceLimit` của workspace.
76. **R76 (FR-102):** Subscription Tier & Quota Management — Superadmin (qua `User.is_superuser` + `require_superuser()`) có thể quản lý các định nghĩa plan (Free/Team/Growth/Enterprise) dưới dạng các bản ghi `WorkspaceLimit` với `plan_tier` và `workspace_id IS NULL`. Workspace Owner có thể yêu cầu đổi tier, ghi vào `subscription_change` với `effective_at` mặc định = now()+7 ngày, trừ khi `immediate=true` và Owner xác nhận. Downgrade bị từ chối `409 Conflict` nếu số memory, thành viên hoặc credit hiện tại vượt quá giới hạn mới. Grandfathering được bảo toàn: cập nhật plan definition không retroactively thay đổi `Wor
77. **R77 (FR-103):** Admin Bulk Operations — Superadmin hoặc workspace Owner có thể thực hiện các thao tác hàng loạt trên một tập đối tượng được chọn qua structured filter builder (không NLP query). Mỗi yêu cầu phải có `Idempotency-Key`; backend lưu hash SHA-256 của body trong `idempotency_keys` với TTL 24h. Dry-run trả về số dòng sẽ bị ảnh hưởng trước khi thực thi. Thực thi được lên lịch qua `bulk_op_job` và polling bằng `job_id`. Mỗi dòng bị lỗi ghi vào `bulk_op_errors`; mỗi dòng thành công ghi `audit_events`.
78. **R78 (FR-104):** Memory Browser & Research Timeline — Người dùng có quyền `memory_read` và `analytics_read` có thể duyệt toàn bộ memory của workspace qua trình duyệt chuyên dụng tại `/dashboard/[workspace_id]/memory-browser`, với lọc theo `source_type`, `confidence`, `created_at`, `user_id`, tìm kiếm toàn văn, và drill-down vào `MemoryVersion`, `ResearchThread`, `MemoryRelation`. "Research timeline" nhóm memory theo `ResearchThread` và hiển thị branch/merge markers. "Flag for review" tạo row `memory_review_queue` (`status=open`) và thông báo Owner/Editor. v1 không có approval-edit workflow.
79. **R79 (NFR-1):** Performance — > **⚠️ Viết lại 2026-07-25 (readiness C-1 + P-5).** NFR-1 cũ chỉ có "CRUD < 500ms" — **không có bound nào cho memory**, trong khi memory là lõi sản phẩm. Việc verify code hôm nay tìm ra **hai đường recall khác nhau**, và chỉ một đường được PRD mô tả: > > | Đường | Nơi chạy | Chặn lượt chat? | PRD cũ mô tả? | Bound cũ | > |---|---|---|---|---| > | **Memory injection** | `MemoryInjectionMiddleware.abefore_agent` | ✅ **CÓ — mọi lượt** | ❌ **KHÔNG** | ❌ không có | > | **Recall tool** | `nowing_recall` · `/memories/search` | chỉ khi agent gọi | ✅ FR-32 (top_k ≤5 hybrid) | ✅ top_k | > 
80. **R80 (NFR-2):** Security & Auth — JWT/cookie từ `fastapi-users`; PAT cho external clients. Permission check trên mọi workspace-scoped endpoint. Secrets qua `.env`, không hardcode.
81. **R81 (NFR-3):** Observability — OpenTelemetry trace; logs qua `Log` model; SlowAPI rate limiter. Celery task monitoring.
82. **R82 (NFR-4):** Reliability — Async DB I/O bằng SQLAlchemy async. Celery + Redis cho background tasks. Retry policy cho automation runs và scraper calls.
83. **R83 (NFR-5):** Multi-tenancy Isolation — Mọi workspace-scoped query lọc theo `workspace_id`. `Workspace.api_access_enabled` kiểm soát truy cập API theo workspace.
84. **R84 (NFR-MULTI-1):** Tenant Isolation for Vertical Clients — Mọi memory/recall query từ public agent-chat API **bắt buộc** lọc theo `client_id` (hard filter, không phải soft boost). Một client không bao giờ thấy data của client khác. `client_id` được set qua PostgreSQL RLS context (`SET LOCAL app.current_client_id`). Áp dụng cho: Memory, TokenUsage, Run, ResearchThread.
85. **R85 (NFR-6):** Citation Full-Editor Highlight  `[DONE — cải chính 2026-07-25]` — Click citation trong chat scroll/highlight được đoạn snippet tương ứng trong full document editor.
86. **R86 (NFR-7):** Usage & Credit Dashboard `[DONE]` — Dashboard tổng hợp usage/credit theo workspace, model, connector, thời gian đã được implement ở story `8-3`.
87. **R87 (NFR-8):** Recall Quality (eval-gated) `[DONE — story 3-9]` — Chất lượng recall phải được đo và đạt ngưỡng **trước khi ship** lớp memory. Dùng harness `nowing_evals` chạy trên tập truy vấn thực để đo **precision@k** và **noise rate** của `nowing_recall`. Đặt ngưỡng tối thiểu (ví dụ precision@5 ≥ ngưỡng cấu hình; noise ≤ ngưỡng) — **không ship nếu chưa đạt**. Ngưỡng cụ thể chốt cùng SM-10.
88. **R88 (NFR-9):** Deep-Research Latency & Availability Budget (hai trạng thái) — Latency của Deep-Research Engine là **ràng buộc bên ngoài** với Nowing. NFR này không giả định latency tốt cũng không giả định latency tệ — nó buộc Nowing thiết kế cho trạng thái **chưa biết**, và định nghĩa cổng để nâng cấp khi có số đo.
89. **R89 (NFR-10):** Chat Response Regression Gate — Mọi deploy production phải qua gate chat regression trước khi mở rộng traffic.
90. **R90 (NFR-11):** Scraping Compliance & Anti-Bot Resilience — **1. ToS & Legal (Vietnam job market):** Không được bắt đầu build `vietnamworks.scrape`, `topcv.scrape`, `itviec.scrape` cho đến khi ToS của từng nguồn cho phép automated access và commercial use. Phải hoàn thành legal counsel opinion về employment service provider classification trước khi pilot bắt đầu. Giữ vững phân biệt Nowing là **research/memory layer**, không phải job board / ATS / employment intermediary.
91. **R91 (FR-80):** 1-Click Reverse-ICP from Website / Project URL — → **E21.10** (auto-generate buyer personas, scraper targets & filter presets).
92. **R92 (FR-81):** Actionable Turn Dispatches (Suggested Action Pills) — → **E21.11** (contextual 1-click execution chips after scrape turns).
93. **R93 (FR-82):** Viral Social Outbound Co-pilot — → **E21.12** (AI Voice Learner + Viral post analyzer via Medirus FB/Twitter).
94. **R94 (FR-84):** Smart Whitelist & Do-Not-Call (DNC) Compliance Engine — → **E21.14 P0** (Decree 91/2020/NĐ-CP, CSV import, opt-out protection).
95. **R95 (FR-85):** Unified Multi-Source AI Lead Generation Orchestrator — → **E21.15 P0** (1-chat parallel retrieval across all 15+ scrapers into live table).
96. **R96 (FR-69.2):** Customer Location Profile — → **E26.25** (progressive province/district/ward selector, GSO/TCTK codes, smart search & quick chips).
97. **R97 (FR-69.3):** Location-Aware Adapter Routing — → **E26.26** (coverage quality, location-weighted fit scoring, adapter re-ranking).
98. **R98 (FR-69.4):** Pre-Flight Lead Plan Summary — → **E26.27** (PlanSummaryCard, estimated leads/cost, source coverage badges).
99. **R99 (FR-69.5):** Source Coverage in Right-Canvas — → **E26.28** (source status panel, contextual coverage badges, enable/disable per source).
100. **R100 (FR-69.6):** Smoke Test Feedback Loop — → **E26.29** (5-lead preview, location refinement, re-run diff).
101. **R101 (FR-86):** Nowing Split-View Canvas & Workspace Modernization — → **E21.16 P0** (Unified New Chat, 340px Chat + Dynamic Multi-Mode Matrix, Real Credits & APIs, Sọc Caro, Emerald Green).
102. **R102 (FR-87):** Complete Origami Landing Page & Public Site Transformation — → **E21.17 P0** (10 sections, Origami Mint Logo, 12 verticals).
103. **R103 (FR-88):** Partners Affiliate Portal & $0 Pricing Page Deployment — → **E21.18 P1** ($0 Free tier, 15% recurring affiliate ledger).
104. **R104 (FR-70):** Telegram Web Preview Scraper — → **E22.1** (`t.me/s/{channel}`, no login, zero-risk).
105. **R105 (FR-71):** Telegram MTProto Client Ingestion — → **E22.2** (Telethon, private channels, discussion comments).
106. **R106 (FR-72):** Telegram Scraper Platform Accounts & Session Onboarding — → **E22.2** (AES-256 encrypted `StringSession` in DB).
107. **R107 (FR-73):** Telegram Rate Limiter & FloodWait Cooldown — → **E22.2** (`ScraperPlatformAccountRotator`, Redis mutex lock).
108. **R108 (FR-74):** Telegram Async S3 Media Streaming — → **E22.3** (128KB chunk stream directly to S3/MinIO).
109. **R109 (FR-75):** Telegram Entity Extraction — → **E22.3** (VN phone, BĐS price, email into `raw_entities` JSONB).
110. **R110 (FR-76):** Telegram Realtime Stream Daemon — → **E22.3** (`events.NewMessage` -> Redis Stream `stream:telegram:raw_events`).
111. **R111 (FR-77):** Telegram Alert Engine Trigger — → **E22.3** (matching Telegram messages trigger `AlertRule`).
112. **R112 (FR-78):** Telegram AI Agent Tools — → **E22.3** (`telegram_search_channel`, `telegram_fetch_recent_posts`).
113. **R113 (FR-79):** Telegram PostgreSQL Storage & Zero Cache Sync — → **E22.1** (composite unique `(channel_id, message_id)`).
114. **R114 (FR-89):** Async Scraper Worker Pool (Celery + Redis Streams) — → **E23.1 P0** (Non-blocking background scraping + live matrix stream).
115. **R115 (FR-90):** Official Zalo OA Webhook & ZNS Template Automation — → **E23.2 P0** (Zalo OpenAPI v3 signature verification + ZNS template delivery).
116. **R116 (FR-91):** Automated VietQR Affiliate Payout Reconciliation — → **E23.3 P1** (Instant 24/7 Napas bank settlement + cryptographic audit receipts).
117. **R117 (FR-92):** PostgreSQL RLS & Table Partitioning for Multi-Million Leads — → **E23.4 P1** (Sub-10ms query isolation on partitioned lead stores).
118. **R118 (NFR-1b):** Memory latency & injection bound — *(E3.14 done, AD-18)*.
119. **R119 (NFR-1c):** Memory latency & injection bound — *(E3.14 done, AD-18)*.
120. **R120 (NFR-1d):** Memory latency & injection bound — *(E3.14 done, AD-18)*.
121. **R121 (FR-95):** Data export & portability — → workspace/self-host user có thể export memory, research threads, và citations ra JSON/CSV (PRFAQ Q5, RS-8).
122. **R122 (FR-96):** Encryption-at-rest & key management for cloud memory — → dữ liệu `content`, PII trong `source_input`, và metadata memory/version/relation trong cloud được mã hóa với BYOK hoặc managed key; `embedding` v1 giữ plaintext để HNSW/GIN search hoạt động, mã hóa embedding deferred cho đến khi benchmark searchable encryption (PRFAQ Q4, AD-28.1).
123. **R123 (FR-97):** ToS/legal review + retention policy for long-term scraped data — → review ToS các nguồn, đặt retention + right-to-delete policy + workspace memory count cap trước GA cloud (PRFAQ IQ9, RS-11, AD-DEFER-4, AD-18).
124. **R124 (FR-98):** Self-host OSS onboarding <10 min — → README + `docker compose` + local LLM/embedding config để dev tự host trong 10 phút (PRFAQ Q6, IQ6, RS-13).
125. **R125 (FR-99):** Recall precision/noise gate before scale — → chốt ngưỡng precision và top-k noise trên `nowing_evals` trước khi mở rộng auto-extract (PRFAQ IQ1, Q8, RS-7).
126. **R126 (FR-105):** Proactive Buying Intent Radar (Background Ingestion & Telegram Stream Matcher) — → **E37.1 P0** (Periodic Celery scan on TopCV/VietnamWorks/MST + Redis stream telegram regex keyword matcher).
127. **R127 (FR-106):** Vietnam Cultural Honorific & Relationship Tone Engine — → **E37.2 P0** (Hierarchy/age resolution from MST/LinkedIn, native Anh/Chị/Em/Quý đối tác phrasing for sequencer & auto-reply).
128. **R128 (FR-107):** Smart Meeting Booking Engine for Auto-Reply — → **E37.3 P1** (Google & Lark Calendar free/busy slot extraction, auto meeting invite on positive response).
129. **R129 (FR-108):** Zalo Web Co-pilot in Nowing Lead Clipper — → **E37.4 P0** (Human-in-the-loop contextual drawer on chat.zalo.me, 1-click prefilled message, zero-ban risk).
130. **R130 (FR-109):** Sequencer-to-Artifact Generator (1-Click Mini-Pitch Portal) — → **E37.5 P1** (Automatic static landing page `pitch.nowing.ai/{lead}` with prospect branding & audit from Web Builder).
131. **R131 (FR-110):** Realtime Prospect Engagement Tracker & Telegram Alert Bot Ping — → **E37.6 P1** (Live telemetry on pitch portal views, instant Telegram push alert to sales rep).
132. **R132 (FR-111):** Hybrid Pricing Tiers UI & Auto-Refund Guarantee SLA — → **E37.7 P0** (Starter 990k / Pro 2.490k / Business 5.990k VietQR checkout + 100% credit refund for invalid phones).
133. **R133 (FR-112):** LiveKit SIP Gateway & Kamailio SBC Low-Latency Telephony Bridge — → **E38.1 P0** (SIP Trunk G.711a to WebRTC Opus bridge, sub-5ms internal routing).
134. **R134 (FR-113):** Voice Agent Worker Runtime với Silero VAD & Micro-clause Streaming — → **E38.2 P0** (Silero VAD v5 ONNX, FPT/Deepgram STT, Cartesia/Vbee TTS streaming, Local Filler < 80ms).
135. **R135 (FR-114):** Anti-False-Interruption & Multi-tier Barge-in Engine — → **E38.3 P1** (Audio ducking -14dB, keyword spotting for backchannels, 400ms echo lockout).
136. **R136 (FR-115):** Telephony Compliance Gate, National DNC 5656 & Curfew Scheduler — → **E38.4 P0** (Decree 91 curfew, 1 call/24h frequency cap, 5656 DNC check, DTMF 9/0 opt-out).
137. **R137 (FR-116):** Telecom Signal Classifier, AMD & Dead-air Watchdog Engine — → **E38.5 P1** (AMD sub-4s hangup, dead-air re-prompt and drop before 8s, 180s hard max duration).
138. **R138 (FR-117):** Dynamic DID & Voice Brandname Multi-tenant BYO-SIP Architecture — → **E38.6 P1** (Day-1 instant DID 024/028 provisioning, encrypted BYO-SIP credentials, Brandname portal).
139. **R139 (FR-118):** Outbound Trigger Engine: Speed-to-Lead & Hiring Radar Integration — → **E38.7 P0** (Auto call within 5m of pitch view > 45s, hiring signal trigger, post-call Zalo handoff).
140. **R140 (FR-119):** Voice Billing, Realtime Metering & QA Scorecard — → **E38.8 P0** (2.500đ/min block 6s+1s, 10s hang-up protection cap 15%, automated BANT QA scoring).
141. **R141 (AR-1):** Thêm **suite memory-recall** vào `nowing_evals` (**DONE**: suite + dataset + oracle + metrics + gate đã có; 168 tests passed; baseline ratified 2026-08-04).
142. **R142 (AR-2):** Backfill/recovery markdown→`Memory` (mig 178 drop `memory_md`/`shared_memory_md` KHÔNG backfill; `downgrade` chỉ tạo cột rỗng → data-loss có thể đã xảy ra).
143. **R143 (AR-3):** Dedupe/confidence *validation & tuning* (primitive đã có: `repository.py` cosine<0.08 + `update_on_duplicate`, đã wire vào auto-extract) — bench + tune qua eval.
144. **R144 (AR-4):** Retention + right-to-delete cho `Memory`/versions/relations + scrape data (doc retention đã có mig 176 **[DONE]**; memory chưa).
145. **R145 (AR-5):** Observability + cost/turn quantification (spans extraction/recall + aggregate).
146. **R146 (AR-6):** Auto-extract cost control — **DONE**: kill-switch/global + per-workspace flags, wallet pre-check, spend/budget cap, rate-limit thời gian; 59 tests passed.
147. **R147 (AR-7):** Legacy memory bridge parity tests (`/…/memory`, `/users/me/memory` backed by `Memory`).
148. **R148 (AR-8):** MCP tool contract/selfcheck CI (`EXPECTED_TOOLS`, e2e smoke), toggle-aware.
149. **R149 (AR-9):** Memory security: verify `memory:*` RBAC enforced + workspace/user isolation + audit-log writes (hiện chỉ `logger.warning`).
150. **R150 (AR-10):** Docs/README/epics sync sang research-memory (Fumadocs) + CI docs-drift.
151. **R151 (AR-11):** Data export / portability cho workspace memory và research threads (PRFAQ Q5 — self-host/cloud split, giảm lock-in trước GA).
152. **R152 (AR-12):** Encryption-at-rest + key management cho cloud memory content/PII/metadata; BYOK/managed key; embedding encryption deferred sau benchmark (PRFAQ Q4, AD-28.1).
153. **R153 (AR-13):** ToS/legal review + retention / right-to-delete policy cho dữ liệu scrape lưu dài hạn (PRFAQ IQ9 — Reddit/YouTube/TikTok/Amazon).
154. **R154 (AR-14):** Self-host onboarding <10 phút (`docker compose up`, local LLM/embedding, README mới) (PRFAQ Q6/IQ6 — OSS motion / aha moment).
155. **R155 (AR-15):** Refine recall precision gate: xác định ngưỡng precision/noise trên `nowing_evals` trước khi scale (PRFAQ IQ1 — rủi ro sản phẩm #1; NFR-8 đã có, cần chốt số).
156. **R156 (AR-16):** Epic 13 canonical entity cleanup — `CanonicalEntity` / `app/canonical/` / `canonical_entities_routes.py` và migration/schema liên quan đã dropped khỏi kiến trúc, migration `d33c362fa627` drop tables shipped (commit `542b84d61`, 2026-08-22). [DONE 2026-08-22 — fast-track approved; deprecation skipped because zero live callers verified].
157. **R157 (AR-17):** Admin console nâng cấp cho SaaS operations: custom workspace roles, tenant subscription tier, bulk operations, workspace health analytics, memory browser/research timeline (PRFAQ Q9, PRD FR-10, admin/SaaS/analyst upgrade — **Epic 29**).
158. **R158 (AR-18):** Auditability & traceability cho mọi admin bulk op và tier change: append-only `audit_events` với `actor_id`, `subject_type`, `subject_id`, `diff_payload`, `idempotency_key`.
159. **R159 (RS-1):** auto-extract budget (item-cap + spend-cap + wallet pre-check + rate-limit done)
160. **R160 (RS-2):** recall top_k≤5 (verify)
161. **R161 (RS-3):** beachhead agent-builder→team
162. **R162 (RS-4):** "MCP trước UI sau"/"semantic facts first"
163. **R163 (RS-5):** docs-sync bắt buộc
164. **R164 (RS-6):** right-to-delete + self-host/cloud split
165. **R165 (RS-7):** eval-gated launch + chốt số SM
166. **R166 (RS-8):** data export
167. **R167 (RS-9):** "project memory"=`ResearchThread`?
168. **R168 (RS-10):** cost/turn beta trước pricing
169. **R169 (RS-11):** legal/ToS + retention policy trước GA cloud (PRFAQ)**
170. **R170 (RS-12):** encryption-at-rest + key management cho cloud (PRFAQ)**
171. **R171 (RS-13):** self-host onboarding <10 phút / aha recall (PRFAQ)**

## Constraints

- Migrated from v6 — xem `archive-v6/epics.md` cho FR/NFR đầy đủ và `architecture-*/` cho ADs.
- Epics 1/5/13 không có stories trong v6 (brownfield/archive) — epic files rỗng stories là đúng.
- Story 3.18 xuất hiện 2 lần trong epics.md → entry ids `18` và `18b`; sprint keys phân biệt bằng title slug.
- Sprint keys chứa ký tự tiếng Việt/zero-width — parse bằng `[^^\s:]+`, không normalize.

## Done when

Mọi epic ticket done.

## Boundaries

- Không đổi product code; đây là tái cấu trúc artifacts.

## References

- archive-v6/epics.md — v6 epic breakdown gốc.
- architecture-*/ — architecture spine.

## Notes

- Migration v6 → v7 ngày 2026-11-30; record: `_bmad-output/migration-v6-v7/migration-v6-v7.md`.
- 45 epics (1-18, 20-46), 286 story headers → 285 unique + dup 3.18→18b; 8 stories không có build record (33-1, 33-3, 36-6 → minimal plans done; 46-1..46-5 skeleton epic 46 → entries không plan, state planned).
- spec-36-6a/b là sub-specs của story 36.6 → archive-v6 (không map an toàn sang entry 6).
- PRD canonical prd-Nowing-2026-07-22 (FR-1..104 + FR-8.1/41b); prd-Nowing-2026-10-14 là draft stub giữ nguyên folder. epics.md bổ sung FR-69.2-6, FR-70..92, FR-95..99, FR-105..119, NFR-1b/c/d, AR-1..18, RS-1..13 → tổng 171 requirements.
- FR Coverage Map `→`-pairs (132) + `**FRs:**` fields → epic/story covers; `=` assignments không parse (minor).
- PA: 5 grouping dirs dissolve; 10 non-grouping dirs + ~121 loose files → archive-v6/planning-artifacts/. IA leftovers (~265: evidence/review/specs/archive-epic-13) → archive-v6/implementation-artifacts/ giữ relpath.
- Output-root artifact dirs (audit-artifacts, cross-repo-requests, design-artifacts, operations-artifacts, party-mode, review, review-artifacts, reviews, specs, test-artifacts) giữ nguyên ngoài initiative; README/project-context.md giữ.

