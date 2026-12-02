---
title: Nowing - Epic Breakdown
description: ''
createdAt: '2026-07-28T12:47:48.297Z'
updatedAt: '2026-09-24T00:00:00Z'
tags:
  - bmad
  - bmad-source-bmad-output-planning-artifacts-epics-md
---

---
stepsCompleted: ["step-01-validate-prerequisites", "step-02-design-epics", "step-03-create-stories", "step-04-final-validation"]
inputDocuments:
  - "_bmad-output/planning-artifacts/prfaq-Nowing.md (primary PRFAQ / vision source)"
  - "_bmad-output/planning-artifacts/prds/prd-Nowing-2026-07-22/prd.md"
  - "_bmad-output/planning-artifacts/architecture/architecture-unified-nowing-chainlens-dsh-2026-08-17/ARCHITECTURE-SPINE.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-Nowing-2026-08-15/DESIGN.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-Nowing-2026-08-15/EXPERIENCE.md"
  - "_bmad-output/planning-artifacts/ux-spec-epic26-mission-control-phone-unlock-2026-08-20.md"
  - "_bmad-output/planning-artifacts/prfaq-Nowing-distillate.md (context)"
  - "_bmad-output/planning-artifacts/sprint-change-proposal-2026-07-22.md (epic taxonomy)"
  - "_bmad-output/planning-artifacts/sprint-change-proposal-2026-07-22-vision-pivot.md (epic taxonomy)"
  - "_bmad-output/planning-artifacts/sprint-change-proposal-2026-07-25-chainlens-engine-boundary.md (Epic 9 + FR-24 re-bind)"
  - "_bmad-output/planning-artifacts/prfaq-hr-vertical-vietnam-2026-08-05.md (context)"
  - "_bmad-output/planning-artifacts/feature-brief-hr-vertical-vietnam-2026-08-05.md (context)"
  - "_bmad-output/planning-artifacts/pilot-plan-c-memo-2026-08-05.md (context)"
  - "_bmad-output/planning-artifacts/research/technical-spike-vietnamworks-api-2026-08-05.md (context)"
  - "_bmad-output/planning-artifacts/research/technical-spike-topcv-itviec-2026-08-05.md (context)"
  - "_bmad-output/specs/spec-medirus-connection/SPEC.md (Epic 36 source)"
  - "_bmad-output/planning-artifacts/architecture/architecture-Nowing-2026-09-13/ARCHITECTURE-SPINE.md (Epic 36 ADs)"
  - "_bmad-output/planning-artifacts/ux-spec-epic37-revenue-engine-mobile-responsive-2026-09-17.md (Epic 37 UX spec)"
  - "_bmad-output/planning-artifacts/MASTER-INTEGRATION-PLAN-TRINITY-2026-09-24.md (Epic 40 Trinity Master Integration)"
  - "_bmad-output/planning-artifacts/ux-plan-agent-experience-improvements-2026-11-16.md (Epic 42 source — agent experience + lead pipeline hardening, v4 incl. §11 Invariants)"
---

# Nowing - Epic Breakdown

## Overview

Phân rã epic/story cho Nowing từ PRD (reality-corrected 2026-07-24), Architecture spine, PRFAQ `prfaq-Nowing.md`, và 2 sprint-change-proposal (nguồn taxonomy epic).

> **Bối cảnh (đã verify code):** Nowing là **brownfield** — taxonomy **Epic 1–8 đã tồn tại và phần lớn ĐÃ IMPLEMENT** (migration tới 179; memory layer đã build: mig 177 tables/enums/confidence/HNSW+GIN/RBAC, 179 auto-extract, endpoints `memories_routes.py`, 4 MCP tools). Tài liệu này **không tạo epic mới đè lên epic đã xong**, mà: (a) ghi lại taxonomy thật với trạng thái `[DONE]`/`[PARTIAL]`/`[GAP]`, (b) thêm story **mới** chỉ cho phần còn thiếu (recall eval-gate, data-loss recovery, dedupe tuning, cost guardrails, docs sync).
>
> **Epic 9 (mới 2026-07-25)** là **ngoại lệ có chủ đích** của nguyên tắc trên: nó là epic *mới thật*, không phải retag. Lý do: ChainLens được thăng từ "một connector trong Epic 2" lên **external dependency hạng nhất** (`AD-15`), và ba việc trong đó (contract guard, cost metering, degradation) là **lỗi đang chạy trong production path**, không phải tính năng chưa build. Xem SCP `sprint-change-proposal-2026-07-25-chainlens-engine-boundary.md`.

## Requirements Inventory

### Functional Requirements
`[DONE]` FR-1 Auth · FR-2 API/PAT · FR-3 Workspace lifecycle · FR-4 Invites/memberships · FR-10 RBAC 3 roles · FR-6 Scrapers · FR-7 OAuth connectors · FR-8 MCP connectors · FR-9 Doc upload/index · FR-11 Folders · FR-12 Hybrid search · FR-13 Citation panel · FR-14 Chat threads · FR-15 Multi-agent runtime (+auto-extract) · FR-16 Realtime chat · FR-17 Anonymous chat · **FR-42 Chat Response Benchmark** *(mới 2026-08-04 — telemetry, regression, quality, production query sampler; stories 4.8a–4.8g)* · FR-21 Reports · FR-22 Podcast/video · FR-23 Image · FR-19 Automation triggers · FR-20 Automation runs · FR-25 Web · FR-26 Desktop · FR-27 Extension · FR-28 Obsidian · FR-29 MCP server · FR-30 Token tracking · **FR-32 Memory storage/retrieval** *(dedupe primitive + recall quality gate done; baseline ratified 2026-08-04)* · FR-33 Research continuity · FR-34 Memory correction · **FR-18 Automation actions** *(cải chính 2026-07-25: registry có `agent_task` + `continue_research` + `write_back_jira/linear/notion/slack`)* · **FR-31 Credit wallet** *(dashboard `8-3` = done)* · **FR-35 Memory-driven automations** *(cải chính 2026-07-25: trigger `memory_change` + action `continue_research` + `AutomationRun.research_thread_id` đều có)* · **FR-24 Deep-research via ChainLens engine** *(E9.1b contract regression guard done; mode default handled)* · **FR-38 Research degradation & self-host independence** *(E9.1a done)* · **FR-39 Memory→scraper-run provenance & re-validation** *(E9.6 done)* · **FR-40 First-run value: research run sinh memory** *(E3.13 done)* · **FR-41 Admin UI cho Global LLM Model Configuration** *(E8.11 done)*.
`[DONE]` **FR-37 Deep-research cost metering** (`costDollars` parser done; fallback ~$0.06; cost thực tế ChainLens 2026-08-02: research speed $0.0353 / balanced $0.0482 / quality $0.0671) → **E9.2 P0**.
`[DONE]` **FR-43 VietnamWorks scraper** → **E12.1 P0** (public API, no auth; spike passed; legal/ToS approved, anti-bot POC passed).
`[DONE]` **FR-44 TopCV scraper** → **E12.2 P0** (HTML + anti-bot; Cloudflare challenge; legal/ToS approved, anti-bot POC passed).
`[DONE]` **FR-45 ITviec scraper** → **E12.3 P0** (HTML server-rendered; salary hidden; legal/ToS approved, anti-bot POC passed).
`[DONE]` **FR-46 `vn_jobs.aggregate`** → **E12.4a–e P0 (split: normalization, dedupe/conflict, PII, ingest, exposure)** (cross-source normalization, dedupe, confidence, conflict detection; legal/ToS approved).
`[DONE]` **FR-47 PII redaction for job data** → **E12.5 P0** (mask/drop phone, email, names before memory; legal/ToS approved).

> **Reconciliation note (2026-08-24):** FR-43–47 are `DONE` in `epics.md` and Stories `12.1–12.5` are `done` in `sprint-status.yaml` because the code is merged. PRD tags were ratified to `[DONE]` in the 2026-08-25 `bmad-prd` pass; see `AMENDMENT-PRD-Status-Ratification-2026-08-24.md` and the updated `prd-Nowing-2026-07-22/prd.md`.

`[RE-SCOPED]` **FR-49/50/51/52 News/Financial/Company/E-commerce Intelligence** → **E14/E15/E16/E17** (re-scoped 2026-08-08 — feed `chainlens-research` via `NowingIngestService`; governed by `AD-34`, `AD-35`).
`[DONE]` **FR-56 Public Agent-Chat API + FR-57 Agent Registry + NFR-MULTI-1** → **E18** (public API endpoints, `AgentConfig` registry, `client_id` tenancy, cost traceability, rate limiting + RLS).
`[DONE]` **FR-58 Scraper Feed + FR-59 Gap-Fill + FR-60 Private Provider + FR-61 Service Auth + FR-62 Canonical Chunk Schema** → **E20** (ingest to `chainlens-research`, `NowingPrivateProvider`, service-to-service auth + `TokenUsage`, canonical `Chunk` contract).

`[IN-PROGRESS]` **FR-63 Intent Signal Detection** → **E21.1** (buying signals: funding, hiring, tech stack, executive moves).
`[IN-PROGRESS]` **FR-64 Lead Scoring & Prioritization** → **E21.2** (composite score: fit + intent).
`[IN-PROGRESS]` **FR-65 Vietnam Phone & Contact Waterfall Engine** → **E21.3 P0** (3-tier: Batdongsan Token Pool → Chotot API → Zalo UID verification + Auto-refund SLA).
`[IN-PROGRESS]` **FR-66 Outbound Prospecting Automation & Panel** → **E21.4** (email + multi-source lead generation from all scrapers).
`[IN-PROGRESS]` **FR-67 CRM Integration & Lark Base / Google Sheets 1-Click Sync** → **E21.5** (HubSpot, Salesforce, Lark Base, Google Sheets, Pancake/Haravan webhooks).
`[IN-PROGRESS]` **FR-68 Vietnam Outbound Automation (Zalo OA & Telegram Sender)** → **E21.6 P0** (Zalo Assisted Chat Deep-link `zalo.me/{phone}`, Zalo OA ZNS, Telegram Bot alert).
`[IN-PROGRESS]` **FR-69 Outcome-Based Pricing & Transparent Credit Ledger** → **E21.7** ($0 chat & sequencer, pay per verified lead / outcome meeting).
`[DONE]` **FR-80 1-Click Reverse-ICP from Website / Project URL** → **E21.10** (auto-generate buyer personas, scraper targets & filter presets).
`[DONE]` **FR-81 Actionable Turn Dispatches (Suggested Action Pills)** → **E21.11** (contextual 1-click execution chips after scrape turns).
`[DONE]` **FR-82 Viral Social Outbound Co-pilot** → **E21.12** (AI Voice Learner + Viral post analyzer via Medirus FB/Twitter).
`[DONE]` **FR-84 Smart Whitelist & Do-Not-Call (DNC) Compliance Engine** → **E21.14 P0** (Decree 91/2020/NĐ-CP, CSV import, opt-out protection).
`[DONE]` **FR-85 Unified Multi-Source AI Lead Generation Orchestrator** → **E21.15 P0** (1-chat parallel retrieval across all 15+ scrapers into live table).
`[NEW]` **FR-69.2 Customer Location Profile** → **E26.25** (progressive province/district/ward selector, GSO/TCTK codes, smart search & quick chips).
`[NEW]` **FR-69.3 Location-Aware Adapter Routing** → **E26.26** (coverage quality, location-weighted fit scoring, adapter re-ranking).
`[NEW]` **FR-69.4 Pre-Flight Lead Plan Summary** → **E26.27** (PlanSummaryCard, estimated leads/cost, source coverage badges).
`[NEW]` **FR-69.5 Source Coverage in Right-Canvas** → **E26.28** (source status panel, contextual coverage badges, enable/disable per source).
`[NEW]` **FR-69.6 Smoke Test Feedback Loop** → **E26.29** (5-lead preview, location refinement, re-run diff).
`[DONE]` **FR-86 Nowing Split-View Canvas & Workspace Modernization** → **E21.16 P0** (Unified New Chat, 340px Chat + Dynamic Multi-Mode Matrix, Real Credits & APIs, Sọc Caro, Emerald Green).
`[DONE]` **FR-87 Complete Origami Landing Page & Public Site Transformation** → **E21.17 P0** (10 sections, Origami Mint Logo, 12 verticals).
`[DONE]` **FR-88 Partners Affiliate Portal & $0 Pricing Page Deployment** → **E21.18 P1** ($0 Free tier, 15% recurring affiliate ledger).

`[DONE]` **FR-70 Telegram Web Preview Scraper** → **E22.1** (`t.me/s/{channel}`, no login, zero-risk).
`[DONE]` **FR-71 Telegram MTProto Client Ingestion** → **E22.2** (Telethon, private channels, discussion comments).
`[DONE]` **FR-72 Telegram Scraper Platform Accounts & Session Onboarding** → **E22.2** (AES-256 encrypted `StringSession` in DB).
`[DONE]` **FR-73 Telegram Rate Limiter & FloodWait Cooldown** → **E22.2** (`ScraperPlatformAccountRotator`, Redis mutex lock).
`[DONE]` **FR-74 Telegram Async S3 Media Streaming** → **E22.3** (128KB chunk stream directly to S3/MinIO).
`[DONE]` **FR-75 Telegram Entity Extraction** → **E22.3** (VN phone, BĐS price, email into `raw_entities` JSONB).
`[DONE]` **FR-76 Telegram Realtime Stream Daemon** → **E22.3** (`events.NewMessage` -> Redis Stream `stream:telegram:raw_events`).
`[DONE]` **FR-77 Telegram Alert Engine Trigger** → **E22.3** (matching Telegram messages trigger `AlertRule`).
`[DONE]` **FR-78 Telegram AI Agent Tools** → **E22.3** (`telegram_search_channel`, `telegram_fetch_recent_posts`).
`[DONE]` **FR-79 Telegram PostgreSQL Storage & Zero Cache Sync** → **E22.1** (composite unique `(channel_id, message_id)`).

`[DONE]` **FR-89 Async Scraper Worker Pool (Celery + Redis Streams)** → **E23.1 P0** (Non-blocking background scraping + live matrix stream).
`[DONE]` **FR-90 Official Zalo OA Webhook & ZNS Template Automation** → **E23.2 P0** (Zalo OpenAPI v3 signature verification + ZNS template delivery).
`[DONE]` **FR-91 Automated VietQR Affiliate Payout Reconciliation** → **E23.3 P1** (Instant 24/7 Napas bank settlement + cryptographic audit receipts).
`[DONE]` **FR-92 PostgreSQL RLS & Table Partitioning for Multi-Million Leads** → **E23.4 P1** (Sub-10ms query isolation on partitioned lead stores).

`[IN-PROGRESS]` **FR-93 Full-Stack Web App Builder & Instant Hosting** → **E27.1** (27.1a `done`; 27.1b/27.1c `in-progress`; 27.1 parent/tracking `in-progress`; governed by `AD-113`).
`[IN-PROGRESS]` **FR-94 Design View Mark Tool & Presentation Studio** → **E27.2** (27.2a/27.2b `ready-for-dev`; 27.1d `in-progress`; governed by `AD-114`).

> **⚠️ Out-of-PRD scope (FR-70–FR-92):** Các FR từ **FR-70 đến FR-92** (Telegram scraper Epic 22, lead-gen extensions Epic 21 mở rộng, infrastructure Epic 23) không xuất hiện trong PRD canonical `prd-Nowing-2026-07-22/prd.md`. Chúng được giữ lại trong `epics.md` như **implementation backlog / market-specific elaboration**, không phải nguồn sự thật về requirements. **FR-93/FR-94 (Epic 27) là in-PRD** theo PRD Amendment `AMENDMENT-Epic-27-Manus-Autonomous-Workstation-2026-08-20.md`.

> **✅ Implementation Readiness Closeout (2026-08-20):**
> - `FR-48` đã bị loại bỏ khỏi PRD Nowing (moved to `chainlens-research`).
> - `FR-50`, `FR-51`, `FR-52` đã được re-scope thành "feed to `chainlens-research`"; coverage trong `epics.md` thể hiện qua `Story 20.1`, `FR-58`, `FR-62` và các story 15.1/15.2/16.1/16.2/17.1/17.2.
> - `FR-70–FR-92` được ratify là out-of-PRD implementation backlog.
> - `FR-93–FR-94` được đưa vào PRD canonical qua `AMENDMENT-Epic-27-Manus-Autonomous-Workstation-2026-08-20.md`; Epic 27 nâng lên `in-progress` (27.1a `done`, 27.1/27.1b/c/d `in-progress` per `web-builder-27-1-status-audit-2026-08-25.md`, 27.2a/27.2b `ready-for-dev`).
> - Forward dependencies 2.10→3.15 (soft), 9.5→9.6 (deferred hard), 20.1→20.4 (prerequisite satisfied) đã được phân loại và ghi rõ trong `epics.md` và PRD Amendment `AMENDMENT-Implementation-Readiness-Closeout-2026-08-20.md`.

`[DONE — NFR]` **NFR-1b/1c/1d Memory latency & injection bound** *(E3.14 done, AD-18)*.
`[RESOLVED]` FR-36 Legacy memory data-loss (2026-07-25 — không mất dữ liệu; 178 chưa apply prod, `memory_md` rỗng, snapshot đã tạo; guard + backfill + 5 test qua `3-10a`/`3-10b`).
`[REMOVED]` FR-5 AI File Sorting.

> **⚠️ Re-bind 2026-07-25 (SCP `sprint-change-proposal-2026-07-25-chainlens-engine-boundary.md`, ✅ ADOPTED):** **FR-24 rời Epic 2 (Connectors) sang Epic 9.** ChainLens không phải connector/scraper ngang hàng Reddit — nó là external dependency hạng nhất (`AD-15`). FR-37, FR-38, NFR-9 là mới. Story `2-4` giữ `done` làm lịch sử (nó đã ship tool thật), không revert.

#### PRFAQ-derived Functional Requirement Gaps (post-pivot 2026-08-04)

`[BACKLOG]` **FR-95 Data export & portability** → workspace/self-host user có thể export memory, research threads, và citations ra JSON/CSV (PRFAQ Q5, RS-8).
`[BACKLOG]` **FR-96 Encryption-at-rest & key management for cloud memory** → dữ liệu `content`, PII trong `source_input`, và metadata memory/version/relation trong cloud được mã hóa với BYOK hoặc managed key; `embedding` v1 giữ plaintext để HNSW/GIN search hoạt động, mã hóa embedding deferred cho đến khi benchmark searchable encryption (PRFAQ Q4, AD-28.1).
`[BACKLOG]` **FR-97 ToS/legal review + retention policy for long-term scraped data** → review ToS các nguồn, đặt retention + right-to-delete policy + workspace memory count cap trước GA cloud (PRFAQ IQ9, RS-11, AD-DEFER-4, AD-18).
`[BACKLOG]` **FR-98 Self-host OSS onboarding <10 min** → README + `docker compose` + local LLM/embedding config để dev tự host trong 10 phút (PRFAQ Q6, IQ6, RS-13).
`[BACKLOG]` **FR-99 Recall precision/noise gate before scale** → chốt ngưỡng precision và top-k noise trên `nowing_evals` trước khi mở rộng auto-extract (PRFAQ IQ1, Q8, RS-7).

`[NEW — BACKLOG]` **FR-100 Custom Workspace Roles & Permissions Builder** → workspace owner hoặc superuser có thể tạo/custom role ngoài 3 system roles mặc định, gán permissions chi tiết theo resource/action (PRD FR-10, PRFAQ Q9 context, admin nâng cấp cho SaaS operations).
`[NEW — BACKLOG]` **FR-101 Workspace Health & Adoption Analytics Dashboard** → owner/admin/analyst xem tổng quan workspace (active members, memory growth, query volume, credit burn, source coverage, recall quality) để quản lý adoption và cost.
`[NEW — BACKLOG]` **FR-102 Tenant Subscription Tier & Quota Management** → superadmin quản lý plan/trial/upgrade/downgrade cho workspace, gán quota memory/credits/users theo tier, ghi ledger thay đổi.
`[NEW — BACKLOG]` **FR-103 Admin Bulk Operations Console** → superadmin thực hiện bulk credit, suspend, export, delete, broadcast trên nhiều workspace/user từ một màn hình với dry-run và audit log.
`[NEW — BACKLOG]` **FR-104 Memory Browser & Research Timeline for Analyst** → analyst/owner duyệt memory theo thread, source type, confidence, time; click-to-source citation; filter và flag noisy/corrupted facts (PRFAQ Q9, UX-DR-PRFAQ-1).

`[NEW — READY-FOR-DEV]` **FR-105 Proactive Buying Intent Radar (Background Ingestion & Telegram Stream Matcher)** → **E37.1 P0** (Periodic Celery scan on TopCV/VietnamWorks/MST + Redis stream telegram regex keyword matcher).
`[NEW — READY-FOR-DEV]` **FR-106 Vietnam Cultural Honorific & Relationship Tone Engine** → **E37.2 P0** (Hierarchy/age resolution from MST/LinkedIn, native Anh/Chị/Em/Quý đối tác phrasing for sequencer & auto-reply).
`[NEW — READY-FOR-DEV]` **FR-107 Smart Meeting Booking Engine for Auto-Reply** → **E37.3 P1** (Google & Lark Calendar free/busy slot extraction, auto meeting invite on positive response).
`[NEW — READY-FOR-DEV]` **FR-108 Zalo Web Co-pilot in Nowing Lead Clipper** → **E37.4 P0** (Human-in-the-loop contextual drawer on chat.zalo.me, 1-click prefilled message, zero-ban risk).
`[NEW — READY-FOR-DEV]` **FR-109 Sequencer-to-Artifact Generator (1-Click Mini-Pitch Portal)** → **E37.5 P1** (Automatic static landing page `pitch.nowing.ai/{lead}` with prospect branding & audit from Web Builder).
`[NEW — READY-FOR-DEV]` **FR-110 Realtime Prospect Engagement Tracker & Telegram Alert Bot Ping** → **E37.6 P1** (Live telemetry on pitch portal views, instant Telegram push alert to sales rep).
`[NEW — READY-FOR-DEV]` **FR-111 Hybrid Pricing Tiers UI & Auto-Refund Guarantee SLA** → **E37.7 P0** (Starter 990k / Pro 2.490k / Business 5.990k VietQR checkout + 100% credit refund for invalid phones).

`[NEW — READY-FOR-DEV]` **FR-112 LiveKit SIP Gateway & Kamailio SBC Low-Latency Telephony Bridge** → **E38.1 P0** (SIP Trunk G.711a to WebRTC Opus bridge, sub-5ms internal routing).
`[NEW — READY-FOR-DEV]` **FR-113 Voice Agent Worker Runtime với Silero VAD & Micro-clause Streaming** → **E38.2 P0** (Silero VAD v5 ONNX, FPT/Deepgram STT, Cartesia/Vbee TTS streaming, Local Filler < 80ms).
`[NEW — READY-FOR-DEV]` **FR-114 Anti-False-Interruption & Multi-tier Barge-in Engine** → **E38.3 P1** (Audio ducking -14dB, keyword spotting for backchannels, 400ms echo lockout).
`[NEW — READY-FOR-DEV]` **FR-115 Telephony Compliance Gate, National DNC 5656 & Curfew Scheduler** → **E38.4 P0** (Decree 91 curfew, 1 call/24h frequency cap, 5656 DNC check, DTMF 9/0 opt-out).
`[NEW — READY-FOR-DEV]` **FR-116 Telecom Signal Classifier, AMD & Dead-air Watchdog Engine** → **E38.5 P1** (AMD sub-4s hangup, dead-air re-prompt and drop before 8s, 180s hard max duration).
`[NEW — READY-FOR-DEV]` **FR-117 Dynamic DID & Voice Brandname Multi-tenant BYO-SIP Architecture** → **E38.6 P1** (Day-1 instant DID 024/028 provisioning, encrypted BYO-SIP credentials, Brandname portal).
`[NEW — READY-FOR-DEV]` **FR-118 Outbound Trigger Engine: Speed-to-Lead & Hiring Radar Integration** → **E38.7 P0** (Auto call within 5m of pitch view > 45s, hiring signal trigger, post-call Zalo handoff).
`[NEW — READY-FOR-DEV]` **FR-119 Voice Billing, Realtime Metering & QA Scorecard** → **E38.8 P0** (2.500đ/min block 6s+1s, 10s hang-up protection cap 15%, automated BANT QA scoring).

### NonFunctional Requirements
`[DONE]` NFR-2 Security · NFR-3 Observability · NFR-4 Reliability · NFR-5 Multi-tenancy isolation · **NFR-6 Citation jump-to-source** *(cải chính 2026-07-25: `editorPanelAtom` CÓ `chunkId`; `AD-DEFER-1` đã đóng)* · **NFR-7 Usage dashboard** *(story `8-3` = done)* · **NFR-8 Recall quality eval-gate** *(story `3-9` = done; baseline ratified 2026-08-04)* · **NFR-9 Deep-research latency & availability budget** *(story `9-3` = done; State A async deliverable default; State B sync chat-mode gated on measured p95 `balanced` ≤30s)* · **NFR-10 Chat Response Regression Gate** *(mới 2026-08-04 — stories 4.8b/4.8e/4.8f/4.8g/4.8h done; `chat/regression` baseline ratification pending measured run)*.  **NFR-11 Scraping compliance & anti-bot resilience (Vietnam job market)** *(mới 2026-08-05 — ToS review, legal counsel, anti-bot POC, PII pipeline)*. `[PARTIAL]` NFR-1 Performance (bounds mơ hồ — **và không có epic nào nhận**, xem readiness C-1).

### Additional Requirements
Starter template: **KHÔNG — brownfield**. Component mới thật sự duy nhất trong Structural Seed: `nowing_evals/` (đã tồn tại, cần thêm memory suite).
- **AR-1** Thêm **suite memory-recall** vào `nowing_evals` (**DONE**: suite + dataset + oracle + metrics + gate đã có; 168 tests passed; baseline ratified 2026-08-04).
- **AR-2** Backfill/recovery markdown→`Memory` (mig 178 drop `memory_md`/`shared_memory_md` KHÔNG backfill; `downgrade` chỉ tạo cột rỗng → data-loss có thể đã xảy ra).
- **AR-3** Dedupe/confidence *validation & tuning* (primitive đã có: `repository.py` cosine<0.08 + `update_on_duplicate`, đã wire vào auto-extract) — bench + tune qua eval.
- **AR-4** Retention + right-to-delete cho `Memory`/versions/relations + scrape data (doc retention đã có mig 176 **[DONE]**; memory chưa).
- **AR-5** Observability + cost/turn quantification (spans extraction/recall + aggregate).
- **AR-6** Auto-extract cost control — **DONE**: kill-switch/global + per-workspace flags, wallet pre-check, spend/budget cap, rate-limit thời gian; 59 tests passed.
- **AR-7** Legacy memory bridge parity tests (`/…/memory`, `/users/me/memory` backed by `Memory`).
- **AR-8** MCP tool contract/selfcheck CI (`EXPECTED_TOOLS`, e2e smoke), toggle-aware.
- **AR-9** Memory security: verify `memory:*` RBAC enforced + workspace/user isolation + audit-log writes (hiện chỉ `logger.warning`).
- **AR-10** Docs/README/epics sync sang research-memory (Fumadocs) + CI docs-drift.
- **AR-11** Data export / portability cho workspace memory và research threads (PRFAQ Q5 — self-host/cloud split, giảm lock-in trước GA).
- **AR-12** Encryption-at-rest + key management cho cloud memory content/PII/metadata; BYOK/managed key; embedding encryption deferred sau benchmark (PRFAQ Q4, AD-28.1).
- **AR-13** ToS/legal review + retention / right-to-delete policy cho dữ liệu scrape lưu dài hạn (PRFAQ IQ9 — Reddit/YouTube/TikTok/Amazon).
- **AR-14** Self-host onboarding <10 phút (`docker compose up`, local LLM/embedding, README mới) (PRFAQ Q6/IQ6 — OSS motion / aha moment).
- **AR-15** Refine recall precision gate: xác định ngưỡng precision/noise trên `nowing_evals` trước khi scale (PRFAQ IQ1 — rủi ro sản phẩm #1; NFR-8 đã có, cần chốt số).
- **AR-16** Epic 13 canonical entity cleanup — `CanonicalEntity` / `app/canonical/` / `canonical_entities_routes.py` và migration/schema liên quan đã dropped khỏi kiến trúc, migration `d33c362fa627` drop tables shipped (commit `542b84d61`, 2026-08-22). [DONE 2026-08-22 — fast-track approved; deprecation skipped because zero live callers verified].
- **AR-17** Admin console nâng cấp cho SaaS operations: custom workspace roles, tenant subscription tier, bulk operations, workspace health analytics, memory browser/research timeline (PRFAQ Q9, PRD FR-10, admin/SaaS/analyst upgrade — **Epic 29**).
- **AR-18** Auditability & traceability cho mọi admin bulk op và tier change: append-only `audit_events` với `actor_id`, `subject_type`, `subject_id`, `diff_payload`, `idempotency_key`.

**Requirements signals:** RS-1 auto-extract budget (item-cap + spend-cap + wallet pre-check + rate-limit done) · RS-2 recall top_k≤5 (verify) · RS-3 beachhead agent-builder→team · RS-4 "MCP trước UI sau"/"semantic facts first" · RS-5 docs-sync bắt buộc · RS-6 right-to-delete + self-host/cloud split · RS-7 eval-gated launch + chốt số SM · RS-8 data export · RS-9 "project memory"=`ResearchThread`? · RS-10 cost/turn beta trước pricing · **RS-11 legal/ToS + retention policy trước GA cloud (PRFAQ)** · **RS-12 encryption-at-rest + key management cho cloud (PRFAQ)** · **RS-13 self-host onboarding <10 phút / aha recall (PRFAQ)**.

### UX Design Requirements
Các UX contract dưới đây đã được lưu trữ tại `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/` dưới dạng behavior contract (không layout/màu). UX chuẩn hiện tại là `_bmad-output/planning-artifacts/ux-designs/ux-Nowing-2026-08-15/` (`DESIGN.md` + `EXPERIENCE.md`); các đường dẫn cũ chỉ còn giá trị tham chiếu lịch sử.
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-async-deep-research.md` — chặn story 9.3 (NFR-9 State A)
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-admin-global-model-config.md` — chặn story 8.11 (FR-41)
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-chat-benchmark.md` — chặn stories 4.8a–4.8g (FR-42, NFR-10)
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-usage-dashboard.md` — chặn story 8.12, bổ sung story 8.3 (FR-31, NFR-7)
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-sync-offline-indicator.md` — chặn stories 9.1a, 9.3 (FR-38, NFR-9)
- `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-first-run-onboarding.md` — chặn story 3.13 (FR-40)

Các story có UI vẫn cần UX spec riêng trước khi build UI chi tiết. UX chuẩn (2026-08-15) là nguồn thiết kế cho mọi tính năng mới.

#### UX Design Requirements — PRFAQ (Memory Layer)

*Nguồn:* `_bmad-output/planning-artifacts/prfaq-Nowing.md`.

**UX-DR-PRFAQ-1: Memory browser / research timeline (post-MVP)**
- Analyst dùng web UI cần xem danh sách memory theo research thread, filter theo source type / confidence / time, và click-to-source citation.
- *Priority:* post-MVP; agent/MCP là beachhead trước (PRFAQ Q9/IQ7).

**UX-DR-PRFAQ-2: Self-host onboarding flow**
- Landing page + README phải dẫn dev qua `docker compose up`, chọn local vs remote LLM/embedding, kết nối MCP client trong ≤10 phút.
- *Priority:* fast-follow cho OSS motion (PRFAQ Q6/IQ6).

**UX-DR-PRFAQ-3: Memory correction / version history**
- UI cho phép user/agent flag memory sai, update fact, xem version history và relations bị ảnh hưởng.
- *Priority:* fast-follow sau 4 MCP tools (PRFAQ Q1/Q8).

**UX-DR-PRFAQ-4: Cost control / per-workspace auto-extract budget**
- Dashboard hiển thị chi phí extract + embedding + recall per turn, cấu hình ngân sách và toggle auto-extract.
- *Priority:* fast-follow (PRFAQ Q7/IQ5).

**UX-DR-PRFAQ-5: SaaS Admin Operations Console (post-MVP / Epic 29)**
- Admin console `/admin/saas` hiển thị workspace directory với plan/tier, quota usage, health score, search, filter, bulk action bar; consistent với design system `/admin/*` hiện có.
- *Priority:* fast-follow cho SaaS positioning và analyst workspace (PRFAQ Q9 context, Epic 29).

**UX-DR-PRFAQ-6: Analyst Memory Browser / Research Timeline (post-MVP / Epic 29)**
- Analyst dùng web UI xem danh sách memory theo research thread, filter theo source type / confidence / time / workspace, click-to-source citation, flag/update fact, xem version history.
- *Priority:* fast-follow sau 4 MCP tools và Memory correction/version (PRFAQ Q9/IQ7, Epic 29).

#### UX Design Requirements — Epic 26 Mission Control & Two-Tier Phone Unlock Refinement

*Nguồn:* `_bmad-output/planning-artifacts/ux-spec-epic26-mission-control-phone-unlock-2026-08-20.md` (produced 2026-08-20 from browser-tested baseline of Story 26.5).

**UX-DR1: Mission Control header clarity**
- Title must be user-facing (`Trợ lý tìm lead`) instead of internal (`DSH Mission Control`).
- Subtitle must display the active mission query (e.g. `“20 công ty AI Agent tại TP.HCM”`) so users know what is running.
- Phase badge must map internal phase names (`terminal`, `crawl`, `extraction`) to Vietnamese labels (`Hoàn thành`, `Đang chạy`, `Đang trích xuất`, `Lỗi`).

**UX-DR2: Running-state affordance in progress bar**
- Progress bar must animate (`animate-stripes` or `animate-pulse`) when `status === 'running'`.
- Percentage label must remain visible and update smoothly.

**UX-DR3: Cost transparency in Mission Control**
- Token velocity cost must display both credits and dollar equivalent (e.g. `1.2 credits ≈ $0.0012`).
- When budget data is available, show a small budget progress bar (`Đã dùng 12% ngân sách tháng`).
- When running, show estimated remaining credits based on token velocity.

**UX-DR4: Deliverable download prominence and PII safety**
- Deliverable cards must use file-type icons (`FileSpreadsheet`, `FileText`, `FileImage`) and a primary `Tải xuống` button.
- Each card must show metadata (`3 nguồn · 3 khía cạnh · 6.5 KB`).
- PII badge must be amber, near the filename, with tooltip explaining data sensitivity.
- Successful download must trigger a Sonner toast (`Đã tải xuống {filename} ({size})`).
- Failed download must show an error toast with retry guidance.

**UX-DR5: Reasoning (CoT) progressive disclosure**
- The CoT section must expand the current subtask by default.
- Past subtasks remain collapsible.
- Each subtask card must show title, status badge, tokens used, cost, and reasoning content (line-clamp-3 with expand).

**UX-DR6: SmartUnlockPopover cost clarity and anti-accidental spend**
- Cost must display `1.5 credits ≈ $0.0015` (or VNĐ equivalent) before any action.
- `1-Click Fast Unlock` checkbox must default to unchecked and clearly state TTL (`15 phút`).
- Helper text must explain: `“Bỏ qua hộp thoại này trong 15 phút tới.”`
- Bulk unlock must always show the popover, display total cost, and disable fast unlock toggle.

**UX-DR7: Fast unlock session safety rules**
- Fast unlock session TTL must be `15 phút` (down from `30 phút`).
- Session must expire on: 15 min inactivity, leaving the leads view, or logout.
- When fast unlock is active, clicking a pill must show an inline spinner before the API call (no silent spend).
- After fast unlock, toast must show an undo action for `10s`.

**UX-DR8: PhoneUnlockPill state distinction and copy behavior**
- Locked pill must use neutral colors (`bg-slate-100`, dashed border, `Lock` icon).
- Unlocked pill must use emerald (`bg-emerald-500/10`, solid border, `Phone` icon).
- Disabled pill (DNC/invalid) must be muted with `Ban` icon and tooltip.
- Click unlocked pill must copy normalized phone number and show a brief `✓` state.
- Flip animation (`rotateX`, 150ms) must play on unlock/relock.

**UX-DR9: Undo / relock affordance**
- Single unlock undo toast must last `30s` with a `Hoàn tác` action.
- Fast unlock undo toast must last `10s`.
- Undo must call `relockContact`, flip pill back to masked, and refund credits.

**UX-DR10: Accessibility for phone unlock and Mission Control**
- Locked pill `aria-label` must state cost: `“Số điện thoại bị ẩn. Click để mở khóa với chi phí 1.5 credits.”`
- Unlocked pill `aria-label` must state phone and copy action.
- Popover must be a focus trap with `Enter/Space/Tab/Esc` keyboard navigation.
- Color contrast for emerald cost text must meet ≥ 4.5:1.
- Animation must respect `prefers-reduced-motion`.

**UX-DR11: Error states for unlock and download**
- Insufficient credits (402): replace popover content with `“Không đủ credits. Nạp thêm để tiếp tục.”` and a link/button to top-up.
- DNC / blocked (403): show `“Số điện thoại bị chặn bởi DNC. Không thể mở khóa.”`
- Missing research thread (404): return clear `“Research thread not found”` error without implicit creation.

**UX-DR12: Analytics instrumentation**
- `mission_control.impression` (phase, status, has_deliverable).
- `mission_control.deliverable.download` (filename, size, include_pii, mission_type).
- `phone_unlock.popover.open`, `phone_unlock.confirm`, `phone_unlock.fast.unlock`, `phone_unlock.undo`, `phone_unlock.error`.

#### UX Design Requirements — Epic 37 Revenue Engine & Mobile-First Outbound Experience

*Nguồn:* `_bmad-output/planning-artifacts/ux-spec-epic37-revenue-engine-mobile-responsive-2026-09-17.md` (produced 2026-09-17 by Sally).

**UX-DR-E37-1: Mobile VietQR Checkout Adaptor (The "Cannot Scan Own Screen" Fix)**
- Trên Desktop: Hiển thị mã QR to rõ (240px) ở trung tâm để quét bằng điện thoại.
- Trên Mobile (< 640px): Không bắt buộc người dùng quét QR trên màn hình đang cầm; tự động hiển thị bảng 3 nút sao chép 1-chạm (STK, Số tiền, Nội dung chuyển khoản duy nhất) + Nút CTA chính `[📲 Mở App Ngân Hàng]` hỗ trợ deep-link mở trực tiếp app Mobile Banking / MoMo / ZaloPay.
- Hiển thị countdown timer 10 phút, trạng thái loading xoay tự động chuyển tick xanh `Thanh toán thành công!` trong 3–5 giây khi nhận webhook Napas.

**UX-DR-E37-2: Zalo Co-pilot Floating Pill & Collapsible Context Drawer**
- Trạng thái nghỉ: Hiển thị dạng viên thuốc tròn nhỏ ($36 \times 36$px) màu xanh bạc hà Nowing (`bg-emerald-500`) ghim ở góc trên bên phải khung nhập liệu `chat.zalo.me` (`bottom: 80px, right: 24px`), không chiếm diện tích chat ngang của Zalo.
- Khi click/hover: Trượt ra Flyout Drawer (320px) hiển thị tên khách hàng, chức vụ, badge tín hiệu mua hàng (`🔥 Hiring 5 Sales`), và 2 tab kịch bản mở đầu (`[Ngắn gọn]` / `[Kèm link Pitch]`).
- Zero-Occlusion: Bấm `[Chèn vào chat]` thì văn bản được populate vào ô chat của Zalo và Drawer tự động thu gọn về Pill sau 150ms để nhường tầm nhìn cho sales rep kiểm tra lại trước khi gửi.
- DNC Warning Guard: Nếu số điện thoại thuộc danh sách DNC, card hiển thị viền đỏ cảnh báo `⚠️ Thuộc danh sách DNC (NĐ 91/2020)` và khóa nút chèn tin nhắn.

**UX-DR-E37-3: Mobile-First Mini-Pitch Portal (The 3-Second Trust Hook)**
- Trang `pitch.nowing.ai/[workspace]/[lead]` tải dưới 100ms trên mạng di động 4G (Single Multi-Tenant SSR, Cloudflare edge cache).
- 3 giây đầu hiển thị Dual-Branding: Logo khách hàng đặt cạnh Logo sender với tag `🔒 Báo cáo nội bộ dành riêng cho [Tên Công Ty]`.
- Executive Card Stack 30 giây: 3 thẻ card xếp dọc tóm tắt Thực trạng (đỏ) - Khoảng trống (vàng) - Giải pháp (xanh).
- Interactive ROI Calculator: Thanh trượt chọn quy mô sales team có vùng bắt chạm $\ge 48 \times 48$px, số nhảy real-time không xung đột với thao tác cuộn trang (scroll gesture).
- Inline Meeting Booking Accordion: Bấm CTA mở rộng 3 khung giờ trống trực tiếp trên trang (chiều cao nút 52px), không dùng modal popup che màn hình điện thoại. Link Opt-out / Xóa dữ liệu (Nghị định 13) ở chân trang.

**UX-DR-E37-4: 1-Tap Native Zalo Deep-Link on Telegram Push**
- Bot Telegram gửi alert cho Sales Rep khi prospect đang đọc Mini-Pitch kèm thời gian đọc và section đang dừng.
- Nút CTA trong tin nhắn Telegram gọi universal deep-link `zalo.me/{phone}`, tự động kích hoạt hệ điều hành iOS/Android mở thẳng ứng dụng Zalo native và nhảy vào cuộc hội thoại với khách hàng trong 1 lần chạm.
- Cooldown rule: Tối đa 1 tin nhắn Telegram push trong 30 phút cho cùng 1 lead ID để tránh bão thông báo (Notification Fatigue).

**UX-DR-E37-5: Responsive Pricing Grid & Priority Ordering on Mobile**
- Trên Desktop ($\ge 1024$px): 3 cột ngang Starter (990k) | **Professional (2.490k - Highlight)** | Business (5.990k).
- Trên Mobile (< 768px): Xếp chồng 1 cột, trong đó **thẻ Professional tự động đảo lên vị trí đầu tiên (Order-1)** kèm badge `ĐƯỢC CHỌN NHIỀU NHẤT`.
- Thanh trượt quy đổi tín dụng (Interactive Credit Calculator): Mô phỏng trực quan giá trị thật (ví dụ: *"3.500 credits = Mở khóa 350 số điện thoại đã xác minh Zalo"*).
- Trust Seal: Banner khiên bảo vệ xanh ngọc cam kết hoàn 100% credit nếu số điện thoại không có Zalo hoặc không liên lạc được.

**UX-DR-E37-6: Nowing Split Canvas Mobile Adaptive Tab Bar**
- Trên màn hình nhỏ (< 768px), `NowingSplitCanvas` chuyển từ chia đôi cột sang thanh điều hướng 2 tab ở đáy màn hình: `[💬 Trợ Lý Chat]` và `[📋 Bảng Lead & Radar]`.
- Khi có lead mới từ Radar (Story 37.1), tab Bảng Lead hiển thị chấm đỏ notification `🔴` kèm số lượng lead mới. Hỗ trợ vuốt ngang (swipe gesture) để chuyển tab mượt mà.

**UX-DR-E37-7: Touch Target & Ergonomics Acceptance Criteria**
- Toàn bộ các interactive elements (buttons, slider thumbs, links, tabs) trên mobile viewports đạt kích thước tối thiểu $44 \times 44$px (chuẩn Apple HIG).
- Tuân thủ `env(safe-area-inset-bottom)` trên iPhone để thanh CTA không bị che bởi Home bar.
- Typography tương phản cao $\ge 4.5:1$ (WCAG AA), font size tối thiểu 15px cho body text trên di động. Zero layout shift (CLS < 0.05) với skeleton loader khớp wireframe.


### FR Coverage Map
- FR-1/2/3/4/10 → **E1** [DONE] · FR-6/7/8 → **E2** [DONE] · **FR-6 mở rộng → E10.1** [DONE] (batdongsan scraper) · FR-9/11/12/13 → **E3** [DONE] · **FR-14/15/16/17/42 → E4** [DONE] (4.8a–4.8g chat benchmark & regression gate) · FR-21/22/23 → **E5** [DONE] · FR-19/20 → **E6** [DONE] · FR-25/26/27/28/29 → **E7** [DONE] · FR-30 → **E8** [DONE] · **FR-41 → E8.11** [DONE]
- **FR-6/7/8 + FR-8.1 → E2** [DONE] · FR-8.1 = **E2.10** Exa MCP Search Connector `[DONE 2026-08-05]`
- **FR-24/37/38/39 + NFR-9 → E9** (mới 2026-07-25; tách story theo readiness Q-3/Q-4): FR-38 → **E9.1a** [DONE, P0] · FR-24 → **E9.1b** [DONE, P0] · FR-37 → **E9.2** [DONE, P0, parser `done.usage.costDollars` + `done.usage.estimated` + `done.resolvedMode` + canonical golden fixtures + fallback 60k micros; cost thực tế ChainLens 2026-08-02: research speed $0.0353 / balanced $0.0482 / quality $0.0671] · NFR-9 → **E9.3** [DONE] · OQ-6/AR-10 (phần Nowing↔engine) → **E9.4** [DONE, P1] · D5-Phase2 → **E9.5** [deferred] · **FR-39 → E9.6** (provenance + re-validation) [DONE]
- FR-32 → E3 (3.8 done; quality→3.9, dedupe→3.11) · FR-33 → E4 (4.6 done) · FR-34 → E3/E4 (done)
- FR-36 → **E3.10** [RESOLVED 2026-07-25] · FR-18 → **E6.4** [DONE] · FR-31/NFR-7 → **E8.3** [DONE] · FR-35 → **E6.5** [DONE — cải chính 2026-07-25]
- **FR-49/50/51/52 → E14/E15/E16/E17** `[BACKLOG]` (re-scoped 2026-08-08 — feed `chainlens-research`; governed by `AD-34`, `AD-35`)
- **FR-56/57 + NFR-MULTI-1 → E18** `[IN PROGRESS]` (public agent-chat endpoints, `AgentConfig` registry, `client_id` tenancy, cost traceability)
- **FR-58/59/60/61/62 → E20** `[DONE]` (scraper feed to `chainlens-research`, gap-fill trigger, `NowingPrivateProvider`, service-to-service auth + cost allocation, canonical `Chunk` schema)
- NFR-8 → **E3.9** [DONE — baseline ratified 2026-08-04] · NFR-6 → **E3.6** [DONE] · NFR-10 → **E4** [DONE — 4.8b/4.8e/4.8f/4.8g] · OQ-3/AR-4 → **E3.7** [DONE for document retention; PARTIAL for memory retention] · OQ-4 → **E2.5** [DONE] · **OQ-5 → E6.4 [DONE]** *(2026-07-25: `6-4` = done; 4 action type `write_back_notion/slack/linear/jira` đã có ⇒ câu hỏi "action type riêng vs `agent_task`" **code đã trả lời: action type riêng**)* · OQ-6/AR-10 → **E8.10 + E9.4** [DONE] · **OQ-7 (5 câu hỏi từ ChainLens `42-3`, ADOPTED 2026-08-05) → E9.1b/E9.2/E9.3** [DONE] · FR-5 → [REMOVED]
- **Mới 2026-07-25 (readiness Nhóm 3 — trước đây KHÔNG có FR lẫn epic):** **FR-40** (first-run value: research run sinh memory; M1; brief §9 H-4) → **E3.13** [DONE, HIGH] · **NFR-1b/1c/1d** (bound cho memory injection + recall + auto-extract; `AD-18`) → **E3.14** [DONE, đi kèm E3.13]
  - ⚠️ **NFR-1 trước đây KHÔNG map sang epic nào** (readiness C-1) và không phủ memory (P-5). Nay: **NFR-1a** (CRUD/scraper) = nền tảng, không cần story riêng · **NFR-1b/1c/1d → E3.14**.
  - ⚠️ **Ràng buộc thứ tự mới:** **E3.14 nên chạy trước khi chốt số SM-10 của E3.9** (`AD-18` rule 6) — baseline recall quality đo trên lượng inject phụ thuộc N thì không tái lập được.
- AR-1/AR-3/AR-8 → E3.9/3.11 · AR-2/AR-7 → E3.10 · AR-9 → E3.12 · AR-5 → E8.9 · AR-6 → E8.8/8.7 · RS-5→E8.10 · RS-6/8→E3.7 · RS-7→E3.9 · RS-10→E8.9
- **NG-1/NG-2/NG-3 (§2.4 PRD Non-Goals)** → không map sang epic nào; là ràng buộc chặn phạm vi. Owned index = `AD-DEFER-7`.
- **Defer có chủ đích:** OQ-1 (MCP marketplace), OQ-2 (agent-tool default toggle) → backlog.
- **OQ-8 HR/Recruitment Vertical in Vietnam** → **E12 P0** (ToS, legal classification, anti-bot, salary hidden, willingness-to-pay, PII).
- **SM-12 HR pilot metrics** → **E12 P0** (workspace active, aggregate queries, listings indexed, dedupe, confidence, PII coverage).
- **AR-11 HR anti-bot validation** → **E12.2 P0** (TopCV Cloudflare bypass/residential proxy feasibility).
- **Mới 2026-08-10 (Market Research → Lead Intelligence) — đã hoàn thành 2026-08-16:** FR-63 (Intent Signals) → **E26.1** `[DONE]` · FR-64 (Lead Scoring) → **E26.2** `[DONE]` · FR-65 (Contact Enrichment / Phone Waterfall) → **E23.2** `[DONE]` · FR-66 (Outbound Automation) → **E23.3** `[DONE]` · FR-67 (CRM Integration) → **E24.3** `[DONE]` · FR-68 (Zalo Integration) → **E24.7** `[backlog]` · FR-69 (Outcome Pricing) → **E23.4** `[DONE]` · FR-80 (Reverse-ICP) → **E26.x** `[DONE]` · FR-81/82/83 (Actionable dispatches / Viral copilot / Social) → **E24.6 / E23.x** · FR-84 (DNC) → **E25.x** · FR-85 (Lead Orchestration) → **E26.x** `[ready-for-dev]` · FR-86 (Split Canvas) → **E25 / E27** · FR-87 (Landing page) → **E25 / E27** · FR-88 (Affiliate) → **E25.x** · FR-91 (VietQR) → **E25.x`. **Epic 21 là umbrella tracking; Epic con E23–E26/E25 nhận việc.**
- **Mới 2026-08-29 (Customer Location Profile & Pre-Flight Lead Plan):** FR-69.2 (Location Profile) → **E26.25** `[ready-for-dev]` · FR-69.3 (Location-Aware Adapter Routing) → **E26.26** `[ready-for-dev]` · FR-69.4 (Pre-Flight Plan Summary) → **E26.27** `[ready-for-dev]` · FR-69.5 (Source Coverage in Right-Canvas) → **E26.28** `[ready-for-dev]` · FR-69.6 (Smoke Test Feedback Loop) → **E26.29** `[ready-for-dev]`. **Đã remap từ Story 21.25–21.29 sang E26.25–E26.29 (Autonomous Lead Missions)._

## Epic List

> **📋 Language convention (readiness audit 2026-08-08):** Epic descriptions and context notes may use Vietnamese (project context). Acceptance Criteria (ACs) MUST use English with Given/When/Then format for testability and automated test conversion. Story titles use English. This is a documentation standard — existing mixed-language content is accepted as brownfield.

> **⚠️ RECONCILED 2026-07-24 với `implementation-artifacts/sprint-status.yaml` (nguồn chân lý tiến độ):** một sprint đã chạy — **E1,2,5,7 = done; E3/E4/E6/E8 gần done**. Nhiều story dưới đây gắn `[GAP]` ở phiên planning này THỰC RA ĐÃ DONE (2.5, 3.6, 3.7, 6.4, 8.3, 3.11 dedupe, 3.12 security, 8.4a kill-switch, 8.5 obs) — đã retag `[DONE]`.
> **Việc CÒN LẠI thật sự:**
> - Từ sprint cũ: ~~4-6~~ research-continuity (done) · ~~6-5~~ memory-driven-automations (done) — cả hai đã verify code.
> - **Đã đóng 2026-08-01:** 3.9 memory recall eval-gate (baseline ratified 2026-08-04) · 3.10 legacy data-loss recovery · 8.7 auto-extract spend/budget cap · 8.8 kill-switch · 8.9 observability.
> **✅ Cập nhật 2026-08-01 (ops):** memory (mig 177–179) **CHƯA lên production** (prod=`alembic 174`; 175–179 ở branch `develop`). ⇒ Các gap memory là **cổng TRƯỚC KHI merge memory lên prod**, KHÔNG phải sự cố prod đang chạy. 3.10a **done** (không mất dữ liệu) · 3.10b **done** (guard + backfill command + 5 test; deploy-order `mig177→backfill→mig178`) ⇒ **FR-36 RESOLVED**. **3.9** eval-gate (**`done`** — baseline ratified 2026-08-04) · **8.7** spend-cap (**`done`** — 59 tests passed; cổng trước khi bật auto-extract trên prod). *(auto-extract KHÔNG đang bleed trên prod vì 179 chưa deploy.)*
>
> **🆕 2026-07-25 — Epic 9 *(Deep Research đáng tin cậy — không vỡ, không treo, tính phí đúng)*:** SCP `sprint-change-proposal-2026-07-25-chainlens-engine-boundary.md` (✅ ADOPTED). **FR-24 rời E2 → E9.** Các việc P0/P1, đều là lỗi thương mại/kiến trúc đang chạy trong production path chứ không phải tính năng mới: **9.1a** degradation + self-host độc lập (P0, **chặn public repo**) · **9.1b** contract regression guard (P0, không chặn) · **9.2** cost metering thật — **DONE**: parser `done.usage.costDollars` + fallback 60k micros (~$0.06), cost thực tế ChainLens 2026-08-02: research speed $0.0353 / balanced $0.0482 / quality $0.0671 (P0) · **9.3** latency budget State A/B + mode default `quality`→`balanced` (P1) · **9.4** docs (P1) · **9.6a/9.6b** provenance + re-validate. **Gate:** pricing có thể bắt đầu định hình dựa trên số thật, vẫn giữ margin 1.5–2.5× cho full-pipeline cost aggregation.

### Epic 1: Identity, Auth & Workspace RBAC
Đăng ký/đăng nhập/OAuth/PAT + workspace RBAC Owner/Editor/Viewer. **FRs:** FR-1,2,3,4,10.
> **Brownfield note (readiness audit 2026-08-08):** Implemented prior to epic breakdown. No individual story files — functionality verified through code review and production usage.

### Epic 2: Connectors
Built-in scrapers + OAuth connectors + external MCP connectors; connectors là memory ingestion source. **FRs:** FR-6,7,8. **All 6 stories done:** 2.5 MCP toggle, 2.6 Indeed, 2.7 Walmart, 2.8 Amazon EU, 2.9 input validation, 2.10 Exa MCP (with citation ACs).
> **⚠️ 2026-07-25: FR-24 (ChainLens) đã rời Epic 2 → Epic 9.** ChainLens không phải connector. Story `2-4-chainlens-research-mcp-tool` giữ `done` làm lịch sử — nó đã ship tool thật; việc còn lại thuộc Epic 9.

### Epic 3: Knowledge Base + Long-Term Memory
KB + long-term research memory. **FRs:** FR-9,11,12,13,32,33,34, **FR-40** *(mới)*, **NFR-1b/1c/1d** *(mới)*, **FR-99** *(mới 2026-08-21 — recall precision/noise gate từ PRFAQ)*. **Story 3.18 (FR-99)** là backlog thuộc Epic 3; thuật toán gate được triển khai trong `nowing_evals`, gán về Epic 3 vì đây là memory recall gate. **Open:** 3.15 run citations `[ready-for-dev]`, 3.16 OKF export `[ready-for-dev]`, 3.17 memory injection perf gate `[ready-for-dev]`, 3.18 recall precision gate `[backlog]`.
> **🆕 2026-07-25 (readiness Nhóm 3):** hai story mới, cả hai đều là **gap trước đây không có FR lẫn epic**. **3.13** — `MemoryExtractionService` chỉ có `extract_from_turn` và workspace mới không seed gì ⇒ `nowing_recall` session đầu **rỗng theo cấu trúc**, **M1 (first-run value ≤15 phút) không tồn tại**. **3.14** — `MemoryInjectionMiddleware` **chặn mọi lượt chat** với `SELECT` không LIMIT, bỏ qua cả HNSW + GIN index đã có sẵn ⇒ chi phí mỗi lượt tăng tuyến tính theo mức dùng. **3.14 nên chạy trước khi chốt số SM-10 của 3.9.**

### Epic 4: Chat & Agents
Multi-agent runtime + memory tools + research continuity. **FRs:** FR-14,15,16,17 (+4.5, 4.6). **Open:** 4.7 pointer-based tabs `[ready-for-dev]`, 4.8d chat quality LLM-as-judge `[ready-for-dev]`.

### Epic 5: Deliverables
Report/podcast/video/image. **FRs:** FR-21,22,23.
> **Brownfield note (readiness audit 2026-08-08):** Implemented prior to epic breakdown. No individual story files — functionality verified through code review and production usage.

### Epic 6: Automations
Schedule/event/**memory_change** trigger + `agent_task`/`continue_research`/**write_back_notion|slack|linear|jira** action. **FRs:** FR-19, FR-20, **FR-18**, **FR-35**. **Open:** 6.6/6.7/6.9 (playbook reuse + schema-driven UI + workspace vertical & library) — **gated sau pilot BĐS; không có forward dependency kỹ thuật**.
> **⚠️ Cải chính 2026-07-25:** header trước ghi *"DONE (2 gap)"* với 6.4 `[GAP]` và 6.5 `[GAP, post-MVP]` — **cả hai đều đã DONE** (verify code; xem Story 6.4/6.5).
> **➕ Bổ sung 2026-08-05 (pivot bdsai):** core automation đã đủ, nhưng thiếu **lớp playbook** — user hiện phải mô tả lại `intent` mỗi lần, không dùng được cho nghiệp vụ vertical lặp lại.
> **⚠️ Cải chính kiến trúc 2026-08-05 (architect review — Winston).** Bản đầu của 6.6 ghi *"thêm parameterization"* — **SAI**: `AutomationDefinition.inputs` + `Inputs.schema_` (JSON Schema 2020-12) + `PlanStep.params` render-at-execute + Jinja sandboxed `{run, inputs, steps}` **đã tồn tại** ⇒ automation vốn đã là template có tham số. 6.6 đổi thành **"expose cơ chế đã có"** (phạm vi nhỏ hơn nhiều), **cấm thêm lớp params thứ hai**. Thêm **6.9 (workspace `vertical` + playbook library)** vì khái niệm `vertical` chưa tồn tại và cần có để library lọc theo ngành. Bổ sung vào 6.7: **`x-ui` hints** (giữ một renderer, vẫn bản địa hoá được) và **validate output LLM bằng schema** trước khi lưu.
> **ADR cần chốt:** *tool = code (subagent builtin) · nghiệp vụ = data (playbook definition)* — hiện có hai đường mở rộng song song (`registry.py` import tĩnh vs automation JSON); không chốt sẽ dẫn tới nghiệp vụ nửa code nửa data.
> Cả ba story **KHÔNG build trước pilot 2 tuần**.

### Epic 7: Multi-surface Clients
Web/desktop/extension/Obsidian/MCP. **FRs:** FR-25,26,27,28,29. **Open:** 7.4 dedicated connectors layout `[ready-for-dev]`.

### Epic 8: Người dùng thấy và kiểm soát được chi phí
Token tracking, ví credit, dashboard usage, guardrail chi phí, docs/vision sync, admin UI cho global LLM model config, workspace limits, và PostHog analytics. **FRs:** FR-30, FR-31, **FR-41** *(mới)*. 8.10, 8.11, 8.12, 8.13 **done**. **Open:** 8.14 Usage & Credit Dashboard v2 — per-turn cost + auto-extract budget toggle `[ready-for-dev]` *(mới 2026-08-21 từ PRFAQ, UX-DR-PRFAQ-4; re-scope 2026-08-23 là follow-up của Story 8.3)*.
> **⚠️ Đổi tên + đánh lại số hiệu 2026-07-25 (readiness Q-7 + C-C).** Tên trước *"Platform Operations (Billing/Usage/Token)"* là framing ops. **Và quan trọng hơn — số hiệu story đã bị xung đột với `sprint-status.yaml`:** `8.4a`/`8.5`/`8.6` trong tài liệu này nghĩa **khác** `8-4`/`8-5`/`8-6` trong sprint-status (observability-logging / security-permissions / multi-tenant-isolation). Đã đánh lại theo số **chưa dùng**: `8.4a → 8.8` · `8.5 → 8.9` · `8.6 → 8.10`. Từ giờ số hiệu ở hai tài liệu khớp 1-1.

### Epic 9: Deep Research đáng tin cậy
Người dùng research sâu được mà **không vỡ** khi engine chết (9.1a), **không treo** cả chat turn khi engine chậm (9.3, State A mặc định), và **trả đúng tiền** cho thứ mình dùng (9.2). **FRs:** FR-38 [DONE,P0], FR-24 [DONE,P0], FR-37 [DONE,P0, parser `done.usage.costDollars` + `done.usage.estimated` + `done.resolvedMode` (top-level canonical) + `promptTokens`/`completionTokens`/`totalTokens`/`model` + canonical golden fixtures + fallback 60k micros ≈ $0.06; cost thực tế ChainLens 2026-08-02: research speed $0.0353 / balanced $0.0482 / quality $0.0671], FR-39 [DONE — 9.6 provenance + re-validation], NFR-9 [DONE — State A async deliverable default; sync chat-mode chỉ cho `speed`/`balanced`; `quality`/`deep` async-only; State B mở khi ChainLens 34.1 full-pipeline cost + Nowing e2e p95 `balanced` ≤ 30s]. **Deferred / Post-MVP:** **9.5** metered self-host endpoint (chưa phê duyệt). **Governed by:** `AD-15` · `AD-16` (license — cho 9.4) · **`AD-11.1`** (provenance recipe — cho 9.6) · **`AD-17`** (async door — cho 9.3) · **`AD-19`** (trang khó: anti-bot ở Nowing, engine không gọi ngược inline, escalation async — cho 9.1a/9.3) · **`AD-20`** (screenshot-as-evidence, không adopt visual-RAG stack) · AD-7, AD-8 amended.
> **✅ Cập nhật 2026-08-05:** 9.1a, 9.1b, 9.2, 9.3, 9.4, 9.6 **done**. 9.5 **deferred**.
>
> **🆕 2026-08-03 — Epic 10: Connector & Scraper Expansion** (Vietnam BĐS + broader scraper port). **Open:** 10.1 batdongsan `[done]`, 10.2 chotot `[done]`, 10.3 muaban `[done]`, 10.4 cross-source aggregator `[done]`.
> **⚠️ Đổi tên 2026-07-25 (readiness Q-1).** Tên trước — *"Deep-Research Engine Integration (ChainLens)"* — là **technical epic**: nó mô tả hạ tầng, không mô tả điều user làm được. Ba mệnh đề trong tên mới map thẳng vào ba story P0/P1.
>
> **🆕 2026-08-03 — Epic 11: Telegram Automation & Bot** (notification, write-back, inline keyboard, commands). **Open:** 11.1 notification foundation `[done]`, 11.2 write-back & builder `[done]`, 11.3 interactive bot & commands `[done]`.

### Epic 10: Connector & Scraper Expansion
Vietnam BĐS (batdongsan, chotot, muaban) + PostGIS spatial land zoning (`ONT`/`ODT`/`DGT`/`CX`). **Open:** 10.6–10.8.

### Epic 11: Telegram Automation & Bot
Notification, write-back, builder UI, inline keyboard, commands. **FRs:** FR-20 variants. **All done.**

### Epic 12: HR/Recruitment Vertical
VietnamWorks, TopCV, ITviec, Indeed, LinkedIn Public Guest API (`seeMoreJobPostings`); job listing normalization/dedup/PII/ingest; saved searches + job market alerts. **Done:** 12.1–12.5, 12.4a–e (code merged; FR-43–47 marked `DONE` here, PRD status to be ratified in next `bmad-prd` pass). **Open:** 12.6, 12.9, 12.10.

### Epic 13: Canonical Entity Storage & Multi-Domain Indexing
Canonical index moved to `chainlens-research`; Nowing scrapers feed via `POST /v1/ingest/scraper`.

### Epic 14: News Aggregation
RSS feed integration, entity enrichment. **FR-49 re-scoped 2026-08-08:** Nowing feed/crawl infrastructure is done, but Nowing does not keep a local news index. News alerts/digest merged into Epic 6.11/6.12. **Done:** 14.1, 14.2a; **Blocked/Backlog:** 14.2b.

### Epic 15: Financial Data
CafeF / Vietstock data. **FR-50 re-scoped 2026-08-08:** Nowing feed/crawl infrastructure is done, but Nowing does not keep a local financial index. Stock price alerts/financial trend merged into Epic 6.11/6.12. **Done:** 15.1, 15.1b, 15.2.

### Epic 16: Company Directory & Public Procurement
masothue.com company data, official business registry, national public procurement tenders. **FR-51 re-scoped 2026-08-08:** Nowing feed/crawl partially done (16.1, 16.5), but Nowing does not keep a local company index. Company alerts/timeline merged into Epic 6.11/6.12. **Done:** 16.1, 16.5; **Backlog:** 16.2.

### Epic 17: E-commerce Intelligence
Lazada / Shopee / TikTok Shop product data. **FR-52 re-scoped 2026-08-08:** Nowing feed/crawl partially done (17.2), 17.1 and 17.5 blocked-by-external Medirus. Nowing does not keep a local product index. Price-drop alerts/competitor tracking merged into Epic 6.11. **Done:** 17.2; **Backlog/Blocked:** 17.1, 17.5. Governed by `architecture-shopee-ecommerce-2026-08-15`.

### Epic 18: Vertical Client Platform
Public agent-chat endpoints, AgentConfig registry, client_id tenancy, cost traceability, rate limiting + RLS. **FR-56/57 [DONE] in PRD 2026-08-24.** **Done:** 18.1–18.8.

### Epic 20: Nowing Ecosystem Integration
`NowingIngestService` + `to_chunks()`, gap-fill caller, `NowingPrivateProvider`, service-to-service auth. **Open:** none.

### Epic 21: Lead Gen Intelligence
Umbrella / tracking epic cho hệ sinh thái săn lead: Lead Capture & Enrichment (E23), Multi-Channel Outreach & CRM (E24), Platform Admin & Multi-Tenant (E25), Autonomous Lead Missions / DSH (E26), SaaS Operations & Admin Analytics (E29). Chi tiết triển khai đã chuyển sang các epic con. **FRs:** FR-63–69, FR-80–88, FR-91. **Dependencies:** E10, E12, E22. _Tách 2026-08-29: epic con E23–E26/E29 nhận stories từ Epic 21 nguyên bản. Customer Location Profile & Pre-Flight Lead Plan stories (21.25–21.29 từ main) đã remap E26.25–E26.29._

### Epic 22: Telegram Scraper & Channel Ingestion Engine
Public channel web preview, MTProto Userbot session pool, distributed mutex lock, FloodWait cooldown state machine, regex entity extractor, S3 media chunk streaming, realtime stream daemon, Alert Engine trigger, AI Agent tools. **Stories:** 22.1–22.3. Governed by `architecture-telegram-scraper-2026-08-15`.

### Epic 28: Self-Host Trust, Data Portability & Cloud GA Legal Readiness
Người dùng self-host và cloud có thể tin tưởng Nowing với research memory dài hạn: dữ liệu có thể xuất, được mã hóa, quản lý bởi policy rõ ràng, và self-host chạy trong <10 phút. **FRs:** FR-95 (Data export & portability), FR-96 (Encryption-at-rest & key management), FR-97 (ToS/legal review + retention), FR-98 (Self-host OSS onboarding <10 min), **FR-99** (recall precision/noise gate — GA launch gate). **ARs:** AR-11, AR-12, AR-13, AR-14, AR-15. **UX-DRs:** UX-DR-PRFAQ-2 (self-host onboarding), UX-DR-PRFAQ-4 (cost control dashboard). **Stories:** 28.1–28.6 (28.6 = recall precision ratification, FR-99). **Dependencies:** Epic 1 (auth), Epic 3 (memory schema), Epic 8 (billing/cost). Post-MVP UX-DR-PRFAQ-1/3 (memory browser/correction) thuộc Epic 3.

### Epic 36: Medirus Unified Connection Contract (Nowing-side)
Contract kết nối nowing↔Medirus: MCP client loop-scoped, x_crawl_post fallback, error map tập trung, single-writer stream, dynamic action discovery. **FRs:** FR-XC1..XC6 (spec-medirus-connection CAP-1..6). **Governed by** `architecture-Nowing-2026-09-13` (AD-1..10). **Medirus-side** giao qua MEDIRUS-REQUIREMENTS-2026-09-13.md. **Stories:** 36.1–36.6. **Dependencies:** Epic 21 (lead-gen), Epic 35 (stream consumer), Medirus-side REQ-X1..X4.

### Epic 29: SaaS Operations, Advanced Admin Governance & Analyst Workspace
Nowing nâng cấp từ single-tenant ops lên SaaS operations console: superadmin quản lý workspace/tenant, subscription tier/quota, bulk operations, audit; owner/admin/analyst có dashboard health/adoption và memory browser/research timeline. **FRs:** FR-100 (Custom workspace roles & permissions builder), FR-101 (Workspace health & adoption analytics dashboard), FR-102 (Tenant subscription tier & quota management), FR-103 (Admin bulk operations console), FR-104 (Memory browser & research timeline for analyst). **ARs:** AR-17, AR-18. **UX-DRs:** UX-DR-PRFAQ-5 (SaaS admin operations console), UX-DR-PRFAQ-6 (analyst memory browser / research timeline). **Stories:** 29.1–29.6. **Dependencies:** Epic 1 (auth/RBAC), Epic 3 (memory schema/provenance), Epic 8 (billing/cost/wallet), Epic 25 (admin platform operations baseline), Epic 28 (retention/right-to-delete cho 29.6).

---

## Epic 2: Connectors
### Story 2.5: Per-Workspace MCP Tool Enable/Disable Toggle
As a workspace owner,
I want to enable/disable từng MCP tool theo workspace,
So that tôi kiểm soát agent được dùng tool nào (vd tắt `nowing_reddit_scrape`).

**Acceptance Criteria:**
**Given** owner mở workspace MCP settings, **When** tắt một tool, **Then** `tools/list` của MCP server lọc bỏ tool đó cho workspace này (server-side), workspace khác không đổi.
**And** selfcheck `EXPECTED_TOOLS` (AR-8) phải toggle-aware — không fail khi tool bị ẩn hợp lệ.
_OQ-4 · AD-DEFER-3._

### Story 2.6: Indeed Jobs Scraper
As a recruiter or market researcher,
I want to scrape job listings and job details from Indeed,
So that I can track hiring trends, competitor headcount, and job market signals in my workspace.

**Acceptance Criteria:**
**Given** a search query (title, location, radius, sort), **When** I call the Indeed scraper, **Then** it returns paginated job cards with title, company, location, salary, summary, and posting date.
**Given** a job detail URL (`/viewjob`), **When** I scrape it, **Then** it returns full job description, requirements, benefits, and apply link.
**And** blocked/paginated pages fail gracefully with a typed `block_type`; **And** billing is metered per `INDEED_JOB` unit.

**Kỹ thuật:** tái dùng pattern scraper hiện có (URL resolver, warmed browser, parse, billing unit). Tạo `indeed.scrape` capability với REST + agent subagent + MCP tool.
_FR-6 · upstream PR #1605._

### Story 2.7: Walmart Product + Reviews Scraper
As an e-commerce analyst,
I want to scrape Walmart product listings and reviews,
So that I can monitor competitor pricing, ratings, and customer feedback.

**Acceptance Criteria:**
**Given** a product search or product page URL, **When** I call the Walmart scraper, **Then** it returns product title, price, rating, seller, availability, and review summary.
**Given** a product with reviews, **When** I request reviews, **Then** it returns paginated review text, rating, date, and verified status.
**And** the capability is exposed via REST, agent subagent (`walmart` specialist), and MCP tool.
**Given** the Walmart product page payload is missing `__NEXT_DATA__`, returns malformed JSON, or the requested product variant is out of stock, **When** the scraper parses the response, **Then** it returns `degraded=true` with `degradation_reason: parse_error` or `not_found` and does not crash.

**Kỹ thuật:** parse `__NEXT_DATA__`, rotate proxies on block, add `walmart.scrape` + `walmart.reviews` verbs, register billing units.
_FR-6 · upstream PR #1614._

### Story 2.8: Amazon EU Marketplaces
As a seller watching European markets,
I want the Amazon scraper to support EU marketplaces (`amazon.de`, `amazon.fr`, `amazon.co.uk`, etc.),
So that I can track prices and listings across regions.

**Acceptance Criteria:**
**Given** an Amazon product URL on an EU domain, **When** I scrape it, **Then** it returns localized product metadata, price, currency, and availability.
**And** URL validator accepts EU TLDs; **And** region/currency are exposed in output schema.
**Given** an Amazon EU product URL points to an unsupported TLD, returns a 404/403, or the page is blocked by a bot challenge, **When** the scraper runs, **Then** it rejects the invalid input or returns `degraded=true` with `degradation_reason` and does not retry indefinitely.
_FR-6 · upstream PR #1628._

### Story 2.9: Scraper API Input Validation & Error Handling
As an API consumer,
I want clear 422 validation errors and inline feedback when I submit invalid scrape URLs,
So that I can fix my request without guessing.

**Acceptance Criteria:**
**Given** an invalid or unsupported URL for any scraper, **When** I submit, **Then** the response returns structured field errors with the offending field and a human-readable hint.
**Given** the playground UI, **When** a validation error occurs, **Then** it surfaces inline and persists a toast.
**And** all scrapers (web, amazon, walmart, youtube, reddit, tiktok, google maps, indeed) reuse a shared URL validator and `HttpUrlStr` type.
_FR-6 · upstream PR #1623._

### Story 2.10: Exa MCP Search Connector
As a workspace user,
I want to connect the Exa AI MCP server as a first-class search connector,
So that the agent can answer questions with up-to-date web search and full-page fetch without human-in-the-loop approval.

**Acceptance Criteria:**
**Given** the workspace has no Exa connector, **When** an owner POSTs `/search-source-connectors` with `connector_type: "EXA_MCP_CONNECTOR"` and an optional `exa_api_key`, **Then** the backend persists a connector whose `config.server_config` points to `https://mcp.exa.ai/mcp` with `x-api-key` injected as a header, and `is_indexable` is forced to `false`.
**Given** the connector is saved, **When** the multi-agent chat loads tools, **Then** it discovers only `web_search_exa` and `web_fetch_exa` and treats them as `readonly` so no HITL prompt is shown.
**Given** a user asks a question in chat, **When** the agent calls `web_search_exa`, **Then** it receives clean, ready-to-use text from top web results.
**Given** a user provides a known URL, **When** the agent calls `web_fetch_exa`, **Then** it returns the page content as clean markdown.
**And** alembic migration `190_add_exa_mcp_connector.py` is applied to the database.
**And** the new connector type is wired into `CONNECTOR_TYPE_TO_CONNECTOR_AGENT_MAPS`, `SUBAGENT_TO_REQUIRED_CONNECTOR_MAP`, `_CONNECTOR_TYPE_TO_SEARCHABLE`, `BASE_NAME_FOR_TYPE`, and connector config validation.
**And** `ruff check` on changed files and `pytest tests/unit/agents/multi_agent_chat/test_mcp_discovery_migration.py` pass.
**Given** the Exa MCP server returns a 401/403, 429 rate-limit, or times out during `web_search_exa`/`web_fetch_exa`, **When** the tool is invoked, **Then** the capability returns `degraded=true` with `degradation_reason` and does not crash the chat turn.

**Kỹ thuật:** add `EXA_MCP_CONNECTOR` to `SearchSourceConnectorType`, `MCP_SERVICES`, connector agent/searchable maps, and validation; create route-level `server_config` builder from `exa_api_key`; reuse `mcp_discovery` subagent with curated `allowed_tools` / `readonly_tools`.

**Regression (post-Story 3.15):**
**Given** Story 3.15 finalizes the `WEB_RESULT` citation contract and `register_web_citations()` helper, **When** the Exa MCP `web_search_exa` and `web_fetch_exa` tools are invoked, **Then** their result URLs are registered as `WEB_RESULT` citations and render as `UrlCitation` chips in chat.
**Given** the 3.15 citation contract changes, **When** Exa MCP tool tests run, **Then** they pass without modification to the Exa connector logic (only citation registration call site may need updating).

_FR-8 · FR-8.1 · OQ-4._

> **🆕 Extend 2026-08-08 (SCP `sprint-change-proposal-2026-08-08.md`):** `web_search_exa`/`web_fetch_exa` là MCP tools return text trực tiếp — không qua `_capability_tool` hay citation registry. Agent nhận search results nhưng không có `[n]` labels để cite. Append ACs dưới đây.

**Acceptance Criteria (appended 2026-08-08 — Exa MCP citation registration):**

**Given** the agent calls `web_search_exa` and receives results with URLs, **When** the tool returns, **Then** each result URL is registered as a `WEB_RESULT` citation in the `CitationRegistry`.
**Given** the agent calls `web_fetch_exa` for a specific URL, **When** the tool returns, **Then** the fetched URL is registered as a `WEB_RESULT` citation.
**Given** the registry contains Exa `WEB_RESULT` entries, **When** the model emits `[n]` labels referencing them, **Then** URL citation chips render in chat.
**And** existing MCP tool behavior (readonly, no HITL) is unchanged.

**Kỹ thuật (appended):** hook vào MCP tool wrapper hoặc post-processing step — extract URLs from `web_search_exa` results, register URL directly for `web_fetch_exa`. Reuse `register_web_citations()` helper from Story 3.15 extension.

> **Dependency note:** Story 2.10 reuses the `WEB_RESULT` citation contract that Story 3.15 will finalize. Because 2.10 was completed on 2026-08-05, it uses a provisional citation format; when 3.15 is merged, the E2 team should regression-test 2.10 against the final 3.15 citation contract.

---

## Epic 3: Knowledge Base + Long-Term Memory

_Đã DONE: 3.1 upload/index, 3.2 folders, 3.3 hybrid search, 3.4 citation panel, 3.5 AI-file-sort [REMOVED], 3.8 long-term memory storage/retrieval (FR-32, mig 177 + `memories_routes.py` + MCP)._
_Mới 2026-07-25 (readiness Nhóm 3): **3.13** first-run value (FR-40) · **3.14** memory injection bound (`AD-18`)._

### Story 3.6: Citation Scroll-to-Highlight in Full Document Editor
As a researcher,
I want click citation nhảy đúng đoạn chunk trong full editor,
So that tôi lần ngược câu trả lời về nguồn chính xác.

**Acceptance Criteria:**
**Given** một citation trong chat, **When** bấm "Open" mở full editor, **Then** editor scroll tới + highlight đúng chunk (truyền `chunkId`, không chỉ `documentId`).
**And** `editorPanelAtom` có trường `chunkId` + highlight state; **And** không có chunk match thì fallback về đầu document + thông báo.
**Given** `chunkId` trong citation không tồn tại (chunk not found) hoặc document đã bị re-index, **When** editor mở, **Then** editor fallback về đầu document và hiển thị error thay vì crash.
**UX Notes (nhẹ, brownfield):** bám component `nowing_web/components/citation-panel/citation-panel.tsx` (đã có scroll/highlight chunk) + editor hiện có — chỉ mở rộng state, KHÔNG thiết kế mới. Cần contract đầy đủ → `bmad-ux`.
_NFR-6 · AD-DEFER-1._

### Story 3.7: Memory Retention, Right-to-Delete & Legal Readiness
As a workspace owner / DPO,
I want retention + right-to-delete cho memory và dữ liệu scrape lưu dài hạn,
So that Nowing đáp ứng ToS/bản quyền/PII và người dùng kiểm soát dữ liệu (chốt TRƯỚC GA cloud).

**Acceptance Criteria:**
**Given** một `Memory` có `memory_versions`/`memory_relations`/embedding, **When** thực hiện right-to-delete (erasure), **Then** memory + versions + relations + embedding bị purge (hoặc anonymize theo policy) — test e2e: create→correct→cite→erase→assert sạch mọi bảng.
**Given** dữ liệu phái sinh từ scrape, **When** có ToS takedown theo nguồn, **Then** bulk-delete theo `source_type`/`source_id` (cần provenance tag).
**And** policy tách rõ **self-host vs cloud** (RS-6); **And** data export (RS-8); **And** doc retention (mig 176) được nối vào cùng policy.
**Given** `source_type`/`source_id` dùng cho ToS takedown bị thiếu hoặc không hợp lệ, **When** thực hiện bulk-delete, **Then** hệ thống trả `invalid_source` và không xóa memory không liên quan.
_OQ-3 · AR-4 · AD-DEFER-4._

### Story 3.7-followup: Retention Hardening
As a platform engineer,
I want retention settings có DB-level guards + concurrent safety + test robustness,
So that retention không corrupt dưới concurrent access và tests không pass for wrong reasons.

**Acceptance Criteria:**
**Given** concurrent retention update trên cùng workspace, **When** 2 requests update document_retention_days cùng lúc, **Then** dùng SELECT FOR UPDATE tránh last-write-wins.
**Given** test_archived_document_excluded_from_hybrid_search, **When** chạy, **Then** có negative assertion verify cả 2 chunks tồn tại trong DB trước khi assert search filter.
**Given** test-archived-sync.spec.ts, **When** backend không chạy, **Then** test skip với clear message thay vì fail.
**Given** data-retention.spec.ts, **When** test fail mid-execution, **Then** workspace cleanup chạy trong finally block.

_Source: code review defer items từ 3-7. Priority: P2. Effort: 1-2 days. Trigger: khi có concurrent retention updates._

---

### Story 3.9: Memory Recall Eval-Gate
As a platform team,
I want một eval gate đo chất lượng recall của memory trên `nowing_evals`,
So that không ship recall rác (agent "đoán" thay vì "nhớ").

**Acceptance Criteria:**
**Given** harness `nowing_evals` (đã có `retrieval.py` recall@k/MRR/nDCG + `wilson_ci`), **When** thêm **suite memory-recall** nhắm `nowing_recall`/`/memories/search`, **Then** suite chạy được qua CLI với dataset gán nhãn.
**Given** cần đo chất lượng, **When** định nghĩa oracle "recall hit" (top_k≤5 + ngưỡng similarity, verify RS-2) + thêm metric **noise-rate**, **Then** đo được precision@5 và noise với Wilson CI.
**Given** baseline đã đo, **When** chốt **số SM-10** (precision@5 ≥ 0.80, noise ≤ 0.10) — **cấm placeholder "≥X%"**, **Then** gate chặn ship nếu chưa đạt (RS-7).
**And** MCP selfcheck CI (AR-8) chạy trong pipeline.
**Given** dataset của `memory-recall` eval bị rỗng hoặc `gate.yaml` thiếu `judge_model`/`oracle`, **When** `nowing_evals run memory recall` khởi động, **Then** nó raise `QualityBenchmarkConfigError` với validation message rõ ràng và không gọi judge.
_NFR-8 · AR-1 (re-scoped: extend harness, KHÔNG bootstrap) · AR-3 · AR-8 · RS-2 · SM-10._
**Phối hợp (KHÔNG hard forward-dep):** dựng suite/harness/label dataset chạy độc lập được; chỉ **đo baseline cuối** trên corpus sau 3.10 (legacy data safety) và sau khi 8.4a đông cứng auto-extract. 3.10 & 8.4a là **P0 theo ưu tiên** (mitigate rủi ro prod), không chặn khởi động story này.

### Story 3.10: Legacy Memory Data Safety
As a user with existing memory data,
I want migration 178 drop legacy `memory_md` columns safely,
So that no user memory is lost when the new `Memory` table goes live.

> **✅ KẾT QUẢ (sprint-status 2026-07-25):** 178 **CHƯA apply prod** (`alembic_version=174`; 175–179 chỉ ở branch `develop`); cột `memory_md`/`shared_memory_md` còn, nội dung **RỖNG** (0/3 users, 0/3 workspaces); bảng `memories` chưa tồn tại trên prod. Snapshot `pre-memory-remediation` (pg_dump -Fc, 18MB) đã tạo. **Kết luận: KHÔNG mất dữ liệu.** ⇒ story đổi từ *recovery* sang *prevention*.

**Acceptance Criteria:**
**Given** production DB, **When** truy vấn `alembic_version` + lịch sử deploy, **Then** ghi rõ 178 đã apply prod chưa (ops ticket **trong ngày** — time-sensitive).
**Given** cấu hình backup/PITR, **When** kiểm tra retention, **Then** gia hạn retention phủ mốc trước-178 + chụp snapshot "pre-memory-remediation", verify restorable trên non-prod.
**Given** `178_drop_legacy_memory_columns.py` trên `develop`, **When** sửa `upgrade()`, **Then** thêm bước backfill: đọc `memory_md`/`shared_memory_md` non-empty → parse → insert `memories` (`source_type='manual'`) **TRƯỚC** `DROP COLUMN`, kèm verify count.
**Given** ngay trước khi deploy 178 lên prod, **When** re-check `users_with_memory`/`workspaces_with_shared_memory`, **Then** =0 (an toàn drop) HOẶC đã được backfill cover.
**And** gate: KHÔNG merge/deploy 178 lên production nếu `upgrade()` chưa có backfill.
_FR-36 · AR-2._

### Story 3.11: Memory Dedupe & Confidence Tuning
As a platform team,
I want validate/tune ngưỡng dedupe + confidence qua eval,
So that memory không thành "bãi rác" (nhớ trùng/nhiễu) mà cũng không merge nhầm.

**Acceptance Criteria:**
**Given** dedupe primitive đã có (`repository.py` cosine<0.08 + `update_on_duplicate`, đã wire auto-extract `extraction.py`), **When** chạy bench dedupe precision/recall trên `nowing_evals`, **Then** đo được tỷ lệ merge đúng/sai.
**And** tune ngưỡng cosine + confidence default (0.7) dựa trên số đo; **And** phủ cả path auto-extract lẫn manual create.
**Given** một memory row có embedding rỗng hoặc malformed trong bench dedupe, **When** tính cosine similarity, **Then** hệ thống log `invalid_embedding`, bỏ qua row đó, và tiếp tục tuning ngưỡng.
_AR-3 · gắn với 3.9._

### Story 3.12: Memory Security
As a security-conscious team,
I want memory an toàn multi-tenant + có audit,
So that recall không rò rỉ cross-tenant và mọi memory write có vết.

**Acceptance Criteria:**
**Given** quyền `memory:*` đã backfill (mig 177), **When** gọi mọi memory endpoint + MCP tool, **Then** permission được enforce (test khẳng định, không chỉ tin backfill).
**Given** 2 workspace/user khác nhau, **When** recall/search, **Then** không trả memory cross-tenant (test isolation, NFR-5).
**And** mọi memory write (create/correct/delete) ghi **audit log** (hiện chỉ `logger.warning`).
**Given** một user không có quyền `memory:read` hoặc thuộc workspace khác, **When** gọi memory endpoint/MCP tool, **Then** request bị denied với 403 và ghi `unauthorized_memory_access` vào audit log.
_AR-9 · NFR-2/NFR-5 (memory-scoped)._

### Story 3.13: First-Run Value

**Là** người dùng mới của Nowing,
**tôi muốn** hành động research **đầu tiên** của mình để lại memory,
**để** `nowing_recall` có nội dung ngay trong session đầu — thay vì trả rỗng và làm tôi nghĩ sản phẩm không chạy.

> **Vì sao story này tồn tại (readiness P-4 / C-2).** Verify code 2026-07-25: `MemoryExtractionService` chỉ có **`extract_from_turn`** (`app/services/memory/extraction.py:118`) — không có đường extract từ scrape run, deep research, hay document. Workspace mới **không seed gì** (grep `seed|sample|onboarding|welcome|starter|template` trên `workspaces_routes.py` = rỗng). ⇒ **recall session đầu rỗng theo cấu trúc**, và **M1 (first-run value ≤15 phút) không tồn tại**. Đồng thời câu headline của brief — *"it remembers what it went and found, not just what you told it"* — hiện **chỉ đúng nửa sau**.

**Quyết định:** làm research run sinh memory. **KHÔNG seed dữ liệu mẫu** — memory giả dạy sai mental model, và sẽ đổ rác vào đường inject chưa có chặn trên (xem `3.14`).

**Acceptance Criteria:**
**Given** người dùng mới vừa tạo workspace, **When** chạy **một** research/scrape run (8 platform / 14 verb sẵn có, hoặc deep research), **Then** run sinh memory `source_type = SCRAPER_RUN` + provenance — **không cần chat trước**.
**Given** run vừa xong, **When** gọi `nowing_recall`, **Then** trả fact **có citation trỏ về run gốc**, không rỗng.
**Given** người dùng mới hoàn toàn, **When** đo signup → run đầu → recall có nội dung, **Then** **≤ 15 phút** (M1).
**And** tôn trọng kill-switch `MEMORY_AUTO_EXTRACT_ENABLED` + `workspaces.memory_auto_extract_enabled` (`8-8` done) và spend cap (`8-7`).
**And** memory sinh ra đếm vào ngân sách 8.000 chars của **NFR-1b** — đây là ràng buộc, không phải ghi chú.
**Given** research run đầu tiên của người dùng mới trả về kết quả rỗng hoặc auto-extract pipeline lỗi (ví dụ kill-switch OFF hoặc vượt spend cap), **When** `nowing_recall` được gọi, **Then** nó trả `empty`/`error` status với message rõ ràng thay vì trả về rỗng im lặng.

**Ghi chú kỹ thuật:**
- Story này chính là **writer còn thiếu** cho `MemorySourceType.SCRAPER_RUN` (khai báo `app/db.py:572`, **hiện không ai ghi**).
- ⚠️ **`Memory.source_id` là `Integer` (`app/db.py:2077`) còn `Run.id` là `UUID` (`app/db.py:3155`)** ⇒ **không dùng `source_id` cho run**; đi qua `source_run_id` của `AD-11.1`.
- ⚠️ `RUNS_RETENTION_DAYS = 30` (`app/capabilities/core/runs.py:33`) ⇒ memory phải **tự chứa** ngữ cảnh; `Run` gốc sẽ biến mất.
- **Dep mềm với `9-6a`:** provenance đầy đủ (`source_capability` + `source_input`) cần `9-6a`. Bản tối thiểu (`source_type` + `source_run_id`) chạy độc lập ⇒ **không chờ**.
_FR-40 · M1 · brief §9 H-4 · `AD-11.1`._

---

### Story 3.14: Memory Injection

**Là** người dùng dùng Nowing càng lâu càng nhiều memory,
**tôi muốn** mỗi lượt chat có chi phí ổn định,
**để** sản phẩm không tệ dần đúng theo mức tôi dùng nó nhiều.

> **Vì sao (readiness C-1 / P-5, verify 2026-07-25).** Có **hai** đường recall, PRD chỉ mô tả một:
> - `nowing_recall` / `/memories/search` → bounded top_k ≤5, hybrid. **Có** trong FR-32.
> - `MemoryInjectionMiddleware.abefore_agent` → **chặn mọi lượt chat**, chạy `SELECT * FROM memories WHERE workspace_id=? ORDER BY created_at` **không LIMIT**, **bỏ qua cả `ix_memories_embedding` (HNSW) lẫn `ix_memories_content_search` (GIN)** đã có sẵn. **Không** có trong PRD, **không** có bound.
>
> `MEMORY_HARD_LIMIT = 25.000` chỉ validate **một** `content` ở đường **ghi** — aggregate của N fact **chưa từng bị kiểm tra**. Phanh duy nhất là `<memory_warning>` ở 18.000 nhờ LLM tự consolidate, mà `extract_from_turn` (Celery) ghi row nhanh hơn LLM dọn.
>
> **Cải chính P-5:** P-5 ghi "auto-extract cộng latency mỗi turn" — **sai**. Caller duy nhất là `memory_extraction_task.py` (Celery, ngoài request) ⇒ **không** trên critical path. Nửa còn lại của P-5 đúng, và nặng hơn dự kiến.

**Acceptance Criteria:**
**Given** workspace có N memory bất kỳ, **When** chạy một lượt chat, **Then** memory injection dùng **top-k bounded** qua HNSW/GIN — chi phí **O(top-k), không O(N)**.
**Given** tổng memory render vượt ngân sách, **When** inject, **Then** **cắt ở đường đọc tại ≤ 8.000 chars** (không dựa vào `<memory_warning>`).
**Given** ngân sách đã chốt, **When** đo, **Then** DB p95 **≤ 150ms** cho injection và **≤ 300ms** cho recall tool — assert trong test, dùng hook **đã có** `_perf_log "[memory_injection] ... db=%.3fs total=%.3fs"`.
**Given** injection lỗi, **When** rơi vào `except → return None`, **Then** phát **counter** (hiện chỉ `logger.exception` ⇒ degrade im lặng).
**Given** auto-extract, **When** chạy một lượt chat, **Then** **regression test** khẳng định nó **không** nằm trên critical path (hiện đúng nhờ Celery, nhưng không test nào giữ).
**And** metric + tài liệu **tách tên** `memory_injection` ≠ `memory_recall`.

**Given** `/memories/search` và `nowing_recall`, **When** trả kết quả, **Then** **expose RRF score thật** thay cho `score=0.0` hardcode — để vế *"vượt ngưỡng similarity"* của FR-32 / NFR-1c **áp được**. `[thêm 2026-07-25 — nhận việc treo]`
**Given** truy vấn memory injection bị timeout hoặc embedding index unavailable, **When** middleware rơi vào fallback, **Then** nó tăng counter `memory_injection_timeout`/`unavailable` và trả `None` mà không block lượt chat.
> **Vì sao việc này ở đây.** `search.py:97` **có** tính RRF score và `order_by(text("score DESC"))`, nhưng cùng file `return [row[0] for row in rows]` bỏ score đi, và `memories_routes.py:117` hardcode `score=0.0`. Không client nào thấy similarity. `nowing_evals/.../memory/recall/gate.yaml` buộc phải đặt `required_oracle_mode: rank_only`.
>
> **Việc này từng bị hoãn sang `3-11`, nhưng `3-11` đã `done` mà không làm** (*"dedupe đã wire; tuning ngưỡng optional qua 3-9"*). Hai note trỏ vòng vào nhau ⇒ mất chủ. Nhận về `3-14` vì `3-14` đã sửa đúng `search.py` và `AD-18` rule 1 (bounded top-k) **buộc** phải làm việc với score.
>
> ✅ Cập nhật 2026-08-01: `gate.yaml` đã trỏ đúng `Story 3.14`; `3-14` done.

**Thứ tự:** nên chạy **trước khi chốt số SM-10** của `3-9`, vì **hai** lý do độc lập:
1. `AD-18` rule 6 — baseline đo trên lượng inject phụ thuộc N thì không tái lập được.
2. **Oracle đang bị làm yếu.** `rank_only` chỉ hỏi *"có trong top 5 không"*, không hỏi *"có đủ giống không"* ⇒ gate **PASS được với kết quả rác** tình cờ rank cao. Chốt SM-10 dưới oracle này sẽ ra số dễ hơn thực tế.

Và là **điều kiện đi kèm** của `3.13`, vì `3.13` làm N tăng nhanh hơn.

_NFR-1b/1c/1d · `AD-18` · tiền đề của NFR-8 · nhận việc treo từ `3-11` (expose RRF score)._

### Story 3.15: Run Citations as Verifiable Sources
As a researcher,
I want scraper runs to be citable sources in chat,
So that I can trace claims back to the exact run that produced them.

**Acceptance Criteria:**
**Given** a chat answer that references data from a scraper run, **When** the model emits a citation, **Then** the citation points to the `Run` record (run id + capability + input snapshot) and renders as `run_<uuid>`.
**Given** a run citation in the UI, **When** I click it, **Then** it opens the run detail / citation panel showing the run output.
**And** citations carry a new `source_type = RUN` with structured fields; **And** the `RUN` source type is supported by citation renderers and the citation panel.
**Given** the `Run` record referenced by a citation is missing or has been cleaned up after `RUNS_RETENTION_DAYS`, **When** the citation is rendered, **Then** the UI shows `run not found` with the input snapshot instead of a broken link.

**Kỹ thuật:** add `RUN` to citation source enum, mint run citation from capability tool, parse `run_<uuid>` tokens in chat, render citation chip, open run in citation panel.
_FR-13 · FR-39 · upstream PR #1619._

> **🆕 Extend 2026-08-08 (SCP `sprint-change-proposal-2026-08-08.md`):** Story 3.15 cover sync `RUN` citations cho scraper runs. Gap phát hiện post-implementation: ChainLens Research `ResearchOutput.sources[]` (URL list) không được register as `WEB_RESULT` citation — `CitationSourceType.WEB_RESULT` enum có, `markers.py` render được, nhưng **0 code call `registry.register(WEB_RESULT, ...)`**. FR-24 yêu cầu "câu trả lời tổng hợp **có trích dẫn**" + "sources[] giữ nguyên thứ tự trích dẫn để map về citation UI" — **VIOLATED** cho ChainLens. Append ACs dưới đây để đóng gap.

**Acceptance Criteria (appended 2026-08-08 — WEB_RESULT citations for ChainLens sources):**

**Given** a sync ChainLens research call completes with `ResearchOutput.sources[]`, **When** the capability tool finalizes, **Then** each source URL is registered as a `WEB_RESULT` citation in the `CitationRegistry` with its title and URL.
**Given** the registry contains `WEB_RESULT` entries, **When** `normalize_citations()` resolves `[n]` ordinals, **Then** they are rewritten to `[citation:https://...]` markers.
**Given** an assistant message contains `[citation:https://...]`, **When** rendered in chat, **Then** the `UrlCitation` chip displays with domain name + favicon, and clicking opens the URL in a new tab.
**Given** a ChainLens answer with 5 sources, **When** the model emits `[1][3][5]` labels, **Then** exactly 3 URL chips render, each linking to the correct source URL.
**And** existing `RUN` and `KB_CHUNK` citations continue to work unchanged.
**And** the `RUN` citation (run panel) and `WEB_RESULT` citations (URL chips) coexist — run chip shows "Source" opening run panel, URL chips show domain opening external link.

**Kỹ thuật (appended):** add `register_web_citations(registry, sources: list[Source])` helper; call in `agent.py` sync ChainLens path after executor returns, before `attach_run_citation()`. Frontend: no changes — `citation-parser.ts` already handles `kind: "url"`, `UrlCitation` component already renders.

### Story 3.16: Open Knowledge Format (OKF) Export
As a data owner or integrator,
I want to export my workspace knowledge base in Open Knowledge Format (OKF),
So that I can move, archive, or integrate Nowing knowledge with other tools.

**Acceptance Criteria:**
**Given** a workspace with documents, memories, and source provenance, **When** I request an OKF export, **Then** it produces a valid OKF bundle (documents, chunks, facts, relations, citations) that can be validated against the OKF schema.
**Given** the export, **When** inspected, **Then** it does not leak data from other workspaces and redacts API keys / secrets.
**Given** a workspace has no documents, memories, or source provenance, **When** an OKF export is requested, **Then** it returns a valid `empty` bundle with `item_count=0` instead of a 500 error.

**Kỹ thuật:** build an export job over workspace-scoped `Document`, `Chunk`, `Memory`, `MemoryRelation`; serialize to OKF JSON; stream/limit size for large KBs.
_FR-32 · RS-8 · upstream PR #1617._

### Story 3.17: Memory Injection Bounded-Retrieval Performance Gate

As a platform engineer,
I want a performance + regression gate proving `MemoryInjectionMiddleware` stays O(top-k),
So that `AD-18` is not silently regressed as the product accumulates memories.

**Acceptance Criteria:**

**Given** a workspace with 10,000 memory rows,
**When** `MemoryInjectionMiddleware.abefore_agent` runs,
**Then** the DB query uses the `ix_memories_embedding` (HNSW) or `ix_memories_content_search` (GIN) indexes with a `top_k`/`LIMIT` bound; a full-scan `SELECT ... ORDER BY created_at` without `LIMIT` is not present in the query plan.

**Given** the same 10,000-row workspace,
**When** measured over 100 turns,
**Then** p95 DB time ≤ 150ms and p95 total time ≤ 300ms.

**Given** the raw memory content for a single turn would exceed 8,000 chars,
**When** `render_bounded_memory_injection` is called,
**Then** it truncates/renders at most 8,000 chars and emits a `memory_injection_truncated` counter.

**Given** the middleware hits an exception,
**When** it falls back to `None`,
**Then** a `memory_injection_failure` counter is incremented (not just `logger.exception`).

_Governed by `AD-18`, NFR-1b._

### Story 3.18: Recall Precision / Noise Gate Ratification

As a platform team,
I want to ratify a precise precision/noise threshold for `nowing_recall` on `nowing_evals` before scaling,
So that Nowing does not ship "AI guessing" instead of "AI remembering".

**Acceptance Criteria:**

**Given** the `memory-recall` eval suite in `nowing_evals` already measures recall@k, MRR, nDCG, and Wilson CI,
**When** I add the `precision@5` and `noise_rate` metrics with a documented oracle,
**Then** `nowing_evals report memory recall` prints both metrics with confidence intervals and a pass/fail verdict.

**Given** a candidate threshold (e.g. `precision@5 ≥ 0.80`, `noise_rate ≤ 0.10`),
**When** the baseline is measured on the current corpus,
**Then** the chosen threshold is recorded in `_bmad-output/planning-artifacts/memory-recall-thresholds-2026-08-21.md` and wired into the CI gate so any PR that regresses recall below the threshold is blocked.

**Given** a regression in precision or noise,
**When** the CI gate runs,
**Then** it fails with a clear diff of metric deltas and a link to the oracle dataset, not a generic assertion failure.

**Given** the threshold document is missing or the oracle is empty,
**When** the gate runs,
**Then** it raises `QualityBenchmarkConfigError` with a validation message and does not silently pass.

_FR-99 · AR-15 · NFR-8 · AD-46 · AR-1 · AR-3 · RS-7 · SM-10. Threshold artifact: `memory-recall-thresholds-2026-08-21.md`._

---

## Epic 4: Chat & Agents
### Story 4.7: Pointer-Based Tabs with Live Title Resolution
As a user with many open documents and chats,
I want tabs to be lightweight pointers that resolve titles from the live source,
So that tab state is fast to save/load and titles stay up to date without stale snapshots.

**Acceptance Criteria:**
**Given** a workspace with documents and chats open in tabs, **When** a document/chat title changes, **Then** the tab bar reflects the new title without a full refresh.
**Given** many tabs, **When** the app loads, **Then** tab state is small (pointer: entity id + kind) and titles are fetched via `useResolvedTabs`.
**And** tab state uses the v2 storage key; **And** fallback navigation works for pointer tabs.
**Given** tab pointer trỏ đến document/chat đã bị xóa hoặc `useResolvedTabs` fetch trả về 404 not found, **When** tab bar render, **Then** nó hiển thị placeholder, xóa pointer cũ, và không crash.

**Kỹ thuật:** refactor `Tab` to pointer-only state, add `useResolvedTabs` hook, resolve document/chat title via Zero/`react-query`, render `TabBar` from resolved tabs.
_FR-14 · upstream PR #1609._

### Story 4.8a: Extend `NewChatClient` telemetry
As a benchmark runner, I want `NewChatClient` capture token usage, TTFB, turn id and finish status from `/api/v1/new_chat` SSE, so that `nowing_evals` can measure chat cost, latency and outcome per turn.

**Acceptance Criteria:**
**Given** a chat turn completes and the SSE stream emits `data-token-usage` and `data-turn-info` frames,
**When** `NewChatClient` processes the stream,
**Then** it exposes `prompt_tokens`, `completion_tokens`, `total_tokens`, `cost_micros`, `ttfb_ms`, `turn_id`, and `finish_status` on `ArmResult` in the expected integer/string types.

**Given** an SSE frame is malformed, missing required fields, or the stream is closed early,
**When** the client parses it,
**Then** it logs the failure with `turn_id` (if available), sets missing numeric fields to `0` and string fields to `null`, and does not raise an unhandled exception.

_FR-42 · NFR-10 · `nowing_evals/core/clients/new_chat.py`._

### Story 4.8b: Chat Regression Benchmark Suite
As a release engineer, I want `nowing_evals run chat regression` over a representative query set, so that every deploy is checked for latency/cost/citation drift.

**Acceptance Criteria:**
**Given** a representative query dataset with tags (memory, document, deep-research, multi-tool, creative) is ingested,
**When** `nowing_evals run chat regression` executes,
**Then** it runs every case, computes p95 latency/TTFB, error rate, finish rate, citation count, and cost/turn, and produces a `gate.yaml`-compatible report that flags drift against the ratified baseline.

**Given** the ratified `baseline.yaml` is missing or has no matching tag,
**When** the suite runs,
**Then** it raises `QualityBenchmarkConfigError` with the missing tag/baseline path and exits non-zero.

**Given** a live web source returns CAPTCHA, rate-limit, or 5xx,
**When** the suite runs,
**Then** it classifies the error as `external_flake`, does not retry more than the configured limit, and includes the failure in the aggregate `error_rate`.

_FR-42 · NFR-10 · `nowing_evals/suites/chat/regression/`._

### Story 4.8c: Production query sampler + anonymizer
As an eval operator, I want to extract and anonymize real production queries for the benchmark dataset, so that regression tests reflect actual usage without leaking PII.

**Acceptance Criteria:**
**Given** production query logs exist and the environment has `EVAL_QUERY_SAMPLING_OPT_IN=true`,
**When** the sampler runs,
**Then** it reads the logs, strips PII (phone, email, IP, user names), replaces workspace/user identifiers with stable hashes, and writes a `gate.yaml`-compatible dataset.

**Given** no logs exist, PII stripping fails, or `EVAL_QUERY_SAMPLING_OPT_IN` is not true,
**When** the sampler runs,
**Then** it logs the reason, outputs an empty or unchanged dataset, and exits `0` without crashing or writing partial data.

_FR-42 · NFR-10 · `market-*-production-query-sampler-research-2026-08-02.md`._

### Story 4.8c-followup: Sampler Hardening
As an eval operator,
I want sampler có HMAC hash + DB error handling + test cleanup,
So that sampler robust khi trở thành automated job.

**Acceptance Criteria:**
**Given** a workspace identifier and the configured `EVAL_QUERY_SAMPLING_HMAC_KEY` secret,
**When** the sampler hashes an identifier for the dataset,
**Then** it uses HMAC-SHA256 with that secret rather than plain SHA256 so the same workspace always yields the same keyed hash but the hash cannot be reversed offline.

**Given** the database connection drops, the query times out, or a SQL error is raised while the sampler is reading production logs,
**When** the sampler catches the exception,
**Then** it logs the error with a `sampler_db_error` event and `workspace_id` context, returns an empty or unchanged dataset, and exits `0` without crashing.

**Given** `tests/evals/chat/test_chat_query_sampler.py` uses an async database session with a context manager,
**When** any test inside that session fails,
**Then** `__aexit__` rolls back the transaction and does not leave rows behind for the next test.

_Source: code review defer items từ 4-8c. Priority: P3. Effort: 1 day. Trigger: khi sampler trở thành automated job._

### Story 4.8d: Chat quality benchmark with LLM-as-judge
As an ML/QA engineer, I want `chat/quality` judge responses on groundedness, citation accuracy, and helpfulness, so that quality regressions are caught before deploy.

**Acceptance Criteria:**

**Given** the `chat/quality` suite is configured with a judge model distinct from the tested model and a representative dataset with tags (memory, document, deep-research, multi-tool, creative),
**When** `nowing_evals run chat quality` executes,
**Then** it judges every turn for groundedness, citation accuracy, and helpfulness; reports an aggregate score and per-tag breakdown; and writes a `gate.yaml`-compatible report with p50/p95 per metric.

**Given** a turn contains no citations but the metric requires citation scoring,
**When** the judge evaluates,
**Then** citation accuracy for that turn is recorded as `0` (not `null` or `NaN`) and included in the aggregate denominator.

**Given** the judge model is unavailable, returns malformed JSON, or returns scores outside the configured rubric range,
**When** the suite runs,
**Then** it logs the failing turn with `turn_id` and `judge_error`, skips scoring for that turn, exits with a non-zero status, and does not publish partial/invalid results.

**Given** the dataset is empty, smaller than the configured minimum-sample threshold, or missing required tags,
**When** the suite starts,
**Then** it raises `QualityBenchmarkConfigError` with a clear validation message before any judge calls are made.

**Validation:**
- Unit test: `test_chat_quality_judge_scoring.py` — mock judge returns deterministic groundedness/citation/helpfulness scores; assert aggregate and per-tag breakdown.
- Unit test: `test_chat_quality_missing_config.py` — missing `judge_model` or dataset path raises `QualityBenchmarkConfigError`.
- Unit test: `test_chat_quality_invalid_judge_response.py` — malformed JSON / out-of-range scores are logged and the run fails closed.
- Integration test: `test_chat_quality_end_to_end.py` — run on a 10-turn labeled dataset and verify output schema and metric bounds.

_FR-42 · `nowing_evals/suites/chat/quality/`._

### Story 4.8d-followup: Quality Benchmark Test Robustness
As an ML/QA engineer,
I want quality benchmark tests handle missing gate.yaml gracefully,
So that tests don't fail in CI if the fixture file is missing.

**Acceptance Criteria:**
**Given** the `chat/quality` test looks for a `gate.yaml` fixture and the file is missing or empty,
**When** the test starts,
**Then** it calls `pytest.skip` (or equivalent) with a clear message naming the missing fixture path and does not raise `FileNotFoundError` or `QualityBenchmarkConfigError`.

**Given** the same missing `gate.yaml` scenario,
**When** CI runs the quality benchmark test suite,
**Then** the suite exits `0` for that test as `skipped` and the CI job is not marked as failed.

_Source: code review defer item từ 4-8d. Priority: P3. Effort: 0.5 day. Trigger: làm trước — rủi ro thấp nhất._

### Story 4.8e: CI / deploy gate for chat regression
As a release engineer, I want CI block deploy if `chat/regression` drifts beyond ratified baseline, so that bad changes do not reach production.

**Acceptance Criteria:**
**Given** a CI workflow runs `nowing_evals run chat regression` with a ratified `baseline.yaml`,
**When** any per-tag metric drifts beyond the configured tolerance,
**Then** the workflow exits non-zero, blocks the deploy, and sends a Slack/Telegram notification with the drift summary.

**Given** the baseline is not yet ratified and `--fail-on-unratified` is set,
**When** the workflow runs,
**Then** it fails with a clear message that the baseline is unratified.

**Given** the baseline is not yet ratified and `--fail-on-unratified` is not set,
**When** the workflow runs,
**Then** it prints a warning, records the current run as a candidate baseline, and exits `0`.

**Given** the eval command crashes or returns a non-`0` exit code,
**When** CI runs,
**Then** it fails the build, logs the exit code, and does not proceed to deploy.

_NFR-10 · `gate.yaml` · CI workflow._

### Story 4.8f: Benchmark stability
As a release engineer, I want the benchmark robust against live web variance, so that flaky external factors do not mask real regressions.

**Acceptance Criteria:**
**Given** a benchmark run hits live web sources and observes CAPTCHA, rate-limit, or 5xx responses,
**When** the runner classifies the failure,
**Then** it records operational metrics (`scrape_drop_rate`, `rate_limited_count`, `captcha_count`), does not count the failed turn in the regression gate, and continues the run.

**Given** a multi-turn thread fails mid-run (e.g. second turn returns `error` or stream is closed),
**When** the runner continues,
**Then** it marks the remaining turns in that thread as `error`, releases the thread context, and does not leak state into the next case.

**Given** the scrape drop rate for a tag exceeds the configured `max_external_flake_rate`,
**When** the suite finishes,
**Then** it flags the tag as `under_instrumented` in the report and does not block the deploy on that tag alone.

_FR-42 · NFR-10 · `nowing_evals` runner._

### Story 4.8g: Benchmark mode/tier matrix and local vs production parity
As a release engineer, I want benchmark matrix cover speed/balanced/quality/auto modes and local vs prod parity, so that cost/latency claims are validated across configurations.

**Acceptance Criteria:**
**Given** `chat/regression` is run across `speed`, `balanced`, `quality`, and `auto` modes with a consistent query set,
**When** results are aggregated,
**Then** the report contains p50/p95/p99 latency, cost/turn, finish rate, and citation count per resolved mode, and a `mode=auto` breakdown of how many turns resolved to each sub-mode.

**Given** a resolved-mode bucket has fewer samples than `min_bucket_samples`,
**When** percentiles are computed,
**Then** the bucket is flagged `under-sampled` and no percentiles are fabricated.

**Given** a local run and a production run of the same query set both complete,
**When** the local/prod comparison runs,
**Then** it reports per-mode p95 latency/cost diff and flags any divergence beyond the configured tolerance with a diff summary.

_FR-42 · NFR-10 · `report-per-mode.md`._

### Story 4.8h: Mode-Aware Chat Policy for Latency/Cost
As a user,
I want `new_chat` to respect the requested `mode` (speed/balanced/quality/auto) when selecting tools, retrieval depth, and escalation to deep research,
So that `chat/regression` passes latency, TTFB, and cost gates without losing answer quality.

**Acceptance Criteria:**
**Given** `mode=speed` and a question about an uploaded document, **When** the agent runs, **Then** it performs a minimal knowledge-base search (`top_k=1`, `max_passages=4`), does not use `task`/deep research/web tools, and answers within the speed-mode latency gate of **≤15 seconds**.
**Given** `mode=balanced` with a mentioned document, **When** the agent runs, **Then** it uses at most two knowledge-base calls and one `task`, does not escalate to deep research, and `chat/regression` p95 cost stays under the balanced-mode budget of **≤100,000 micros** (~$0.10).
**Given** `mode=quality` and no document is mentioned, **When** the first knowledge-base search returns no relevant hits, **Then** the agent may call deep research for web/deep research.
**Given** `mode=auto` and a single-document question, **When** the agent has made **5 tool calls**, **Then** a tool-call budget forces it to answer.
**And** `chat/regression` with the large-doc dataset passes all p95 latency, TTFB, and cost gates; `chat/quality` still passes correctness/citation/completeness. Detailed spec: `@doc/specs/2026-08-05/new-chat-mode-aware-latency-cost-policy`.
_FR-42 · NFR-10 · `sprint-change-proposal-2026-08-05-chat-mode-policy.md`._

### Story 4.8h-followup: Mode-Aware Chat Policy Hardening
As a platform engineer,
I want mode budget có concurrent safety + ChainLens conditional gating,
So that budget counter không race và ChainLens chỉ trigger khi cần.

**Acceptance Criteria:**
**Given** concurrent tool calls trong 1 turn, **When** budget counter update, **Then** dùng atomic update tránh race.
**Given** mode=quality và mentioned_document_ids không rỗng, **When** agent chạy, **Then** KHÔNG trigger ChainLens (user đã scope document).
**Given** mode=quality, no mentioned_docs, AND first KB search trả hits, **When** agent chạy, **Then** KHÔNG trigger ChainLens.
**Given** mode=quality, no mentioned_docs, AND first KB search trả empty, **When** agent chạy, **Then** ChainLens được phép trigger.

_Source: code review defer items từ 4-8h. Priority: P2. Effort: 2-3 days. Trigger: khi ChainLens cost là pain point._

---

## Epic 6: Automations

_Đã DONE: 6.1 triggers, 6.2 runs/retries, 6.3 agent_task._

### Story 6.4: Direct Write-Back Actions
As a workspace owner,
I want automation ghi trực tiếp Notion/Slack/Linear/Jira như action type,
So that workflow không phải đi vòng qua `agent_task`.

**Acceptance Criteria:**
**Given** automation definition, **When** thêm action type write-back (Notion/Slack/Linear/Jira), **Then** chạy được với retry + audit + **compensating action / best-effort undo** (KHÔNG phải true rollback — không un-send Slack được; nêu rõ giới hạn).
**And** quyết định kiến trúc OQ-5 (action type riêng vs agent_task tool) được ghi lại.
**Given** API Notion/Slack/Linear/Jira trả về 401/403/429 hoặc OAuth token đã expired, **When** write-back action chạy, **Then** nó fail với `provider_error` typed, trigger `on_failure`, và không retry vô hạn.
_FR-18 · OQ-5 · AD-DEFER-2. Lưu ý: agent_task đã cho phép write-back → đây là nâng cấp, không chặn beachhead._

### Story 6.5: Memory-Driven Automations

> **⚠️ Cải chính 2026-07-25 (readiness check C-B).** Header trước ghi `[GAP, post-MVP]` — **SAI**. Verify code: trigger `memory_change` (`app/automations/triggers/builtin/memory_change/`, đăng ký trong `triggers/builtin/__init__.py`) · action `continue_research` (`actions/builtin/continue_research/`, đăng ký trong `actions/builtin/__init__.py`) · `AutomationRun.research_thread_id` (`db.py:712` + relationship `db.py:746`) · resolve qua `dispatch/launch.py:44`. `sprint-status.yaml` (`6-5: done`) là bên đúng.
As a workspace owner,
I want automation trigger khi memory đổi / tiếp tục research thread theo lịch,
So that workflow nghiên cứu chạy liên tục không cần prompt tay.

**Acceptance Criteria:**
**Given** automation có trigger `memory_change` hoặc schedule, **When** memory mới match query/tags **OR** cron đến hạn, **Then** `AutomationRun` chạy với `research_thread_id` + memory context; action `continue_research`/`agent_task` write-back kết quả.
**Given** trigger `memory_change` query trả về empty hoặc `AutomationRun` vượt timeout, **When** automation thực thi, **Then** nó log `trigger_empty`/`timeout` và không enqueue run mới.
_FR-35 · AD-DEFER-6._

### Story 6.6: Playbook Reuse

> **⚠️ Cải chính kiến trúc 2026-08-05 (Winston / architect review).** Bản đầu của story này viết *"thêm parameterization + `params_model` cho playbook"* — **SAI hiện trạng**. Verify code: `AutomationDefinition.inputs: Inputs | None` **đã tồn tại** và `Inputs.schema_` chính là *"JSON Schema (draft 2020-12) for accepted inputs"* (`schemas/definition/inputs.py`); `PlanStep.params` *"rendered at execute time"* (`plan_step.py:21-23`); `build_run_context()` expose namespace `{run, inputs, steps}` cho Jinja **sandboxed** (`templating/context.py:39`, `environment.py` — `SandboxedEnvironment` + `StrictUndefined`).
> ⇒ **Automation ĐÃ là template có tham số.** Story này KHÔNG xây cơ chế mới, mà **expose cơ chế đã có** thành playbook tái dùng được. **Tuyệt đối không thêm lớp params thứ hai** (sẽ tạo hai đường render — nợ kiến trúc tệ nhất).

As a workspace user (môi giới BĐS),
I want lưu một nghiệp vụ thành playbook tái dùng và chạy lại bằng cách điền biến,
So that tôi không phải mô tả lại toàn bộ yêu cầu nghiệp vụ mỗi lần.

**Acceptance Criteria:**
**Given** một `AutomationDefinition` đã chạy đúng, **When** user lưu nó thành playbook, **Then** hệ thống lưu definition đó làm template và **dùng chính `inputs.schema` sẵn có** làm hợp đồng tham số (KHÔNG sinh model params song song).
**And** **Given** một playbook, **When** user tạo instance mới với bộ inputs khác, **Then** automation mới sinh ra không cần viết lại `intent`, inputs được **validate theo `inputs.schema`** trước khi lưu, và audit ghi rõ `derived_from_playbook_id`.
**And** **Given** playbook được sửa sau khi đã có instance, **When** template đổi, **Then** hành vi versioning là tường minh: instance đang chạy **pin theo version cũ**, không bị đổi ngầm (tránh drift âm thầm).
**And** playbook có **ownership rõ ràng**: `workspace` (user tạo) vs `system` (Nowing ship sẵn) — không rò rỉ giữa workspace.
**And** playbook khai **tool-scoping**: chỉ subagent/tool cần thiết được phép gọi (giảm cost + tăng ổn định vs để agent tự chọn trong toàn bộ registry).
_Nền tảng đã có (dùng lại, không xây mới): `AutomationDefinition.inputs` + `Inputs.schema_` · `PlanStep.params` render-at-execute · `templating/` (Jinja sandboxed, `{run, inputs, steps}`) · `ActionDefinition.params_schema` (`actions/types.py`) · `all_actions()` (`actions/store.py`) · `WorkspaceMcpToolSetting` (tiền lệ scope per-workspace)._
_⚠️ Gate: KHÔNG build trước khi pilot BĐS 2 tuần cho tín hiệu retention — chưa biết `inputs.schema` cần field nào cho môi giới thì chưa build (xem `vision-lock-and-this-week-2026-08-04.md`)._

### Story 6.7: Schema-Driven Form UI cho playbook & action

> **Vấn đề UX cần giải một lần cho mọi vertical.** Nowing có ~17 subagent builtin + MCP tools, và sẽ thêm nữa (xe, thiết bị B2B, tuyển dụng). Nếu mỗi tool phải code UI riêng → nợ UI tăng theo số tool.
> **Điểm mạnh kiến trúc:** cả `ActionDefinition.params_schema` (action) và `AutomationDefinition.inputs.schema` (playbook) đều là **JSON Schema draft 2020-12** ⇒ **một renderer dùng được cho cả hai**.

As a workspace user,
I want thao tác nghiệp vụ bằng form/filter thay vì viết prompt dài,
So that tôi dùng được mọi tool mà không cần học prompt, và tool mới có UI ngay.

**Acceptance Criteria:**
**Given** một action/playbook có JSON Schema (`params_schema` hoặc `inputs.schema`), **When** UI render nó, **Then** form được **tự sinh từ schema** (không hard-code UI cho từng tool) — thêm tool mới = thêm schema, **không thêm UI**.
**And** **Given** schema cần trải nghiệm bản địa (chọn quận, khoảng giá VNĐ, nhãn tiếng Việt), **When** render, **Then** renderer đọc **`x-ui` hints trong schema** (widget · label · options · đơn vị) để tùy biến — **giữ một renderer duy nhất**, không fork UI theo tool. *(Không có lớp hint này thì dự án sẽ bị kéo về hard-code UI từng tool — đúng thứ story muốn tránh.)*
**And** **Given** user gõ yêu cầu tự nhiên (web hoặc Zalo/Telegram bot), **When** LLM parse thành inputs, **Then** inputs **BẮT BUỘC validate lại bằng schema (Pydantic) trước khi lưu** — không tin trực tiếp output LLM — rồi hiện form/xác nhận gọn để user sửa (chat → parse → **validate** → confirm).
**And** **Given** một nghiệp vụ tần suất cao (Deal-Radar BĐS), **When** cần trải nghiệm tối ưu, **Then** cho phép override bằng filter UI chuyên biệt + nút **"Lưu tìm kiếm này thành cảnh báo"** (tái dùng thói quen filter sẵn có của môi giới, không bắt học prompt).
**And** danh sách tool KHÔNG phơi ra dạng menu kỹ thuật: gom theo vertical + ẩn sau tên nghiệp vụ người dùng hiểu.
_⚠️ Gate: business — chỉ build sau pilot BĐS retention xanh (không phụ thuộc kỹ thuật 6.6)._

### Story 6.8: Generic Alert Engine

As a workspace user,
I want a single alert engine that watches any data source and notifies me when meaningful changes occur,
So that I don't end up with 8 separate scheduler/notification implementations for different verticals.

**Acceptance Criteria:**
- **Given** the Epic 6 automation scheduler, RunService, and notification dispatch exist, **When** the Generic Alert Engine is built, **Then** it reuses them instead of creating a new scheduler service.
- **Given** an alert rule is defined with `capability_id`, `query`, `schedule`, `diff_strategy`, and `notification_channels`, **When** the scheduler triggers, **Then** it runs the capability, computes delta against the last `alert_snapshot`, and dispatches notifications via the configured channels.
- **Given** the engine supports the built-in diff strategies `new_items`, `price_change`, and `threshold_cross`, **When** a vertical story registers an `AlertRule` template, **Then** it only provides data-specific parameters and does not implement its own scheduler or notification path.
- **Given** the engine runs, **When** it creates or updates an `alert_snapshot`, **Then** it stores `alert_rule_id`, `snapshot_json`, and `created_at` in Postgres.
- **Given** a signal capability (e.g. `funding.signal`, `hiring.signal`) is registered with `emits_signals=true`, **When** an alert rule targets a sequence (`target_sequence_id`), **Then** the engine emits an `EnrollmentRequested` domain event/Celery task to the Sequence bounded context; it does NOT treat `sequence_enrollment` as a notification channel.
- **Given** user preferences are configured, **When** an alert triggers, **Then** it respects `alert_subscriptions` (`user_id`, `alert_rule_template_id`, `channels`, `enabled`) and does not create per-vertical preference tables.

**Diff Strategies:**
- `new_items`: query, compare to last snapshot, notify new items. Used for job alerts (12.9) and news/competitor alerts (6.11).
- `price_change`: compare price field, notify if delta > threshold. Used for stock alerts and price-drop alerts (6.11).
- `threshold_cross`: compare field to threshold, notify on cross. Used for trend alerts and company event alerts (6.11).

_Kỹ thuật (không phải AC):_ `AlertRule` table: `id` (UUID), `workspace_id`, `client_id` (CITEXT), `capability_id`, `query` (JSONB), `schedule`, `diff_strategy`, `threshold`, `notification_channels`, `target_sequence_id`, `target_step_id`, `enabled`. `alert_snapshots`, `alert_subscriptions`. Built as an Automation template/extension in `app/automations/` or `app/alerts/`. Governed by `AD-33`, Epic 6 scheduler, FR-44/49/50/51/52.

### Story 6.9: Workspace `vertical` + Playbook Library

> **Phát hiện từ architect review:** khái niệm `vertical` **chưa tồn tại** trong schema. Không có nó thì không thể "gom playbook theo ngành". Story này gộp cả việc khai báo vertical và thư viện playbook lọc theo vertical.

As a workspace user,
I want my workspace to declare its industry and show only relevant playbooks,
So that I can pick a pre-built playbook for my vertical without designing a workflow from scratch.

**Acceptance Criteria:**
**Given** a workspace, **When** it is created or updated, **Then** it has a `vertical` attribute (e.g. `real_estate`, `auto`, `b2b_equipment`, `general`), defaulting to `general` for backward compatibility.

**Given** a playbook or tool declares `verticals[]`, **When** a user browses the library, **Then** they only see items matching the workspace vertical (or `general`).

**Given** a workspace has a configured vertical, **When** a user opens the playbook library, **Then** they only see playbooks for that vertical (e.g. real estate: Deal-Radar, Verify cross-source, Match buyers, Write listing description).

**Given** a new vertical needs to be opened, **When** adding a playbook, **Then** it only requires a **definition + schema (data)**, no UI code changes and no new subagent — satisfying the G6 vertical expansion roadmap target.

**Given** a playbook is selected, **When** the user runs it, **Then** they fill in inputs validated against the playbook schema and the automation runs using the existing parameterized automation engine.

_ADR cần chốt kèm: **tool = code (subagent builtin), nghiệp vụ = data (playbook definition)** — tránh tình trạng nghiệp vụ nửa nằm ở `registry.py` nửa nằm ở JSON._
_Tham chiếu: `vertical-expansion-roadmap-2026-08-04.md` (G6: mở vertical mới bằng config, ≤2-4 tuần)._

---

## Epic 7: Multi-surface Clients
### Story 7.4: Dedicated Connectors Layout
As a workspace member,
I want a dedicated page (not a modal) for managing connectors,
So that I can search, group, view health, and connect new data sources in a focused UI.

**Acceptance Criteria:**
**Given** I open workspace settings, **When** I click "Connectors", **Then** I navigate to a dedicated route with a sidebar panel and a searchable grid/list of connectors.
**Given** the connectors page, **When** I view a connector, **Then** I see its type, health, indexing state, and grouped rows by category.
**And** the layout supports live connectors without a saved config; **And** the MCP icon masks `currentColor`.
**Given** connectors backend trả về 5xx hoặc connector health endpoint timeout, **When** connectors page load, **Then** UI hiển thị `degraded` state với cached data và nút retry thay vì màn hình trắng.

**Kỹ thuật:** add `/connectors` route, build `useConnectorRows` hook, group connectors by type, add mobile drawer for adding connectors.
_FR-25 · FR-7/8 · upstream PR #1624._

### Story 7.7: MCP Server Tool Expansion

As an AI agent builder,
I want to drive Nowing's full backend surface — memory, team memory, image generation, BĐS platforms, automations, reports — through Nowing's own MCP server,
So that agents can operate the research workspace end-to-end without the web UI.

**Acceptance Criteria:**
**Given** the MCP server has registered `features/memory`, **When** an agent calls `nowing_memory_list` / `nowing_memory_revalidate`, **Then** it lists workspace memories newest-first and revalidates a memory against its source, preserving previous versions.
**Given** workspace team memory exists, **When** an agent calls `nowing_workspace_memory_get` / `nowing_workspace_memory_update`, **Then** it reads/writes `GET/PUT /workspaces/{id}/memory`.
**Given** an agent wants an image, **When** it calls `nowing_image_generate(prompt)`, **Then** it triggers `POST /image-generations`.
**Given** the scrapers module, **When** an agent calls `nowing_chotot_bds_scrape` / `nowing_muaban_bds_scrape`, **Then** it returns typed BĐS listings via the shared `run_scraper` capability.
**Given** workspace automations, **When** an agent calls `nowing_automation_list`, **Then** it lists automations from `GET /automations`.
**Given** workspace reports, **When** an agent calls `nowing_report_list` / `nowing_report_export`, **Then** it lists reports and exports in 7 formats (text decoded, binary base64 + decode hint).
**Given** `app/mcp_tools.py` and `selfcheck.py`, **When** 11 tools are added, **Then** the catalog adds `TEAM_MEMORY`/`IMAGE_GENERATION`/`AUTOMATION`/`REPORT` groups and selfcheck reports 42 tools.
**And** (pending Slice 4–5) `nowing_chat` (SSE buffered) and `nowing_automation_run`.
**Given** agent gọi tool mà capability backing bị disabled hoặc MCP server trả về invalid response, **When** `nowing_memory_list`/`nowing_image_generate`/etc. thực thi, **Then** nó trả `capability_unavailable`/`invalid_response` error và không crash agent.

**Kỹ thuật (backfill):** Slice 0–3 đã implement + verified (selfcheck 42 tools, MCP suite 83 passed, ruff clean); Slice 4–5 còn pending chờ `bmad-dev-story`. Khác biệt với FR-8 (External MCP Connectors — Nowing tiêu thụ MCP third-party): story này là MCP server của Nowing (FR-29).
_FR-29 · FR-21/23 · FR-18/19/20 · FR-32/33/34 · AD-7 · story file `7-7-mcp-server-tool-expansion.md`._

### Story 7.8: Vietnamese i18n & Smart Geo-Locale Auto-Detection

As a Vietnamese user or international visitor,
I want Nowing to support Vietnamese language and automatically detect my location on my first visit to present the appropriate language,
So that I can immediately experience the application in my native language without manual switching, while retaining my language preferences if I choose to change them.

**Acceptance Criteria:**
1. **Given** a user accesses Nowing with no prior `nowing-locale` in `localStorage`, **When** their browser language is Vietnamese (`vi`, `vi-VN`) OR their timezone is within Vietnam (`Asia/Ho_Chi_Minh`, `Asia/Saigon`, `Asia/Hanoi`), **Then** the application automatically selects `vi` and renders all messages in Vietnamese.
2. **Given** a first-time user from a non-Vietnamese locale with no prior preference, **When** their browser language matches a supported locale (`es`, `pt`, `hi`, `zh`, `ko`), **Then** the application auto-selects that locale; otherwise it defaults to `en`.
3. **Given** a user changes language via `LanguageSwitcher` or `SidebarUserProfile` (or has existing `nowing-locale` in `localStorage`), **When** the user revisits or refreshes the page, **Then** the application strictly retains the stored language preference without overriding it.
4. **Given** the language switcher UI in header and sidebar, **When** viewed, **Then** `🇻🇳 Tiếng Việt` is present, selectable, and dynamically switches all UI components with 0 errors.

**Kỹ thuật:** Add `nowing_web/messages/vi.json`, update `routing.ts`, `LocaleContext.tsx`, `LanguageSwitcher.tsx`, `SidebarUserProfile.tsx`.

---

## Epic 8: Workspace Billing & Usage Transparency
### Story 8.3: Usage & Credit Dashboard
As a user,
I want dashboard xem usage/chi phí theo workspace/model/thời gian,
So that tôi hiểu mình tiêu gì (dữ liệu `TokenUsage`/`credit_micros_balance` đã có, thiếu UI).

**Acceptance Criteria:**
**Given** `TokenUsage` đã ghi, **When** mở usage dashboard, **Then** hiển thị aggregate theo workspace/model/`usage_type`/thời gian (gồm `memory_create`).
**And** buy-credits page hiển thị lịch sử, không chỉ current balance.
**Given** `TokenUsage` rỗng cho workspace/model/time range chọn hoặc credit wallet bị thiếu, **When** dashboard load, **Then** UI hiển thị `no_data`/`missing_wallet` state thay vì màn hình trắng.
**UX Notes (nhẹ, brownfield):** bám pattern settings/buy-credits page hiện có trong `nowing_web/`; dashboard = bảng + biểu đồ aggregate theo workspace/model/thời gian. Cần contract đầy đủ → `bmad-ux`.
_NFR-7 · FR-31 · AD-DEFER-5._

### Story 8.7: Auto-Extract Spend/Budget Cap, Wallet Pre-Check & Rate-Limit
As a workspace owner,
I want spend budget cap + wallet pre-check + rate-limit theo thời gian cho auto-extract,
So that chi phí dự đoán được khi auto-extract bật.

**Acceptance Criteria:**
**Given** một workspace, **When** vượt **spend budget cap** trong kỳ HOẶC ví không đủ (wallet pre-check **TRƯỚC** khi enqueue LLM call phụ), **Then** extraction bị skip + log, không âm thầm đốt credit.
**And** rate-limit theo thời gian (ngoài `MAX_ITEMS=3` sẵn có); **And** edge anonymous-chat (FR-17) attribution rõ ràng.
**Given** ví credit rỗng hoặc rate-limit window bị vượt, **When** yêu cầu auto-extract, **Then** extraction bị skip và emit counter `wallet_empty`/`rate_limited` thay vì âm thầm đốt credit.
_AR-6 · RS-1. **Dep: 8.8** (kill-switch/flags đã có)._

### Story 8.8: Auto-Extract Kill-Switch & Safe Default  `(mới)` `(đánh lại số từ 8.4a
As a platform engineer,
I want kill-switch tin cậy + default an toàn cho auto-extract,
So that chi phí per-turn không kiểm soát dừng ngay lập tức.

**Acceptance Criteria:**
**Given** `MEMORY_AUTO_EXTRACT_ENABLED` + `workspaces.memory_auto_extract_enabled`, **When** đặt global kill-switch OFF, **Then** không task extraction nào enqueue ở bất kỳ turn (verify `assistant_finalize`); không cần redeploy; có test.
**Given** một workspace, **When** owner tắt riêng, **Then** extraction dừng cho workspace đó, không ảnh hưởng khác.
**Given** default an toàn, **When** tạo workspace mới, **Then** `memory_auto_extract_enabled` default phản ánh policy đã chốt (OFF tới khi gates ship).
**Given** flag `MEMORY_AUTO_EXTRACT_ENABLED` bị thiếu trong config hoặc `workspaces.memory_auto_extract_enabled` là `NULL`, **When** đánh giá auto-extract, **Then** mặc định là `OFF` và log `missing_flag` để extraction không chạy bất ngờ.
_AR-6 · FR-15. **Dep: none** (P0)._

### Story 8.9: Memory Cost/Turn Observability  `(mới)` `(đánh lại số từ 8.5
As a team,
I want cost/turn của memory extraction/recall được đo,
So that định lượng unit economics cloud trước khi pricing (SM-C2/RS-10).

**Acceptance Criteria:**
**Given** turn có extraction/recall, **When** hoàn tất, **Then** ghi span + cost với `usage_type="memory_create"`, attribute workspace+user.
**And** aggregate cost/turn (auto-extract ON vs OFF) đo trên staging/beta → input cho pricing.
**Given** extraction/recall span thiếu `workspace_id`/`user_id` hoặc cost là `null`, **When** observability aggregate chạy, **Then** row được tag `invalid` và route đến dead-letter table thay vì làm corrupt dashboard.
_AR-5 · SM-C2 · RS-10._

### Story 8.10: Docs / README / Vision Sync  `(mới)` `(đánh lại số từ 8.6
As an OSS beachhead user (agent-builder),
I want README/docs to reflect the current research-memory vision and only shipped features,
So that the repo does not look like vaporware with old positioning or removed features.

**Acceptance Criteria:**
**Given** public docs contain outdated positioning or descriptions of removed features
**When** the docs are synced
**Then** they reflect the current "long-term research memory" vision and no longer describe removed features
**And** the one-sentence product promise and a quickstart guide are published
**And** removed features cannot reappear in the docs.
**Given** docs sync phát hiện placeholder token hoặc tên feature đã bị removed, **When** CI docs-drift check chạy, **Then** build fail với `docs_drift_detected` và chỉ đến file vi phạm.

_Implementation hints (not AC):_ Keep `README.md`, `docs/`, and `project-overview.md` synced; include a CI docs-vs-code drift check to catch removed features like the Admin role or AI File Sorting.
_OQ-6 · AR-10 · RS-5._

---

### Story 8.11: Admin UI for Global LLM Model Configuration

**Là** a platform operator with the existing `is_superuser` flag (not a new admin role; workspace RBAC in FR-10 is unchanged),
**tôi muốn** thêm/sửa/xoá/bật-tắt global chat model (model dùng chung cho Auto mode) qua một trang settings trên web UI,
**để** không phải decode/sửa/encode base64 YAML trong `.env` rồi restart backend mỗi lần đổi model — quy trình hiện tại chỉ có thể thao tác thủ công qua terminal.

> **Implementation context (not AC):** global LLM configs currently load from YAML or a base64 `.env` variable at import time, with no UI or hot-reload. The existing `/global-model-connections` endpoint is read-only, and write endpoints block global connections. The `is_superuser` user flag already exists but is not used to gate any route.

**Acceptance Criteria:**

**Given** a non-superuser (including any workspace role)
**When** attempting to manage global chat models
**Then** the request is rejected with **403** — only superusers may manage global models, independently of workspace RBAC (FR-10 workspace roles remain unchanged).

**Given** a superuser opens the admin settings page
**When** they view the global models list
**Then** they see a merged list containing both file-backed models (from existing config) and DB-backed models (created via the UI) with a source label distinguishing them
**And** no real API key is returned to the client — only a boolean flag indicating whether a key is configured.

**Given** a superuser fills out the form to create a new global model
**When** they submit the form
**Then** the new global model is created in the DB and becomes available in the Auto mode pool immediately without requiring a backend restart or a configuration file change.

**Given** a DB-backed global model
**When** a superuser edits its name, price, or enabled status, or deletes it
**Then** the change takes effect for subsequent chat calls, and deleted models no longer appear in the Auto mode pool.

**Given** a file-backed global model
**When** a superuser views it in the UI
**Then** it is read-only except for a temporary enable/disable toggle, with no field edits or delete allowed through the UI (operator-owned file config remains the source of truth).

**Given** a superuser has entered the provider, API key, and model name for a new global model draft
**When** they click "Test connection"
**Then** the system calls the provider once and reports success or failure clearly before the model can be saved.

_Implementation hints (not AC — story 8.11 has no file paths in AC):_
- Thêm dependency `require_superuser()` trong `app/users.py`, song song `require_session_context`/`get_auth_context` hiện có — kiểm tra `AuthContext.user.is_superuser`.
- Mở endpoint mới (không sửa route cũ đang chặn `GLOBAL` cho user thường) dưới path riêng, ví dụ `/admin/global-model-connections`, dùng `require_superuser()` làm dependency; hoặc thêm nhánh rẽ trong route hiện có khi `scope == GLOBAL` **và** caller là superuser — chọn một, ghi lại trong story file.
- Mở rộng `materialize_global_model_catalog()` (`app/services/global_model_catalog.py`) để merge thêm `Connection`/`Model` rows có `scope == GLOBAL` từ DB vào cùng `GLOBAL_CONNECTIONS`/`GLOBAL_MODELS`, bên cạnh nguồn YAML/env hiện tại.
- Sau mỗi CRUD của admin, gọi `refresh_global_model_catalog()` (đã tồn tại, hiện chỉ gọi sau OpenRouter refresh ở `initialize_openrouter_integration()`) để hot-reload — đây là seam có sẵn, không cần dựng mới.
- Billing: field cost phải map đúng vào `litellm_params.input_cost_per_token`/`output_cost_per_token` để `pricing_registration.py` đăng ký giá cho LiteLLM (đúng cơ chế `AD-8`, không phải giá phẳng).
- FE: trang mới, tái dùng component ở `nowing_web/components/settings/model-connections/` (provider picker, connect form) nhưng đặt ở route cấp platform (không phải `/dashboard/[workspace_id]/...`), gate bằng `user.is_superuser` phía client (defense-in-depth, không thay cho check backend).

_References: FR-41 · AD-8 (cost registration) · AD-9 (mở rộng — không đổi 3 role cấp workspace) · `model_connections_routes.py` · `app/config/__init__.py` (`load_global_llm_configs`, `refresh_global_model_catalog`) · `app/services/global_model_catalog.py`._

### Story 8.11-followup: Admin Model Config Hardening
As a platform operator,
I want admin model config có provider validation + pagination,
So that config không corrupt và list không chậm khi scale.

**Acceptance Criteria:**
**Given** a superuser creates or updates a global model connection with a provider name,
**When** the form is submitted,
**Then** the backend validates the provider against the known provider enum and rejects with a `provider_not_supported` error if the provider is not in the allow-list.

**Given** the global model connection count exceeds the configured `ADMIN_MODEL_LIST_PAGE_SIZE` (default 1000),
**When** a superuser calls the admin list endpoint with `limit` and `offset` query parameters,
**Then** it returns the requested page, includes a total count, and rejects `limit` values above a server-side maximum.

**Given** a duplicate provider + model name pair is submitted,
**When** the create/update request is processed,
**Then** the backend returns a `409 Conflict` with a clear message instead of inserting a duplicate row.

_Source: code review defer items từ 8-11. Priority: P3. Effort: 1 day. Trigger: khi connections > 1000. API key trim + provider change block đã patched._

---

### Story 8.12: Workspace Limits
As a platform admin,
I want to enforce per-workspace limits (documents, members, storage, runs),
So that I can offer tiered plans and prevent abuse on the cloud offering.

**Acceptance Criteria:**
**Given** a workspace on a free/team/enterprise plan, **When** it reaches a limit, **Then** subsequent operations are blocked with a clear upgrade message.
**Given** the workspace settings, **When** an admin opens it, **Then** they see current usage vs limits and an upgrade CTA.
**And** limits are enforced backend-side (not just UI); **And** anonymous/self-host defaults keep existing behavior.
**Given** workspace chưa có plan cấu hình hoặc metadata limit bị thiếu, **When** operation bị gate, **Then** nó bị denied với `plan_missing` và message rõ ràng yêu cầu admin cấu hình.

**Kỹ thuật:** add `WorkspaceLimit` / plan config, gate document upload, member invite, and run creation; expose usage/limit API; build settings UI.
_FR-3 · FR-30 · upstream PR #1609._

### Story 8.13: PostHog Product Analytics
As a product team,
I want PostHog analytics integrated into the web app,
So that I can understand user flows, feature adoption, and retention.

**Acceptance Criteria:**
**Given** `NEXT_PUBLIC_POSTHOG_KEY` and `NEXT_PUBLIC_POSTHOG_HOST` are configured, **When** the web app loads, **Then** PostHog is initialized and captures pageviews and key events.
**Given** a superuser, **When** viewing analytics, **Then** identifiable data is hashed/anonymized and no API keys or workspace content is sent.
**Given** `NEXT_PUBLIC_POSTHOG_KEY` bị thiếu hoặc PostHog unavailable (network error/5xx), **When** web app load, **Then** analytics initialization fail gracefully, pageviews vẫn hoạt động, và log `posthog_unavailable`.

**Kỹ thuật:** add `@posthog-js` (if not already), initialize in layout, wrap key events, keep server-side observability separate.
_NFR-3 · upstream PR #1622._

### Story 8.14: Usage & Credit Dashboard v2

> **Re-scope 2026-08-23:** Story này là **follow-up / v2** của **Story 8.3 (Usage & Credit Dashboard)**. Không duplicate 8.3; 8.3 vẫn `done` với aggregate theo workspace/model/time. Story 8.14 mở rộng thêm **per-turn cost breakdown** và **auto-extract budget toggle UI** trên cùng data.

As a workspace owner,
I want the existing Usage & Credit Dashboard to show cost per turn and to expose a per-workspace auto-extract budget toggle,
So that I can control spend and avoid surprise bills from memory extraction.

**Acceptance Criteria:**

**Given** the workspace owner opens the existing `Usage & Credit` dashboard (Story 8.3), **When** the page loads, **Then** it extends the current view with a per-turn cost breakdown: auto-extract LLM tokens, embedding tokens, and recall tokens, sourced from `TokenUsage` and reconciled with `credit_transactions`.

**Given** a `TokenUsage` row is missing `workspace_id` or `cost_micros`, **When** the dashboard queries the data, **Then** it excludes incomplete rows and logs a `usage_reconcile_warning` rather than inflating totals.

**Given** auto-extract is enabled for the workspace, **When** the owner sets an item cap, spend cap, or wallet pre-check via a new budget toggle, **Then** the existing kill-switch/guardrails (Story 8.7) enforce those limits and surface a warning when 80% of the cap is reached.

**Given** the cost dashboard is open, **When** the owner hovers a bar, **Then** it shows the capability (e.g. `chainlens.research`, `memory.extraction`, `memory.recall`) and the resolved model, and the value created (memories created, citations generated) alongside the cost.

**And** the dashboard reuses the existing `workspace_limits` and `credit_wallet` infrastructure from 8.3/8.7 so it does not duplicate ledgers.

_UX-DR-PRFAQ-4 · AR-5 · AR-6 · FR-31 · NFR-7 · Story 8.3 v2 extension._

## Epic 9: Deep Research đáng tin cậy
### Story 9.1a: Research Degradation & Self-Host Independence
As a self-hoster,
I want Nowing dùng được đầy đủ **mà không cần** deep-research engine, và deep research **không hard-fail** khi engine chậm/chết/chưa cấu hình,
So that tôi không cài xong mới phát hiện một tính năng vỡ, và đường OSS/PLG không sụp.

**Acceptance Criteria:**

**Given** the deep-research engine times out or returns a 5xx error
**When** a deep-research request is made
**Then** Nowing **degrades** to its hybrid-search retriever and returns an explicit `partial` (some evidence) or `engine_unavailable` (none) status
**And** **không bịa citation**, không giả vờ là câu trả lời đầy đủ; trạng thái degrade hiển thị được cho user/agent.

**Given** a self-hosted instance has the deep-research engine unconfigured
**When** a user uses Nowing
**Then** all other features work normally; deep research returns `engine_unavailable` with setup instructions
**And** không có exception chưa bắt, không có 500.

**Given** the engine emits `partial`/`insufficientEvidence` events carrying an explicit `reason`
**When** parsing the SSE stream
**Then** Nowing maps those events to a `partial` state and surfaces the `reason` to the user/agent
**And** it no longer infers the state from a heuristic that conflates "no evidence" with "broken stream".

**Given** the engine emits periodic `heartbeat` events
**When** a stream is in progress
**Then** Nowing uses those heartbeats to distinguish "still running" from "dead", instead of relying solely on a fixed timeout.

**Given** the success, timeout-degrade, and unconfigured branches
**When** the test suite runs
**Then** all three branches are covered by tests.

**Given** the deep-research engine is closed-source and Nowing is public (OSS/Cloud boundary, D5)
**When** the repo is reviewed before going public
**Then** this story is done first, and all setup docs clearly state that deep research is a cloud capability in Phase 1
**And** self-hosters are not left to discover the feature is unavailable only after install.

_Implementation hints (not AC):_
- Timeout/degrade threshold is configured by `CHAINLENS_REQUEST_TIMEOUT_SECONDS` (default 300s) and routes to the existing hybrid-search retriever under `app/retriever/`.
- Verify the exact `partial`/`insufficientEvidence` event shapes in ChainLens `api.ts:1299-1309`.
- Update `README.md`, `docker/`, and `.env.example` to document deep research as a cloud-only Phase 1 capability.

_FR-38 · AD-15 · D5. Files: `app/capabilities/chainlens/research/executor.py`, `app/retriever/`, `tests/unit/capabilities/chainlens/`, `docker/`, `.env.example`._

### Story 9.1b: Research Contract Regression Guard
As a Nowing maintainer,
I want contract với deep-research engine được khoá bằng test trong CI,
So that engine đổi format thì tôi biết trước khi vỡ production, chứ không phát hiện qua báo lỗi của user.

**Acceptance Criteria:**

**Given** the research SSE contract (request and response shapes)
**When** CI runs
**Then** a contract regression test locks both the request shape and the SSE parse behavior (block create/replace, patch application, terminal marker, error event, metadata)
**And** the test fails if the engine changes format, so regressions are caught before production.

**Given** a query longer than the configured maximum length
**When** it is sent
**Then** it is clamped before calling the engine.

**Given** a response with multiple sources
**When** parsing the SSE
**Then** the `sources[]` array preserves citation order so it maps correctly to the citation UI.

**Given** the documented contract does not match the real engine format
**When** tests are written and docs are fixed
**Then** the contract test and all related docs reflect the real wire format, not the outdated documentation
**And** any dead parser branch is removed or clearly marked as defensive-only
**And** tests are driven by the real format, not the outdated docs.

**Given** the upstream engine provides a shared golden SSE contract fixture
**When** writing Nowing's contract tests
**Then** Nowing reuses or imports that fixture instead of creating a second one
**And** the team proposes a shared golden JSON export that both sides consume.

_Implementation hints (not AC):_
- The current query clamp limit is `MAX_QUERY_LENGTH = 500`.
- The real SSE format is data-only frames with `type` inside JSON; terminal marker is `{"type":"done"}`; there is no `event:` or `data: [DONE]` line.
- Patches apply RFC6902 JSON Patch to `/data` inside the block.
- ChainLens issue `42-2` already has `apps/api/src/search/__tests__/fixtures/nowing-sse-parser.ts`, a mirror parser using `rfc6902 applyPatch`; reuse or sync with it.
- Remove or mark as defensive-only the dead `event:` branch in `_parse_sse`.
- Update PRD §4.9 FR-24, `AD-15`, and SCP §3 to match the real SSE format.

_FR-24 · AD-15 · OQ-7(1)+(4). Files: `tests/unit/capabilities/chainlens/research/test_executor.py`, `app/capabilities/chainlens/research/executor.py` (gỡ nhánh `event:`), PRD §4.9, `AD-15`. **Đối ứng ChainLens:** `42-2`._

### Story 9.2: Deep-Research Cost Metering
As a PO định giá cloud,
I want cost mỗi deep-research call được ghi theo **cost thật engine báo về**, không theo hằng số env,
So that pricing/subscription có cost basis thật thay vì phỏng đoán sai 2–3×.

_Implementation context (not AC — verified 2026-08-05):_ The current flat rate under-meters quality/deep modes by 2.1–3.3×. Nowing parser now reads `costDollars`, `estimated`, `resolvedMode` (top-level canonical, with `usage.resolvedMode` as mirror/fallback), `promptTokens`, `completionTokens`, `totalTokens`, and `model` from the terminal `done` frame. ChainLens 42-1 emits writer-only `costDollars` with `estimated: true`; ChainLens 34.1 (in-progress, target 2026-08-19) will emit full-pipeline cost with `estimated: false`. Golden fixtures `sse-done-estimated-2026-08-05.json` and `sse-done-actual-2026-08-05.json` are in `nowing_backend/tests/unit/capabilities/chainlens/research/fixtures/` and covered by contract tests.

**Acceptance Criteria:**

**Given** the engine reports a real `costDollars` value in the terminal SSE event
**When** a deep-research call completes
**Then** the executor records a usage entry for the call with the call scope (workspace, user, thread) and the real cost
**And** the executor records `cost_basis`, `resolved_mode`, `model`, `tokens_total`, `tokens_prompt`, and `tokens_completion`
**And** the wallet is debited using that real cost.

**Given** the engine does not emit a cost (old version or error)
**When** the call completes
**Then** the executor falls back to a configured flat micros-per-call rate and logs a warning
**And** the flat billing unit is no longer treated as the source of truth.

**Given** real cost data exists
**When** querying aggregate usage
**Then** cost per call by mode and fallback rate are measurable, and the data feeds the usage dashboard when available.

**Given** the engine reports `costDollars` with `estimated: true`
**When** the call completes
**Then** the executor records `cost_basis = "estimated"` and does not treat the number as final for pricing decisions.

**Given** the engine reports `costDollars` with `estimated: false` (ChainLens 34.1)
**When** the call completes
**Then** the executor records `cost_basis = "actual"` and uses it for wallet debit and pricing analysis.

**Given** real cost data is not yet available
**When** someone proposes finalizing subscription pricing
**Then** the proposal is blocked until 9.2 and 8.7 provide real numbers.

_Implementation hints (not AC):_
- The current flat rate is `CHAINLENS_QUERY_MICROS_PER_CALL = 5000` in `app/config/__init__.py`; it under-meters quality/deep modes 2.1–3.3×.
- Fields to update: parse `costDollars` from the terminal SSE event; write `TokenUsage.usage_type="deep_research"` with `workspace_id`/`user_id`/`thread_id`; debit wallet via `app/capabilities/core/billing.py`.
- Deprecate `BillingUnit.CHAINLENS_QUERY` as the source of truth.

_FR-37 · AD-8(amended) · AD-15 · SM-11a · OQ-7(3). Files: `app/capabilities/chainlens/research/executor.py`, `app/capabilities/core/billing.py`, `app/capabilities/core/types.py`, `app/services/token_tracking_service.py`._

### Story 9.3: Latency Budget & State A→B Gate
As a product owner,
I want đo latency deep-research **từ phía Nowing** và có đường async deliverable làm sàn,
So that không cược vào giả định latency theo chiều nào, và biết đúng lúc nào được bật sync chat-mode.

**Bối cảnh:** baseline ChainLens cuối (2026-07-18) FAIL (Ask 57–136s, quality 198s) **nhưng có thể stale** — `ADR-DEEP-RESEARCH-SPEED` phases 1-7 đã ship mà `20-0`/`20-8` chưa đo lại. Trạng thái đúng = **"chưa biết"**. Lộ trình giảm latency: ChainLens `43-1` (GATE 0) → `43-2` planner-DAG + `43-5` cache hit-rate. **Không** phụ thuộc owned index (Epic 26, `AD-DEFER-7`).

**Acceptance Criteria:**

**Given** deep research chạy qua Nowing
**When** hoàn tất hoặc fail
**Then** Nowing ghi p50/p95 latency **per mode** từ phía mình (SM-11b) + fallback rate (SM-11c) — không chờ engine tự báo.

> **✅ Thu hẹp theo `AD-17` (2026-07-25, giải readiness U-1/U-2).** **Cải chính:** hạ tầng async **đã có end-to-end** — `?mode=async` → 202 + `X-Run-Id`, SSE `GET .../runs/{id}/events`, ring buffer replay 500 event, cancel, history; và **web đã có typed client** (`scrapers-api.service.ts:68`). `chainlens.research` **đã nằm sau door đó**. ⇒ Story này **KHÔNG xây flow mới**, chỉ làm 3 việc còn thiếu thật (dưới) + đo lường + ngưỡng.
> **U-2 chốt:** delivery đi **SSE**; **KHÔNG** thêm `runs` vào `ZERO_PUBLICATION` (bảng log lớn, TTL 30 ngày, `output_text` JSONL — `AD-5` giữ nguyên phạm vi).

**Given** State A và async door đã tồn tại
**When** user/agent yêu cầu deep research
**Then** dùng **đúng door sẵn có** (`?mode=async` + SSE `runs/{id}/events`) — không tạo bảng job mới, không tạo endpoint progress mới.

**Given** `run_event_bus` hiện **single-process** (`events.py` tự ghi: *"a multi-worker deployment needs Redis pub/sub … behind this same interface"*)
**When** API chạy nhiều replica/worker
**Then** đặt **Redis pub/sub** sau **cùng interface** `run_event_bus` (Redis đã có cho Celery, `AD-4`); **không đổi call-site**
**And** có test: client tail SSE ở replica A **thấy được** event của run chạy ở replica B
**And** đây là **tiền đề trước khi bật deep-research async trên môi trường nhiều replica** — thiếu nó thì mất event **im lặng, không lỗi**.

**Given** agent door hiện **SYNC** (`app/capabilities/core/access/agent.py` gọi executor inline, không có `mode`)
**When** agent gọi deep research trong một chat turn
**Then** agent **submit rồi trả về** `run_id` + thông báo đang chạy; chat turn kết thúc, **không** chặn tới 300s
**And** đây là **phần khó nhất của story này** — transport đã xong, chỗ block nằm ở agent door.

**Given** `run.finished` chỉ là event trên bus (grep `Notification|notify` trong `rest.py`/`runs.py` = 0 hit) và kết quả nằm trong `runs.output_text` (TTL 30 ngày)
**When** một deep research hoàn tất
**Then** emit `Notification` (bảng `notifications` đã có ở `app/notifications/persistence.py` và **đã nằm trong `ZERO_PUBLICATION`** → realtime sẵn)
**And** nếu user yêu cầu, persist kết quả thành **deliverable hạng nhất**, không dựa vào TTL của `runs`.

**Given** mode default hiện là `quality` (D3: đổi sang `balanced`)
**When** apply đổi default
**Then** `balanced` là default; `quality` là opt-in tường minh (deep-research/deliverable request)
**And** validate chất lượng trên `nowing_evals`; nếu hồi quy đáng kể → revert `quality` và **ghi lại lý do**
**And** reversible qua env var.

**Given** `DEEP_RESEARCH_SYNC_CHAT_MODE_ENABLED` is off
**When** agent or REST requests deep research
**Then** `chainlens.research` is forced to async mode; sync requests are rejected or downgraded.

**Given** State B conditions are met
**When** enabling sync chat-mode
**Then** enable only behind `DEEP_RESEARCH_SYNC_CHAT_MODE_ENABLED`, keep async path intact, and allow sync only for `speed`/`balanced` modes; `quality`/`deep-research`/`deep-reasoning` remain async-only.

**Given** ChainLens 34.1 full-pipeline cost telemetry (target 2026-08-19), a rerun of 29-5 with `deepseek-v3.2`, and a clean Nowing e2e benchmark
**When** p95 `balanced` latency is ≤ 30s and cost per mode is within 2× of PRD targets or async-only is documented
**Then** PO may ratify State B and flip the feature flag.

**Deliverable tài liệu (không phải AC — sửa readiness Q-5):** story này **xuất ra** một quyết định ngưỡng p95 + định nghĩa cổng A→B, ghi vào NFR-9. Trước đây điều này bị viết thành AC (*"Then định nghĩa ngưỡng cụ thể"*) → AC tự tham chiếu, không verify được. Ngưỡng vẫn phải đặt **sau** khi có baseline đo được (kỷ luật đúng: không đặt ngưỡng trước khi đo — đó là lỗi của NFR6 phía ChainLens); nhưng nó là *sản phẩm đầu ra*, không phải *tiêu chí nghiệm thu*.

> **✅ Cải chính U-3 (2026-07-25, sau khi verify code ChainLens — OQ-7 câu 4 đã RÚT).** Readiness ghi *"progress chỉ có 2 event, phải chờ engine emit thêm"*. **Sai.** ChainLens **đã emit progress từ trước**: `api.ts:414` (`requestAcceptedAt`, `firstProgressAt`) · `api.ts:1298` (`+evidenceReadyAt`) · `api.ts:221` (`+firstFactualChunkAt`) · `api.ts:1299` (`evidence_ready` kèm `sources`) · cộng `synthesizing`, `heartbeat`. **Parser Nowing bỏ hết** — `_parse_sse` chỉ dispatch 4 type (`error`/`done`/`block`/`updateBlock`), block chỉ đọc `text` + `source`. ⇒ **Không chờ ChainLens.** Đây là việc của story này.

**Given** ChainLens đã emit `{type:'progress', requestAcceptedAt, firstProgressAt, evidenceReadyAt?, firstFactualChunkAt?}`, `{type:'evidence_ready', sources}`, `{type:'synthesizing'}`
**When** Nowing parse SSE
**Then** map các event đó sang `emit_progress(phase, message)` để chúng chảy vào `run_event_bus` (`AD-17`) và tới UI
**And** UX progress-first có nội dung thật để hiển thị, không phải *"Researching…"* rồi đứng im vài phút
**And** `firstFactualChunkAt` dùng làm mốc TTFB đo được cho SM-11b.

> **🆕 Extend 2026-08-08 (SCP `sprint-change-proposal-2026-08-08.md`):** Story 9.3 built async door + notification nhưng **result + citations không flow back to chat thread**. `run.finished` event chỉ chứa metadata (`run_id`, `status`, `item_count`) — không chứa output hay `sources[]`. Chat streaming flow (`event_relay.py`) **không subscribe `run_event_bus`**. Khi async research hoàn tất (57-198s), user phải navigate runs page để xem result — FR-24 "câu trả lời tổng hợp có trích dẫn" **VIOLATED** cho async mode. Append ACs dưới đây.

**Acceptance Criteria (appended 2026-08-08 — Async research result + citation delivery to chat):**

**Given** an async ChainLens research run completes successfully, **When** `run.finished` fires, **Then** the research answer + sources[] are delivered back to the originating chat thread as a new assistant message with `[citation:url]` markers.
**Given** the async run was initiated from a chat turn, **When** it completes, **Then** the user sees the synthesized answer with clickable URL citation chips in the chat thread (not just the notifications bell).
**Given** the async run fails or degrades, **When** `run.finished` fires with `status=error`, **Then** a message appears in the chat thread explaining the failure with the `next_action` guidance.
**Given** the user has closed the chat tab, **When** the async run completes, **Then** the notification (existing `notifications` table) includes `run_id` + `thread_id` so the user can navigate to the result.
**And** the existing async door (`?mode=async` → 202 + SSE `runs/{id}/events`) continues to work unchanged for REST API callers.
**And** `WEB_RESULT` citations are registered from `ResearchOutput.sources[]` when the result is delivered (reuse `register_web_citations()` from Story 3.15 extension).

**Kỹ thuật (appended):** design decision needed — 3 options: (A) chat streaming subscribes to `run_event_bus` for run_ids started during the turn; (B) notification → frontend fetches run detail → renders inline (recommended — robust when tab closed, reuses notification infra); (C) agent "resume" turn when run completes (best UX but extra LLM call). AD-17 amendment needed: add piece (c) to "Three Missing Pieces" — deliver result + WEB_RESULT citations back to chat thread.

**Given** parser hiện bỏ im lặng mọi `type` không biết
**When** thêm mapping
**Then** giữ nguyên tính **forgiving** — `type` lạ vẫn bỏ qua, không raise (để ChainLens ship event mới mà không làm vỡ Nowing).

_NFR-9 · **`AD-17`** · FR-24(mode default, D3) · SM-11b/c · AD-4 (Redis) · AD-5 (giữ nguyên — `runs` không vào Zero). Tiền đề UX: `ux-designs/` chỉ có scaffold rỗng → cần UX spec async/progress-first trước khi build UI deep-research._

### Story 9.4: Docs
As an OSS user / self-hoster,
I want docs nói rõ Nowing là sản phẩm, deep research là năng lực hosted, và Nowing dùng được mà không có nó,
So that tôi không cài xong mới phát hiện một tính năng vỡ.

> **⚠️ AC đã sửa 2026-07-25 theo D5.** Bản trước ghi *"docs hướng dẫn self-host chạy ChainLens hoặc chấp nhận degradation"* — **sai**: engine closed-source nên self-host **không thể chạy nó**. Docs phải nói deep research là **năng lực cloud** (Phase 1), không phải một biến môi trường cần cấu hình.

**Acceptance Criteria:**

**Given** README/`docs/` hiện pre-pivot và không nói gì về ranh giới
**When** sync
**Then** có mục **Nowing = sản phẩm** + **deep research chạy trên hosted engine của Nowing**
**And** gọi engine là *"Nowing's hosted deep-research engine"* — **KHÔNG** nêu tên ChainLens ở bất kỳ tài liệu công khai nào (NG-3, D5)
**And** nêu **non-goals** (NG-1 không bán research data / không owned index; NG-2 không parity consumer).

**Given** ranh giới OSS/Cloud (D5)
**When** người self-host đọc README
**Then** có **bảng feature self-host vs cloud** ghi thẳng: deep open-web research là năng lực cloud (Phase 1)
**And** `docker/` + `.env.example` nói rõ Nowing chạy đầy đủ **không cần** engine; nếu không cấu hình thì deep research trả `engine_unavailable` (FR-38)
**And** không có hướng dẫn nào ngụ ý self-host tự dựng được engine.

**Given** repo dùng dual-license (`AD-16`): Apache-2.0 cho core, **BSL 1.1** cho `nowing_backend/app/proprietary/**`
**When** viết README/landing/docs
**Then** **KHÔNG** gọi cả sản phẩm là "open source" — BSL tự tuyên bố không phải OSS; dùng *"Apache-2.0 core + BSL 1.1 crawler engine"*
**And** nói rõ BSL cho phép production use nhưng cấm bán lại dạng hosted/managed service — kể thẳng, không lấp liếm.

**Given** luật messaging ở `briefs/brief-Nowing-2026-07-25/brief.md` §7
**When** viết README/landing
**Then** copy tuân thủ bảng NÓI/KHÔNG NÓI: chỉ tiếng Anh · không gọi tên đối thủ · không dẫn bằng "citations" · không định vị VN/tiếng Việt · không nêu tên engine.

_OQ-6(mở rộng) · AR-10 · FR-38 · D5 · NG-1/2/3. Phối hợp với Story 8.10 (vision sync) — nên làm cùng một lượt. Nguồn copy: `briefs/brief-Nowing-2026-07-25/brief.md` §1, §5.1, §7, §8._

### Story 9.5: Metered Deep-Research Endpoint cho Self-Host
As a self-hoster,
I want trả tiền theo call để dùng deep research trên bản self-host,
So that tôi không phải chuyển sang cloud chỉ vì một năng lực.

> **Trạng thái: deferred.** Đây là **Phase 2** của D5. Mở khi (a) có số self-host thật, và (b) story `9.2` cho số cost để định giá. Không build trước hai điều đó.
>
> **Approval criteria (readiness audit 2026-08-08):** Story 9.5 requires a new SCP before dev can start. SCP must address: (1) self-host demand evidence (≥5 self-host instances requesting deep research), (2) pricing model (metered per-call vs subscription), (3) abuse prevention design, (4) revenue attribution to Nowing Cloud vs engine. Without SCP approval, this story remains deferred indefinitely.
>
> **Dependency note:** Story 9.5 requires Story 9.6 (Memory Provenance & Re-Validation) provenance recipe for any metered deep-research output that must be traceable and re-validated. This is a hard dependency, but 9.5 remains deferred until the SCP is approved.

**Acceptance Criteria (nháp — cần SCP phê duyệt trước khi dev):**

**Given** Phase 2 được phê duyệt
**When** self-host gọi deep research
**Then** request đi theo đường `self-host Nowing → Nowing Cloud API (metered, key theo account) → engine (vẫn 1 service key)`
**And** **CẤM** `self-host → engine trực tiếp` — cách đó biến engine thành public multi-tenant SaaS có end-user auth, phá `ADR-CHAINLENS-AS-NOWING-MICROSERVICE` §4/§5 và SCP v4 de-scope
**And** metering/quota/chống abuse nằm ở Nowing Cloud (tái dụng account + credit wallet, `AD-8`), không nằm ở engine.

**Given** self-host không có key Nowing Cloud
**When** gọi deep research
**Then** hành vi giữ nguyên như Phase 1 — `engine_unavailable`, không hard-fail (FR-38).

_D5 · AD-15 · AD-8 · FR-37/FR-38. **Đã loại (không mở lại mà không có SCP mới):** phát hành binary/Docker closed-source của engine._

> **✅ Gộp story 2026-08-05 (readiness fix):** `9.6a` và `9.6b` được gộp thành story 9.6 duy nhất — provenance recipe và re-validation API là hai nhóm AC trong cùng một story, không còn forward dependency.

### Story 9.6: Memory Provenance & Re-Validation
As an agent hoặc người dùng,
I want memories created from scraped data to be traceable and re-executable,
So that the system knows when a fact is stale instead of returning outdated information with a citation.

> **Đây là tiền đề của differentiator "memory có nguồn sống, tự re-validate"** — thứ phân biệt Nowing sau khi "memory có citation" thành table-stakes (5 bên ship trong 90 ngày, xem brief §4). Nền tảng đắt nhất **đã có**: `Run` lưu `capability` + `input` JSONB nên re-execute được chính xác. Chỉ bị chặn ở 3 chỗ nhỏ.

**Vấn đề (verified 2026-07-25):**
1. `Memory.source_id` = `Integer` (`db.py:2077`) vs `Run.id` = `UUID` (`db.py:3155`) → không lưu được link
2. Không có code nào ghi `MemorySourceType.SCRAPER_RUN` — enum khai báo ở `db.py:572` rồi bỏ đó
3. `RUNS_RETENTION_DAYS = 30` (`capabilities/core/runs.py:33`) → re-validate hỏng sau một tháng

> **✅ Quyết định kiến trúc đã chốt — `AD-11.1` (2026-07-25, giải readiness Q-2).** AC trước đây chứa *"chọn một trong hai, ghi lý do trong ADR"* → không testable, dev không biết verify gì. Nay đã chốt: **`Memory` tự chứa recipe**; **KHÔNG** dùng retention có điều kiện cho `runs`.

**Acceptance Criteria (provenance recipe):**

**Given** `Memory.source_id` là Integer (`db.py:2077`) vs `Run.id` = UUID (`db.py:3155`)
**When** thêm khả năng re-validate
**Then** `Memory` có **`source_capability`** (String), **`source_input`** (JSONB), **`source_run_id`** (UUID nullable, **không FK cứng** — `Run` được phép biến mất)
**And** `Memory.source_id` (Integer) **giữ nguyên** cho nguồn `document`/`chat_message` — không đổi kiểu cột đó
**And** có migration + test không hồi quy cho hai nguồn cũ.

**Given** auto-extract chạy trên một chat turn có kết quả scrape
**When** tạo memory từ đó
**Then** set `source_type = SCRAPER_RUN` + **sao chép** `capability` và `input` từ `Run` vào `Memory` + ghi `source_run_id`.

**Given** `RUNS_RETENTION_DAYS = 30` và cleanup cơ hội `_maybe_cleanup`
**When** `Run` bị xoá sau 30 ngày
**Then** memory tham chiếu nó **vẫn re-validate được** (đã có recipe riêng)
**And** cleanup `runs` **KHÔNG** được sửa thành có điều kiện — không join sang `memories`.

**Given** `source_input` là snapshot bất biến
**When** ai đó muốn đổi truy vấn
**Then** tạo memory mới, **không** mutate recipe cũ (mutate làm "re-validate" mất nghĩa).

**Acceptance Criteria (re-validation API):**

**Given** một memory có `source_capability` + `source_input`
**When** gọi `revalidate(memory_id)`
**Then** chạy lại capability với input đó → so sánh kết quả với `content`
**And** nếu khớp → cập nhật timestamp "last verified"; nếu lệch → hạ `confidence` **và** tạo `MemoryVersion` ghi lại thay đổi
**And** **không** tự động xoá memory cũ (giữ kỷ luật FR-34 — không xoá cứng).

**Given** memory nguồn `document`/`chat_message` (không có recipe)
**When** gọi `revalidate`
**Then** trả trạng thái tường minh "không re-validate được cho nguồn này", **không** lỗi 500.

**Given** re-validate gọi lại một capability có phí
**When** chạy
**Then** chi phí được meter như một capability call bình thường (`AD-8`) — không có đường tính phí ẩn.

**Given** `Run` gốc đã bị xoá sau 30 ngày
**When** gọi `revalidate`
**Then** vẫn chạy được (recipe nằm trong `Memory` theo `AD-11.1`)

_FR-39 · **`AD-11.1`** · FR-34 · AD-8. **Ưu tiên:** không chặn launch, nhưng **P0 nếu muốn kể câu chuyện re-validation** — xem brief §4, §8, §12 H-3._

### Story 9.6-followup: Re-Validation Hardening
As a platform engineer,
I want revalidation có DB constraint + concurrent safety + output limits + test robustness,
So that confidence không corrupt và revalidation robust dưới load.

**Acceptance Criteria:**
**Given** a memory row whose `confidence` is being updated,
**When** the value is persisted,
**Then** the database CHECK constraint enforces `confidence` in the range `[0.1, 1.0]` and a new Alembic migration applies that constraint without data loss.

**Given** two re-validation requests for the same `memory_id` arrive at the same time,
**When** both attempt to update the memory,
**Then** the code uses `SELECT FOR UPDATE` (or an equivalent atomic path) so one wins and the other waits, and no duplicate `MemoryVersion` rows are created.

**Given** a capability re-execution produces an output larger than the configured `REVALIDATION_OUTPUT_MAX_BYTES` (default 100KB),
**When** the re-validator compares it with the stored content,
**Then** it truncates both sides to the same byte limit before comparison and logs a `revalidation_truncated` warning.

**Given** `tests/unit/memory/test_memory_revalidation.py` exercises a failure path,
**When** the test runs,
**Then** it asserts the mock capability executor was called at least once and the memory `confidence` is decreased, but no unhandled exception is raised.

_Source: code review defer items từ 9-6b. Priority: P2. Effort: 2-3 days. Trigger: khi có automated revalidation._

### Story 9.6c: Memory Provenance End-to-End Revalidation Gate

As a platform engineer,
I want an E2E gate proving every scraper-derived memory carries a self-contained recipe and can be re-validated after its source `Run` is gone,
So that `AD-11.1` / `FR-39` is not silently regressed.

**Acceptance Criteria:**

**Given** a scraper run produces a memory,
**When** the memory is created,
**Then** `source_type = SCRAPER_RUN`, `source_run_id`, `source_capability`, and `source_input` are populated from the `Run`.

**Given** a memory created from a run 31 days ago whose `Run` row has been cleaned up,
**When** `POST /workspaces/{id}/memories/{memory_id}/revalidate` is called,
**Then** the capability re-executes using only `source_capability` + `source_input`; the call succeeds and updates `confidence` or creates a `MemoryVersion`.

**Given** a memory with `source_type` other than `SCRAPER_RUN` and no recipe,
**When** revalidate is called,
**Then** it returns `not_revalidatable` with 422, not 500.

**Given** a re-validate call completes,
**When** metering is checked,
**Then** it is charged as a normal capability call via `charge_capability` (`AD-8`).
**Given** `Run` source bị thiếu và `source_capability`/`source_input` rỗng hoặc invalid, **When** `POST /workspaces/{id}/memories/{memory_id}/revalidate` được gọi, **Then** nó trả `not_revalidatable` với 422, không 500.

_Governed by `AD-11.1`, `FR-39`, `AD-8`._
---

## Epic 10: Connector & Scraper Expansion
### Story 10.1: Batdongsan.com.vn Scraper

As a real-estate researcher or investor in Vietnam,
I want to scrape property listings from batdongsan.com.vn,
So that I can track market trends, prices, supply, and locations in my workspace.

**Acceptance Criteria:**
**Given** a valid batdongsan.com.vn mobile API request, **When** the scraper receives an obfuscated response, **Then** it decodes the response into a typed listing list with standard fields (`listing_id`, `title`, `price`, `area`, `location`, `district`, `city`, `post_date`, `thumbnail_url`, `detail_url`, `phone`, `phone_display`).

**Given** a listing detail page with authenticated cookies, **When** the scraper fetches the phone number, **Then** it returns the full `phone` number and keeps the session valid for the token lifetime.

**Given** a scraping job, **When** pagination, `max_pages`/`max_items`, or a 0.5s/proxy rate limit is applied, **Then** the system respects those limits and returns results without hard-failing.

**Given** the upstream API returns an unexpected shape, rate limit, or decode error, **When** the scraper handles it, **Then** it returns `degraded=true` with a clear reason and does not crash.

**Given** a listing is successfully scraped, **When** billing is recorded, **Then** each listing is billed via the appropriate usage unit and the capability is exposed through REST, agent, and MCP interfaces.

**Given** an admin user pastes JSON cookies on the scraper-accounts page, **When** the system processes them, **Then** it extracts the bearer token automatically, persists the account, and supports session renewal capture.

_Implementation hints (not AC):_ Decode pipeline is `gzip → base64 → nibble-swap → Latin-1 JSON`. Phone unmask uses `AsyncStealthySession` + `DecryptPhone` XHR and pre-warms `/dang-nhap` before `con.ses.id` expires. Billing unit is `BATDONGSAN_ITEM`. Session capture can use `scripts/capture_batdongsan_session.py` with CDP or headed Playwright. Add `app/proprietary/platforms/batdongsan/` (BSL 1.1) for fetcher/parser and `app/capabilities/batdongsan/scrape/` (Apache-2.0) for capability/executor/definition, following the `reddit.scrape` pattern.

_FR-6 · AD-3 · AD-16 · AD-19 · `technical-batdongsan-scraper-research-2026-08-02.md`._

### Story 10.2: Chotot.vn / Nhà Tốt Scraper

As a real-estate researcher or investor in Vietnam,
I want to scrape property listings from `chotot.com` (Nhà Tốt),
So that I can cross-compare classified listings with batdongsan.com.vn and identify real market prices.

**Acceptance Criteria:**
**Given** a Chotot Nhà Tốt category URL (`nha-dat`, `ban-can-ho`, `ban-nha-rieng`, `cho-thue`), **When** the scraper runs, **Then** it returns a typed listing list with `listing_id`, `title`, `price`, `area`, `location`, `district`, `city`, `post_date`, `thumbnail_url`, `detail_url`, `seller_type`.

**Given** a JS-rendered page or anti-bot challenge, **When** the scraper encounters it, **Then** it uses a headless browser, retries with proxy rotation on block, and returns `degraded=true` with reason on CAPTCHA or layout change without hard-failing.

**Given** a scraping job with pagination settings, **When** `max_pages`/`max_items` or a 1s/proxy rate limit is configured, **Then** the system respects those limits and returns results.

**Given** a listing is successfully scraped, **When** billing is recorded, **Then** each listing is billed via `CHOTOT_BDS_ITEM` and the capability is exposed through REST, agent, and MCP interfaces.

**Kỹ thuật (không phải AC):** thêm `app/proprietary/platforms/chotot/` (BSL 1.1) cho fetcher/parser và `app/capabilities/chotot/scrape/` (Apache-2.0) cho capability/executor/definition, theo pattern `reddit.scrape`.

_FR-6 · AD-3 · AD-16 · AD-19 · `market-vietnam-real-estate-research-data-scraping-landscape-research-2026-08-03.md`._

### Story 10.3: Muaban.net BĐS Scraper

As a real-estate researcher or investor in Vietnam,
I want to scrape property listings from `muaban.net` (mục BĐS),
So that I can broaden cross-compare coverage beyond batdongsan and chotot.

**Acceptance Criteria:**
**Given** a Muaban BĐS category URL (`nha-dat` bán/cho thuê, căn hộ, nhà riêng, đất), **When** the scraper runs, **Then** it returns a typed listing list with `listing_id`, `title`, `price`, `area`, `location`, `district`, `city`, `post_date`, `thumbnail_url`, `detail_url`, `seller_type`.

**Given** sub-category and region pagination, **When** the scraper paginates, **Then** it handles sub-category + region pages and reuses anti-bot patterns from the chotot scraper where applicable.

**Given** a scraping job with pagination settings, **When** `max_pages`/`max_items` or a 1s/proxy rate limit is configured, **Then** the system respects those limits and returns results.

**Given** an upstream block, layout change, or decode error, **When** the scraper handles it, **Then** it returns `degraded=true` with a clear reason and does not hard-fail.

**Given** a listing is successfully scraped, **When** billing is recorded, **Then** each listing is billed via `MUABAN_BDS_ITEM` and the capability is exposed through REST, agent, and MCP interfaces.

**Kỹ thuật (không phải AC):** thêm `app/proprietary/platforms/muaban/` (BSL 1.1) cho fetcher/parser và `app/capabilities/muaban/scrape/` (Apache-2.0) cho capability/executor/definition.

_FR-6 · AD-3 · AD-16 · AD-19 · `market-vietnam-real-estate-research-data-scraping-landscape-research-2026-08-03.md`._

### Story 10.4: Vietnam BĐS Listing Aggregator & Cross-Source Trust Score

As a real-estate researcher,
I want the system to merge and score listings from multiple Vietnamese BĐS sources,
So that I can trust the price and detect fake/duplicate listings.

**Acceptance Criteria:**
**Given** listings from `batdongsan`, `chotot`, `muaban` and future P1/P2 sources, **When** the aggregator runs, **Then** it normalizes them into a common schema.

**Given** a group of normalized listings for the same property, **When** the aggregator computes `confidence_score`, **Then** the score reflects source authority, number of matching sources, `post_date`, and price similarity.

**Given** two listings with the same address or title but price difference greater than 20%, **When** the aggregator compares them, **Then** it flags a conflict for review.

**Given** duplicate listings across sources, **When** the aggregator deduplicates, **Then** it matches by phone, normalized address, or image hash and keeps a single merged record with provenance.

**Given** `N` listings are scraped and normalized to `Chunk[]`, **When** the batch is ready, **Then** Nowing calls `POST /v1/ingest/scraper` on `chainlens-research` with `source: 'nowing_scraper'` and returns `ingestJobId` to the user/run.

**Given** duplicate listings and confidence scores, **When** the aggregator sends normalized `Chunk[]` to `chainlens-research`, **Then** deduplication and confidence metadata (`source_count`, `confidence_score`, `conflict_flags`) are returned as chunk metadata and are not stored in Nowing `Memory`/`ResearchThread` as a search corpus.
**Given** một nguồn (`batdongsan`, `chotot`, `muaban`) trả về 403/429/5xx hoặc listing set rỗng, **When** aggregator chạy, **Then** kết quả `degraded=true` với `degradation_reasons` và các source còn lại vẫn được ingest.

**Kỹ thuật (không phải AC):** thêm `app/services/bds_aggregator/` để normalize/dedupe listings rồi gửi `Chunk[]` tới `chainlens-research` qua `POST /v1/ingest/scraper`; không mở rộng `Memory`/`ResearchThread` để lưu aggregated listing làm search corpus.
_FR-6 · FR-32 · FR-39 · AD-11.1 · `market-vietnam-real-estate-data-scraping-landscape-research-2026-08-03.md`._

### Story 10.5: Anti-Bot / CAPTCHA Screenshot Escalation

As a scraper operator,
I want CAPTCHA or anti-bot blocks to be captured as a screenshot and surfaced in the Inbox for human review,
So that we can audit blocks and decide whether to rotate credentials, proxy, or rate-limit.

**Acceptance Criteria:**

**Given** a scraper fetcher detects a CAPTCHA/anti-bot challenge (HTTP 403/429 with challenge page, HTML containing "captcha", "robot check", or known anti-bot markers),
**When** the capability executor handles the failure,
**Then** it captures a screenshot of the page, uploads it to durable storage, and creates an `InboxItem` with kind `anti_bot_escalation`, linking the run id, capability, and screenshot URL.

**Given** the `InboxItem` is created,
**When** an admin opens the Inbox,
**Then** they see the item with metadata (domain, capability, timestamp, screenshot thumbnail, run id) and can mark it resolved/retry.

**Given** a scraper hits an anti-bot escalation,
**When** the capability returns to the user/agent,
**Then** it returns `degraded=true` with a clear `reason` and `next_action` guidance, and does not crash or silently return empty.

**Given** the screenshot storage is unavailable,
**When** the escalation occurs,
**Then** the Inbox item is still created without the screenshot, and a counter `anti_bot_screenshot_failure` is emitted.

_Governed by `AD-19`, `AD-3`, `AD-16`._

### Story 10.6: Chợ Tốt Multi-Category Scraper

As a researcher using the Chợ Tốt scraper,
I want to scrape listings from any major vertical (`xe cộ`, `điện tử`, `việc làm`, `đồ gia dụng`, `vật nuôi`, `dịch vụ`, `thời trang`, v.v.) in addition to real estate,
So that one scraper foundation returns typed, useful data for each category instead of a BĐS-shaped record full of nulls.

**Acceptance Criteria:**
**Given** the existing Chợ Tốt BĐS scraper uses `gateway.chotot.com/v1/public/ad-listing` with `cg` and `st` parameters,
**When** Story 10.6 is complete,
**Then** the fetcher supports a `category` input that maps to the correct `cg`, `st`, and detail URL origin for each vertical, and the BĐS `property_type` mapping keeps working.

**Given** public `cg` codes for each vertical (`2010/2020` BĐS, `4010/4020` vehicles, `5000` electronics, `7000` home goods, `9000` fashion, v.v.),
**When** the mapping module is loaded,
**Then** it exposes a deterministic lookup from stable slugs (`cars`, `motorbikes`, `electronics`, `jobs`, `home_goods`, `pets`, `fashion`, `services`) to `cg` and per-vertical `listing_type` default.

**Given** an unsupported category slug,
**When** the scraper runs,
**Then** it fails fast with `category_not_supported` and does not silently fall back to BĐS.

**Given** a listing is parsed,
**When** `detail_url` is built,
**Then** it uses the vertical's canonical origin (`nhatot.com`, `xe.chotot.com`, `vieclamtot.com`, `www.chotot.com`, v.v.) and `list_id` as `/{list_id}.htm` (best-effort; redirect acceptable), not hardcoded to `nhatot.com`.

**Given** the public `loadRegions` endpoint returns the shared region/area tree,
**When** the scraper resolves `city`/`district` for any supported category,
**Then** it reuses the existing `_resolve_region_v2` / `_resolve_area_v2` logic. A per-vertical region loader is added only if a real category proves the tree differs.

**Given** the current `ChototBdsListing` schema with BĐS-only fields (`area`, `rooms`, `floors`, `toilets`, `property_type`),
**When** Story 10.6 is complete,
**Then** there is a generic `ChototListing` schema with common fields plus a per-category `attributes: dict[str, Any]` bag for vertical-specific fields.

**Given** a vehicle ad from `xe.chotot.com`,
**When** it is parsed,
**Then** `attributes` includes `make`, `model`, `year`, `mileage`, `fuel_type`, `transmission`, `condition`, `vehicle_type` where present.

**Given** a job ad from `vieclamtot.com`,
**When** it is parsed,
**Then** `attributes` includes `salary_min`, `salary_max`, `salary_string`, `job_type`, `company_name`, `experience`, `education`, `benefits` where present.

**Given** an electronics / home goods / fashion ad,
**When** it is parsed,
**Then** `attributes` includes `brand`, `condition`, `warranty`, `accessories` where present; no BĐS-only fields are emitted as null.

**Given** the gateway returns an unmapped `cg`,
**When** the listing is parsed,
**Then** `parse_generic` captures fields into `attributes`, sets `category="unknown"`, and the executor marks the run `degraded` and does not bill the listing.

**Kỹ thuật (không phải AC):** Spike `cg`/`st`/region/detail URL/phone behavior; replace `_PROPERTY_TYPE_TO_CG` with `_CATEGORY_CONFIG` dict; refactor `scraper.py` to `scrape_chotot`; move `_build_detail_url`; update `schemas.py` with `ChototListing` and mark `ChototBdsListing` deprecated; implement lightweight parser dispatch (`parse_vehicle`, `parse_job`, `parse_general_goods`, `parse_generic`). Tests for mapping, parsers, and one live integration.

_See full story file: `implementation-artifacts/stories/10-6-chotot-multi-category-scraper.md`._

### Story 10.7: Chợ Tốt Multi-Category Capability and Billing

As a workspace owner,
I want a single `chotot.scrape` capability that accepts any supported category and bills per returned listing on the correct meter,
So that users can research Chợ Tốt vehicles, jobs, electronics, and goods without separate capabilities or mis-billed BĐS rates.

**Acceptance Criteria:**
**Given** the existing `chotot_bds.scrape` capability is registered with `BillingUnit.CHOTOT_BDS_ITEM`,
**When** Story 10.7 is complete,
**Then** a single `chotot.scrape` capability is registered with `category` as required input, and `chotot_bds.scrape` is kept as a deprecated alias.

**Given** `chotot.scrape` runs with `category=cars` and returns 12 listings,
**When** billing is recorded,
**Then** `TokenUsage.usage_type="chotot_item"`, `cost_micros = 12 × CHOTOT_SCRAPE_MICROS_PER_ITEM`, and `call_details` includes `category="cars"`.

**Given** `chotot.scrape` runs with `category=electronics` and returns 0 listings due to a block,
**When** the output is `degraded=true`,
**Then** `cost_micros=0` and `degradation_reason` is preserved.

**Given** `chotot.scrape` returns a listing with `category="unknown"`,
**When** billing is computed,
**Then** that listing is not counted and `degradation_reason="unknown_category"` is returned.

**Given** the pre-flight wallet gate `gate_capability`,
**When** `chotot.scrape` is called with `max_items=20` and `category=jobs`,
**Then** the gate reserves `20 × CHOTOT_SCRAPE_MICROS_PER_ITEM` micros.

**Given** existing `chotot_bds.scrape` consumers,
**When** the new capability is live,
**Then** `chotot_bds.scrape` keeps working for at least one release as an alias, with a deprecation note in the docs.

**Kỹ thuật (không phải AC):** Architecture decision recorded for single `chotot.scrape`; add `BillingUnit.CHOTOT_ITEM` and `CHOTOT_SCRAPE_MICROS_PER_ITEM` config; update `app/capabilities/core/billing.py`; register/alias in `definition.py`, `executor.py`, `schemas.py`; add docs and `.env.example`. Unit + integration + regression tests.

### Story 10.8: Spatial Planning & Land Zoning GIS

As a real estate researcher, investor, or appraiser,
I want to query land zoning classifications (`ONT`, `ODT`, `DGT`, `CX`) by GPS coordinates,
So that I can immediately verify if a property listing in Batdongsan/Chotot/Telegram is in a road expansion or public park planning zone.

**Acceptance Criteria:**
- **Given** spatial polygon dataset of Vietnam land zoning (Shapefile/GeoJSON in VN-2000 or WGS84), **When** ingested, **Then** geometry is validated with `ST_MakeValid()`, converted to WGS84 via `ST_Transform(geom, 4326)` or `pyproj`, subdivided with `ST_Subdivide()` for fast spatial indexing, and stored in `spatial_planning_zones` with unique constraint `(province, district, zone_code, polygon_hash)` and PostGIS GIST index on `polygon_geometry`.
- **Given** GPS coordinates (`latitude`, `longitude`), **When** calling `SpatialPlanningService.query_zoning(lat, lng)`, **Then** it validates coordinate bounds (`102.0 <= lng <= 109.5`, `8.5 <= lat <= 23.5`), constructs point `ST_SetSRID(ST_MakePoint(lng, lat), 4326)` (preserving `(X=lng, Y=lat)` ordering), and executes `ST_Intersects()`, returning zoning classification within $\le 10$ms; if outside mapped zones, falls back safely to `zone_code: "UNZONED"` with `status: "NO_PLANNING_RESTRICTION"`.
- **Given** property listings scraped from Batdongsan, Chotot, or Telegram, **When** geocoded, **Then** the system automatically enriches the listing with spatial zoning tags (`"Dính quy hoạch mở đường"` or `"100% Đất ở đô thị"`).
- **Given** an AI Agent session, **When** calling `realestate_check_zoning(lat, lng)`, **Then** spatial planning status and confidence level are returned.

**Validation & Testing:**
- Unit tests: `test_spatial_planning.py` (Coordinate ordering assertion `(lng, lat)`, VN-2000 reprojection).
- Integration test: `test_postgis_spatial_query.py` (PostGIS `ST_Intersects` query latency $\le 10$ms).
- Mutation gate target: `SpatialPlanningService` $\ge 85\%$ mutation score.

_AD-GIS-1 · AD-GIS-2 · AD-GIS-4 · AD-GIS-5 · AD-GIS-6 · Governed by `architecture-bds-planning-and-dkkd-2026-08-15`_

---

## Epic 11: Telegram Automation & Bot
### Story 11.1: Telegram Notification Foundation

As a user,
I want to enable or disable Telegram notifications for automation runs and receive a clear message with a deep link when a run completes or fails,
So that I can control whether Nowing messages me on Telegram and quickly review results without keeping the dashboard open.

**Acceptance Criteria:**
**Given** a user has an active `ExternalChatBinding` for Telegram, **When** they open User Settings, **Then** a Telegram notification toggle is visible.

**Given** the Telegram notification toggle, **When** a user turns it on or off, **Then** the preference persists immediately; off stops future Telegram notifications but still creates an in-app `Notification`.

**Given** an `AutomationRun` reaches `succeeded` or `failed`, **When** the run completes, **Then** the system creates an in-app `Notification` of type `automation_run_complete`.

**Given** the user has an active Telegram binding and the preference is enabled, **When** an `AutomationRun` completes, **Then** a Telegram message is sent within 30 seconds; if no binding or the preference is off, only the in-app notification is created.

**Given** a Telegram completion message, **When** it is generated, **Then** success messages start with `✅ Automation '<name>' finished successfully`, failure messages start with `❌ Automation '<name>' failed` and include the first error line, the automation name is bold, the status is highlighted, and a deep link to `/dashboard/{workspace_id}/automations/{automation_id}/runs/{run_id}` is included.

**Given** a long completion message, **When** it exceeds 4096 UTF-16 units, **Then** it is split into multiple parts with a summary and link in the first part, and `RetryAfter` is handled; delivery failure does not fail the automation run.

**Kỹ thuật (không phải AC):** Alembic migration thêm `notification_preferences` JSONB vào `User` (hoặc bảng riêng) (`AD-2`); endpoint `PATCH /api/v1/users/me/notification-preferences`; UI toggle trong `MessagingChannelsContent`; hook vào `app/automations/runtime/executor.py` sau `mark_succeeded`/`mark_failed`; dispatch gửi Telegram qua Celery task; reuse `NotificationService` + `TelegramAdapter` + `chunk_message` và rate-limit.

### Story 11.2: Telegram Write-Back, Builder UI & Chat Resolution

As an automation builder,
I want a "Send Telegram message" action that authors a custom message and automatically resolves the right bot and chat,
So that I can push results or alerts to Telegram without writing JSON or looking up chat IDs.

**Acceptance Criteria:**
**Given** the automation builder adds a "Send Telegram message" action, **When** the action is configured, **Then** it is registered as `write_back_telegram` with params `text`, optional `chat_id`, `parse_mode` (default `Markdown`), `reply_markup`, optional `account_id`, and `use_system_bot` (default `true`).

**Given** an action with `use_system_bot=true` and no `account_id`, **When** the step runs, **Then** it uses the system bot; if `use_system_bot=false` and `account_id` is missing, the step fails with a clear error.

**Given** a resolved bot account, **When** the step needs a default `chat_id`, **Then** it resolves from the automation creator's active `ExternalChatBinding` for that account; it fails clearly if no binding and no explicit `chat_id` are provided.

**Given** a message with invalid Markdown or malformed `reply_markup`, **When** the step sends it, **Then** it falls back to plain text or no keyboard, and the run continues based on `on_failure` config.

**Given** a missing bot token or chat ID, **When** the step runs, **Then** it fails with a clear error and the automation run continues according to `on_failure`.

**Given** the builder action list, **When** a user selects "Send Telegram message", **Then** the UI shows fields for text, chat ID hint, and parse mode; the action serializes as `write_back_telegram` / `writeBackParams` provider `telegram`.

**Kỹ thuật (không phải AC):** package `app/automations/actions/builtin/write_back_telegram/` (`definition.py`, `params.py`, `factory.py`, `invoke.py`); reuse `TelegramAdapter`; mở rộng `nowing_web/lib/automations/builder-schema.ts` và `app/dashboard/[workspace_id]/automations/components/builder/task-item.tsx`.

### Story 11.3: Telegram Interactive Bot & Commands

As a Telegram user,
I want inline keyboards and `/status`, `/run` commands so I can view runs and trigger automations directly from the chat,
So that I can take action without opening the dashboard.

**Acceptance Criteria:**
**Given** a bot message with an `inline_keyboard` in `reply_markup`, **When** `TelegramClient.send_message` or `edit_message` is called, **Then** `url` buttons open the URL and `callback_data` buttons trigger a `callback_query`.

**Given** a malformed `reply_markup`, **When** the bot sends or edits a message, **Then** it falls back to a message without keyboard and logs a warning.

**Given** an inbound `callback_query` or `inline_message_id`, **When** `TelegramAdapter.parse_inbound` processes it, **Then** the callback is persisted and dispatched by `inbox_processor`.

**Given** a `view_run:` callback, **When** it is dispatched, **Then** the bot fetches run details and edits or sends a message with the run status.

**Given** a `rerun:` callback, **When** it is dispatched, **Then** the bot triggers the automation and replies with a confirmation.

**Given** any callback query, **When** the bot finishes handling it, **Then** it calls `answerCallbackQuery` to remove the loading spinner.

**Given** a user sends `/status`, **When** the bot checks `Permission.AUTOMATIONS_READ`, **Then** it returns the latest run or "No recent runs".

**Given** a user sends `/run <name>`, **When** the bot checks `Permission.AUTOMATIONS_EXECUTE`, **Then** it triggers the automation and replies "Run started..."; if the name is missing it lists available automations; if the automation does not exist it replies "Automation '<name>' not found".

**Given** an inbound command or callback, **When** the bot resolves workspace context, **Then** it respects workspace visibility, permissions, and unpaired onboarding state.

**Kỹ thuật (không phải AC):** `TelegramClient` methods `answer_callback_query`, `edit_message_reply_markup`; `TelegramAdapter.edit_message` handles `inline:` peer prefix; `inbox_processor` callback dispatch; `app/gateway/telegram/commands.py` handlers; transient `AutomationTrigger(type=MANUAL)` + `launch_run`.

---

## Epic 20: Nowing Ecosystem Integration
### Story 20.4: Service-to-Service Auth + Cost Ledger Sync

As a platform engineer,
I want secure service-to-service auth and a shared cost envelope between Nowing and `chainlens-research`,
So that `chainlens-research` can meter usage and Nowing can bill the user.

**Acceptance Criteria:**

**Given** any `chainlens-research` internal endpoint call,
**When** the request leaves Nowing,
**Then** it carries a Bearer service token + `X-Correlation-Id` + `X-Workspace-Id` headers.

**Given** `chainlens-research` receives the request,
**When** validating,
**Then** it checks the service token against a shared secret; it rejects with `401` if missing/invalid.

**Given** a search/gap-fill/ingest call completes,
**When** `chainlens-research` reports `costDollars`,
**Then** Nowing writes a `TokenUsage` record with `usage_type` mapped from the operation (e.g. `chainlens_search`, `chainlens_gap_fill`, `chainlens_ingest`), linked to `workspace_id` and `run_id`.

**Given** a `costDollars` value,
**When** converting to credits,
**Then** Nowing applies the same `costDollars → micros` rate as external provider calls (`AD-8`).

**Given** the service token is within 30 days of expiration or `chainlens-research` returns `401` due to token expiry,
**When** the next outbound request is made,
**Then** `ChainLensServiceAuth` rotates the token from a secure secret store and updates the stored token without dropping the in-flight request.

**Given** token rotation fails,
**When** `NowingIngestService` / gap-fill / private-provider calls need auth,
**Then** the request fails open with `service_auth_unavailable` and a `chainlens_auth_failed` counter is emitted; no user data is sent with an invalid token.

_Governed by `AD-3`, `AD-4`, `AD-5`, FR-61, `AD-8`._

### Story 20.1: Nowing Scraper `to_chunks()` +

As a Nowing user / chat user,
I want my scraper data to be searchable through chainlens,
so that the agent can answer with fresh data.

**Acceptance Criteria:**

**Given** a scraper result (e.g. `batdongsan` listings, `vn_jobs.aggregate` entities),
**When** `to_chunks()` is called,
**Then** it returns `Chunk[]` with `metadata` containing: `source: 'nowing_scraper'`, `sourceId` (stable fingerprint), `domain`, `fetchedAt`, `contentType`, and `canonicalEntityId` if applicable.

**Given** `Chunk[]` from any scraper,
**When** `NowingIngestService.ingest(scraper_id, chunks)` is called,
**Then** it calls `POST /v1/ingest/scraper` on `chainlens-research` with service auth, `workspace_id`, `source: 'nowing_scraper'`, and the chunk batch; it returns `ingestJobId` and stores the job mapping in `Nowing` Postgres.

**Given** a batch larger than 1,000 chunks,
**When** ingesting,
**Then** `NowingIngestService` paginates the batch and tracks a parent `ingestJobId` plus child job IDs.

**Given** `chainlens-research` returns `409` for duplicate `sourceId`,
**When** handling the response,
**Then** `NowingIngestService` maps duplicates to `noop` status and continues the rest of the batch.

**Given** a scraper result is missing required fields (`title`, `company`, `location` for jobs; equivalent for other domains),
**When** `to_chunks()` is called,
**Then** it raises `ChunkValidationError` with field details and the batch is not sent.

**Given** `chainlens-research` returns `5xx` or times out,
**When** `NowingIngestService.ingest()` is called,
**Then** it retries with exponential backoff (max 3 attempts) and stores the failed batch in a dead-letter queue; after max retries it marks the job `failed` and emits a `chainlens_ingest_failed` counter.

**Given** a chunk has `content` larger than 8,000 tokens,
**When** `to_chunks()` is called,
**Then** it splits into multiple `Chunk` objects with sequential `metadata.chunkIndex` / `metadata.chunkTotal` and stable `sourceId` suffixes.

**Given** `to_chunks()` produces a `Chunk[]`,
**When** the batch is sent to `chainlens-research`,
**Then** each `Chunk` conforms to the canonical schema and `source` enum defined in `chainlens-research` Story 47-1 (FR-62, AD-35); if `chainlens-research` rejects a chunk for schema violation, `NowingIngestService` logs the first failing chunk and fails the batch.

**Kỹ thuật (không phải AC):** Tách `to_chunks()` thành mixin hoặc helper trong `app/services/scraper_chunks/`; `NowingIngestService` nằm ở `app/services/chainlens/ingest.py`. Auth qua `ChainLensServiceAuth` (`Story 20.4`).

_Governed by `AD-34`, `AD-35`, FR-58, FR-62._


### Story 20.2: Gap-Fill Caller + Cost Allocation

As a chat user,
I want the agent to ask `chainlens-research` to index missing data on demand,
So that the answer does not say "I don't know" when the data is available on the public web or via a Nowing scraper.

**Acceptance Criteria:**

**Given** a user query in chat,
**When** `chainlens-research` `POST /api/v1/search` returns a `gap-fill-needed` signal (or empty result with `suggested_domains`),
**Then** the chat orchestrator calls `POST /v1/gap-fill` with `{ query, domains?, source?, priority }` and `workspace_id`.

**Given** a gap-fill request,
**When** `chainlens-research` decides the gap is in a domain owned by Nowing (e.g. `batdongsan`, `vn_jobs`),
**Then** `chainlens-research` calls `POST /v1/scraper/{scraper_id}/run` on Nowing (internal), Nowing runs the scraper, and the result is pushed back to `chainlens-research` via `Story 20.1`.

**Given** the final `SSE done` frame,
**When** `costDollars` is reported,
**Then** Nowing bills the user once for the total (search + gap-fill + scraper usage), and internal cost allocation is recorded separately for Nowing scraper infra vs `chainlens-research` indexing.

**Given** gap-fill takes longer than 60s,
**When** the chat orchestrator waits,
**Then** it uses the async research door (`AD-17`, `?mode=async`) and returns a `run_id` to the user; the result arrives via SSE `run_event_bus`.

_Governed by `AD-4`, FR-59, `AD-8`._


### Story 20.3: `NowingPrivateProvider` for

As a Nowing user,
I want my private data to stay in Nowing while still being used for answers,
so that privacy is preserved.

**Acceptance Criteria:**

**Given** `chainlens-research` calls `POST /v1/private-data/search` with `{ query, userId, workspaceId, connectorId?, sources? }`,
**When** the request arrives,
**Then** Nowing validates the service auth token and `workspaceId` RLS, then runs the search against the user's private data sources.

**Given** private search executes,
**When** results are collected,
**Then** it returns `SearchProviderResult { chunks: Chunk[], costDollars? }` with `metadata.source = 'private_provider'` and `sourceId` scoped per document/connector.

**Given** a `connectorId` is provided,
**When** searching,
**Then** only data from that connector is returned, and OAuth tokens are fetched from `Nowing` Postgres (never sent to `chainlens-research`).

**Given** the request has no matching data,
**When** complete,
**Then** it returns `chunks: []` and `costDollars: 0`, not 404.
**Given** service auth token bị thiếu/invalid hoặc workspace RLS check fail, **When** `POST /v1/private-data/search` được gọi, **Then** nó trả 401/403 và không leak private chunks.

_Governed by `AD-5`, FR-60, `AD-16`._
---
## Epic 12: HR/Recruitment Vertical



### Story 20.5: `chainlens.contents` URL Extraction

As a Nowing agent or scraper pipeline,
I want to extract clean, token-efficient markdown content from one or more URLs via ChainLens,
so that I can read web pages, articles, and documentation without launching heavy browser sandboxes.

**Acceptance Criteria:**
1. **Given** a request to read one or more URLs with optional focus query, **When** `chainlens.contents` capability is invoked, **Then** it calls ChainLens `POST /api/v1/search` with `output: 'contents'`, `urls: [...]`, and `summary: true`.
2. **Given** ChainLens returns extracted page contents and highlights, **When** parsing the response, **Then** the output conforms to `ContentsOutput` containing clean markdown `content`, `sourceUrls`, and `cost_micros`.
3. **Given** the capability completes, **When** billing is processed, **Then** a `TokenUsage` record with `usage_type="chainlens_contents"` is recorded.
4. **Given** any outbound query payload (AD-25/AD-49), **When** the request leaves Nowing, **Then** it passes through `redact_pii()` first — no raw PII leaves the boundary.
5. **Given** a URL behind an authenticated portal or interactive form, **When** contents extraction is requested, **Then** the capability returns a typed `unsupported_auth_wall` hint directing the caller to Browser Operator (Epic 32) — this capability is a public-web Fast-Reader only.

**Dev notes (Amelia 2026-09-20):** copy `app/capabilities/news/entity_search/` structure (`definition.py` + `executor.py` + `schemas.py`; `billing_unit=BillingUnit.CHAINLENS_QUERY`, `context_aware=True`). Dedicated `ContentsInput`/`ContentsOutput` — do NOT widen `ResearchInput.output` Literal (`schemas.py:116`). Wire into `_CI_VERBS` in `app/agents/chat/multi_agent_chat/subagents/builtins/chainlens/tools/index.py`; `build_capability_tools()` auto-generates the LLM tool — description verbatim from UX spec Part A. To surface to the agent: (a) register `Capability`, (b) append the verb to `_CI_VERBS` in `tools/index.py:18`, (c) update `system_prompt.md` `<available_tools>`+`<playbook>` + `description.md` triggers (UX spec Part A).

_Governed by `AD-15`, `AD-34`, FR-58._


### Story 20.6: `chainlens.code_search` Code Search

As a developer using Nowing Web Builder or coding sub-agents,
I want to search GitHub repositories, documentation, and Stack Overflow for high-signal code context,
so that my agent receives token-efficient code snippets and API usage instead of generic prose.

**Acceptance Criteria:**
1. **Given** a technical programming query, **When** `chainlens.code_search` is invoked, **Then** it calls ChainLens `POST /api/v1/search` with `output: 'code_context'`, `sources: ['web']`.
2. **Given** the SSE stream returns code blocks and citations, **When** the stream finalizes, **Then** the output returns formatted code blocks, repository references, and file path markers.
3. **Given** the capability tool completes, **When** recording usage, **Then** `TokenUsage` is recorded with `usage_type="chainlens_code_search"`.
4. **Given** code results are returned, **When** rendered in chat, **Then** they map to PlateJS code-block schema (language tag + line numbers) with copy button and source repo link; >5 snippets collapse to top-3 with an expander.

**Dev notes (Amelia 2026-09-20):** same `entity_search` structure; dedicated `CodeSearchInput`/`CodeSearchOutput` (`query`, `language` regex `^[a-z0-9+#-]+$`, `maxResults` 1–20, `mode` instant/fast/balanced/auto). Wire into `_CI_VERBS` (`tools/index.py`); description verbatim from UX spec Part A. To surface to the agent: (a) register `Capability`, (b) append `CHAINLENS_CODE_SEARCH` to `_CI_VERBS` in `tools/index.py:18`, (c) update `system_prompt.md` + `description.md` triggers.

_Governed by `AD-15`, FR-24._


### Story 20.7: ChainLens OpenAI Gateway Model Connections

As a Nowing superadmin or workspace owner,
I want to connect ChainLens as an OpenAI-compatible model provider,
so that any chat agent in Nowing can directly select ChainLens grounded models without custom code.

**Acceptance Criteria:**
1. **Given** the Admin Global Model Connections page, **When** an admin adds a new connection, **Then** ChainLens is available as a preset template (`https://research-api.chainlens.net/v1`, models: `claude-sonnet-4-6`, `haiku-4.5`, `deepseek-v4-pro`).
2. **Given** a chat request using a ChainLens-connected model, **When** Nowing calls `POST /v1/chat/completions`, **Then** ChainLens executes the request and streams standard OpenAI SSE chunks back.
3. **Given** connection test is clicked, **When** calling `GET /v1/models`, **Then** it returns HTTP 200 and lists active models.
4. **Given** the model picker UI, **When** ChainLens models are listed, **Then** they appear under a distinct "ChainLens (Web-Grounded)" group with a globe icon and tooltip setting latency expectation (~3–6s first token).

**Dev notes (Amelia 2026-09-20):** generic OpenAI provider already supported — `app/routes/model_connections_routes.py` `list_model_providers` (`:262`) + `app/services/provider_registry.py` `REGISTRY`. Work = add preset template (`default_base_url=https://research-api.chainlens.net/v1`) + frontend badge `[Web-Grounded]` in `nowing_web/app/admin/global-model-connections/page.tsx`. Zero backend schema change.

_Governed by `AD-8`, FR-41._


### Story 20.8: ChainLens Webhook Monitors Automations

As a Nowing user setting up automations,
I want to schedule recurring web search monitors on ChainLens that ping Nowing via webhook,
so that my automations trigger automatically when new market news or competitor updates emerge.

**Acceptance Criteria:**
1. **Given** an Automation with trigger type `chainlens_monitor`, **When** enabled, **Then** Nowing calls ChainLens `POST /v1/monitors` with query, cron, and Nowing webhook URL.
2. **Given** ChainLens detects new delta results on schedule, **When** it posts findings to Nowing's webhook, **Then** Nowing enqueues an `AutomationRun` with the new search results as trigger payload.
3. **Given** an automation is paused or deleted, **When** status changes, **Then** Nowing calls ChainLens API to delete or pause the recurring monitor.
4. **Given** an inbound monitor webhook, **When** it arrives at Nowing, **Then** the endpoint verifies HMAC-SHA256 signature (shared secret `CHAINLENS_AUTH_CONTEXT_SECRET`) before enqueueing any `AutomationRun` — forged webhooks are rejected 401 and never drain credits.
5. **Given** a monitor run with zero new deltas, **When** the run timeline renders, **Then** it shows a friendly empty state ("Chưa có tin mới kể từ lần kiểm tra trước"), never an error.

**Dev notes (Amelia 2026-09-20):**
- `TriggerType` lives at `app/automations/persistence/enums/trigger_type.py` (values `schedule|event|manual|memory_change`), column `SQLAlchemyEnum(name="automation_trigger_type")` (`models/trigger.py:31`). Adding `CHAINLENS_MONITOR` requires **Alembic migration `ALTER TYPE automation_trigger_type ADD VALUE 'chainlens_monitor'`** — Postgres enum, cannot run in a transaction block on PG<12.
- Store `{query, cron, dedupKeyPolicy, monitorId}` in existing `AutomationTrigger.params` JSONB (`models/trigger.py:39`) — no new column.
- Enable-path in `app/automations/services/trigger.py` → `POST /v1/monitors`; inbound route `app/routes/webhooks/chainlens_monitor.py` → enqueue `AutomationRun`. HMAC via `hmac.compare_digest` (pattern `app/routes/gateway_webhook/webhooks.py:119`).

_Governed by `AD-15`, FR-19, FR-20._


### Story 20.9: Async Research Jobs Resumption

As a system operator,
I want long-running deep research queries (over 60 seconds) to execute via ChainLens Async Jobs,
so that client HTTP disconnections or reverse-proxy timeouts do not abort in-flight research.

**Acceptance Criteria:**
1. **Given** an execution mode configured for asynchronous dispatch, **When** research is requested, **Then** Nowing calls ChainLens `POST /async-jobs` and receives `{ runId, status: "pending" }`.
2. **Given** an active `runId`, **When** Nowing listens to `GET /async-jobs/{runId}/events`, **Then** it streams live research phases to the client and persists final deliverables.
3. **Given** a worker restart during deep research, **When** it recovers, **Then** it inspects `GET /async-jobs/{runId}` to recover the completed report without re-paying token or search costs.

**Dev notes (Amelia 2026-09-20):** two distinct run systems — implement `app/services/chainlens/async_jobs.py` `AsyncJobsClient` (external `POST /async-jobs` + `GET /async-jobs/{runId}/events`) then map external `runId` → Nowing `run_id` via `app/capabilities/core/async_runner.py` `start_async_run` (`:50`).

_Governed by `AD-17`, FR-38._

### Story 20.10: `chainlens.pulse_feed` Curated Intelligence Feed

As a Nowing agent, dashboard surface, or automation,
I want to pull the ChainLens Pulse curated intelligence feed plus each item's pre-generated research angles,
so that users can browse proactive market/competitor news instead of only on-demand search.

**Acceptance Criteria:**
1. **Given** a request for the intelligence feed with optional `topic` and `cursor`, **When** `chainlens.pulse_feed` is invoked, **Then** it calls `GET /v1/pulse/feed?topic=&cursor=` (alias `/v1/news/feed`) and returns `{ items, pagination:{nextCursor,hasMore,limit} }`. `topic` ∈ `tech|ai|finance|science|security|startup`; `cursor` is an ISO date for keyset pagination (older-than), not an offset.
2. **Given** a feed `itemId`, **When** angles are requested via `GET /v1/pulse/items/{id}/angles`, **Then** it returns `PulseAngleResponse[]` with `{angleId,label,description,prompt,estimatedCredits,costDollars,model}` — cost hint drives the UX cost badge.
3. **Given** the call completes, **When** billing is processed, **Then** `TokenUsage` records `usage_type="chainlens_pulse_feed"`.
4. **Given** an empty feed page or zero angles, **When** the surface renders, **Then** it shows a friendly empty state, never an error.

**Dev notes (Amelia 2026-09-20):** copy `news/entity_search/` structure → `app/capabilities/chainlens/pulse/`; `billing_unit=BillingUnit.CHAINLENS_QUERY`, `context_aware=True`. Feed/angles are PUBLIC throttled GETs — plain `httpx.get` with `ChainLensServiceAuth.get_outbound_headers`, NOT the SSE parser. Client `app/services/chainlens/pulse.py`. Wire into `_CI_VERBS` (`tools/index.py`); description verbatim from UX spec Part A. To surface to the agent: (a) register `Capability`, (b) append the verb to `_CI_VERBS` in `tools/index.py:18`, (c) update `system_prompt.md` `<available_tools>`+`<playbook>` + `description.md` triggers (UX spec Part A).

_Governed by `AD-15`, FR-24._


### Story 20.11: `chainlens.pulse_research` Angle Deep-Research

As a Nowing agent or automation acting on a Pulse angle,
I want to run the ChainLens angle deep-research stream on a chosen `{itemId, angleId}`,
so that a single click converts a curated news angle into a cited deep-research report.

**Acceptance Criteria:**
1. **Given** a `{itemId, angleId}` pair plus optional `mode` and `chatId`, **When** `chainlens.pulse_research` is invoked, **Then** it calls `POST /v1/pulse/research` with `{itemId,angleId,mode,output:"news",chatId}` (`mode` ∈ research|balanced|deep|speed|auto|fast|instant|quality) and streams SSE.
2. **Given** the upstream SSE stream, **When** parsing frames, **Then** the executor reuses `searchStream` parser — events are the SAME contract as `chainlens.research` (`init`→`text_delta`→`done{usage,chatId}`), so `sse_parser.py` + `ResearchOutput` are reused, not reimplemented.
3. **Given** the `done` frame `usage.costDollars`, **When** billing is processed, **Then** `TokenUsage` records `usage_type="chainlens_pulse_research"` and `cost_micros` via `cost_dollars_to_micros`.
4. **Given** 402/404 upstream, **When** resolving, **Then** return typed degradation (engine_unavailable / insufficient_credits), never a raw error.
5. **Given** a `chatId`, **When** research completes, **Then** persist the session handle so `chainlens_chats`/`chainlens_ask` can resume the SEP-2567 thread.

**Dev notes (Amelia 2026-09-20):** register `CHAINLENS_PULSE_RESEARCH` in `app/capabilities/chainlens/pulse_research/`. REUSE `research/sse_parser.py` + `ResearchOutput` — upstream `pulse-research.service.ts` pipes through `searchService.searchStream` (same events). Executor mirrors `research/executor.py:_call_chainlens` but posts `/v1/pulse/research`, forces `output="news"` + `tier="research"` (internal — upstream bills once). To surface to the agent: (a) register `Capability`, (b) append the verb to `_CI_VERBS` in `tools/index.py:18`, (c) update `system_prompt.md` `<available_tools>`+`<playbook>` + `description.md` triggers (UX spec Part A).

_Governed by `AD-15`, FR-24._

---
### Story 12.0: ToS & Legal Review

As a product owner,
I want to confirm ToS and legal classification for VietnamWorks, TopCV, and ITviec,
So that we do not build or launch a non-compliant pilot.

**Acceptance Criteria:**
- **Given** the source list, **When** ToS review is performed, **Then** each source's automated access / commercial use status is documented in `_bmad-output/planning-artifacts/legal/`.
- **Given** the pilot design, **When** legal counsel reviews, **Then** an opinion exists confirming Nowing is not classified as an "employment service provider" / "môi giới việc làm".
- **Given** a source is blocked by ToS or legal, **When** the decision is made, **Then** that source is removed from the default `sources` list and the implementation plan is updated.
- **Given** legal approval, **When** the pilot launches, **Then** public messaging clearly positions Nowing as a research/memory layer, not a job board/ATS/intermediary.

_Kỹ thuật (không phải AC):_ No code. Output: legal review memo + ToS decision log.

> ✅ **Completed 2026-08-08.** Legal counsel approved all 3 sources (VietnamWorks, TopCV, ITviec). Nowing confirmed not classified as employment service provider. See `legal/tos-legal-epic-12-hr-vertical-2026-08-05.md` (closed) and `legal/tos-review-memo-epic-12-2026-08-08.md` (analysis). Epic 12 P0 unblocked — Stories 12.1-12.5 may proceed.

_FR-43..FR-47 · NFR-11 · OQ-8 · AD-26_

### Story 12.1: VietnamWorks Scraper

As a recruiter or market researcher,
I want to search VietnamWorks job postings via the public API,
So that I can source live job data into my Nowing workspace.

**Acceptance Criteria:**
- **Given** a query + optional city filter, **When** `vietnamworks.scrape` runs, **Then** it calls `POST https://ms.vietnamworks.com/job-search/v1.0/search` no-auth and returns typed `JobItem`.
- **Given** the response, **When** parsed, **Then** it maps: `jobId`, `jobTitle`, `companyName`, `workingLocations`, `salaryMin/Max`, `salaryCurrency`, `salaryPeriodId`, `jobDescription`, `jobRequirement`, `jobFunction`, `yearsOfExperience`, `createdOn`, `approvedOn`, `typeWorkingId`, `expiredOn`, `isActive`.
- **Given** pagination, **When** `hitsPerPage` (max 100) and `page` are set, **Then** the scraper iterates correctly and respects rate-limit (429) with backoff and circuit-breaker.
- **Given** the capability is built, **When** registered, **Then** it appears in billing (`BillingUnit.VIETNAMWORKS_JOB`), capability registry, MCP, and REST routes.
- **Given** upstream schema changes, **When** detected, **Then** golden fixture regression tests fail before deployment.

_Kỹ thuật (không phải AC):_ `app/capabilities/vietnamworks/scrape/` (Apache-2.0 executor/definition/schemas) + `app/proprietary/platforms/vietnamworks/` (BSL 1.1 fetcher nếu cần HTML fallback). ToS review là hard gate.

_FR-43 · AD-3 · AD-16 · AD-22 · `technical-spike-vietnamworks-api-2026-08-05.md`._

### Story 12.2: TopCV Scraper

As a recruiter,
I want to search TopCV job postings,
So that I can access the largest local Vietnamese job board.

**Acceptance Criteria:**
- **Given** a query + optional city filter, **When** `topcv.scrape` runs, **Then** it fetches TopCV search and detail pages.
- **Given** a Cloudflare/anti-bot challenge, **When** encountered, **Then** the scraper uses warmed browser/headless/proxy and returns `degraded=true` with reason on block.
- **Given** a successful fetch, **When** parsed, **Then** it returns typed `JobItem` with title, company, location, salary (if visible), JD, requirements, skills, post date.
- **Given** the capability is built, **When** registered, **Then** it appears in billing (`BillingUnit.TOPCV_JOB`), capability registry, MCP, and REST routes.

_Kỹ thuật (không phải AC):_ `app/proprietary/platforms/topcv/` (BSL 1.1 fetcher/parser/anti-bot) + `app/capabilities/topcv/scrape/` (Apache-2.0 capability). Anti-bot POC là hard gate; không merge trước khi POC pass.

_FR-44 · AD-3 · AD-16 · AD-19 · AD-23 · `technical-spike-topcv-itviec-2026-08-05.md`._

### Story 12.3: ITviec Scraper

As a tech recruiter,
I want to search ITviec job postings,
So that I can monitor IT/AI hiring trends.

**Acceptance Criteria:**
- **Given** a query, **When** `itviec.scrape` runs, **Then** it fetches `https://itviec.com/it-jobs/{query}` (server-rendered HTML, no CAPTCHA in spike).
- **Given** the list page, **When** parsed, **Then** it extracts 20 job cards per page via selectors `job-card ipt-2`, `h3/a`, `employer-name`.
- **Given** a detail page, **When** parsed, **Then** it extracts title, company, location, work mode, posted time, skills, job domain, JD.
- **Given** salary is hidden, **When** displayed as `Sign in to view salary`, **Then** salary is parsed from title when possible or marked low-confidence.
- **Given** the capability is built, **When** registered, **Then** it appears in billing (`BillingUnit.ITVIEC_JOB`), capability registry, MCP, and REST routes.
- **Given** ITviec server trả về 403 anti-bot challenge, 5xx error, hoặc detail page selectors không còn match, **When** scraper chạy, **Then** nó trả `degraded=true` với `degradation_reason: anti_bot`/`parse_failed` và không retry vô hạn.

_Kỹ thuật (không phải AC):_ `app/proprietary/platforms/itviec/` (BSL 1.1 fetcher/parser) + `app/capabilities/itviec/scrape/` (Apache-2.0 capability). Rate-limit + user-agent rotation + circuit-breaker.
_FR-45 · AD-3 · AD-16 · AD-23 · `technical-spike-topcv-itviec-2026-08-05.md`._

### Story 12.4a: Vietnam Job Listing Normalization

As a research analyst,
I want the Vietnamese job market data from multiple sources normalized into a common schema,
So that downstream deduplication and indexing can work on a single shape.

**Acceptance Criteria:**
- **Given** a query and optional filters (`location`, `salaryMin/Max`, `employmentType`, `experienceYears`), **When** `vn_jobs.aggregate` is called, **Then** it fan-outs to `vietnamworks.scrape`, `topcv.scrape`, `itviec.scrape` (default all 3; source list configurable; `maxItemsPerSource` and `maxPages` caps enforced).
- **Given** results from multiple sources, **When** normalized, **Then** they map to `VnJobAggregatedListing` with `salary`, `location`, `employment_type`, `experience`, `posted_at`, and `source` fields.
- **Given** a source fails or is blocked by anti-bot, **When** aggregation completes, **Then** it returns `degraded=true` with `degradation_reasons` drawn from `{SOURCE_FAILED, ANTI_BOT, RATE_LIMIT, PARTIAL_DATA}` and `degraded_source_ids`; successful source listings are still normalized.

### Story 12.4b: Vietnam Job Deduplication, Confidence & Conflict Detection

As a research analyst,
I want duplicate job listings merged and conflicts surfaced,
So that the agent presents a trustworthy single answer with source transparency.

**Acceptance Criteria:**
- **Given** normalized listings, **When** deduplicated, **Then** it matches by `company` + `title` + `location` + `posted_at` (±3 days) across sources; fuzzy title matching uses Jaro-Winkler ≥ 0.85 and location normalization uses `app/services/location_normalize/`.
- **Given** two listings matched with salary difference ≤ 10%, **When** compared, **Then** `confidence_score ≥ 0.8` and `salary_consistency_score = stable`; the aggregated record is kept as a single record with `metadata.source_count` and `metadata.confidence_score`.
- **Given** two listings matched with salary difference > 20% or location mismatch, **When** compared, **Then** it sets `conflict_flag = SALARY_MISMATCH` or `LOCATION_MISMATCH`, lowers `confidence_score` to 0.5–0.7, and preserves both source records so `chainlens-research` can display conflict metadata.

### Story 12.4c: PII Redaction for Job Data Chunks

As a workspace owner,
I want personal information removed from job descriptions before storage or ingest,
So that Nowing does not retain unconsented PII.

**Acceptance Criteria:**
- **Given** PII (phone, email, person names) is found in `job_description` or `job_requirement`, **When** chunks are built, **Then** AD-25 redaction is applied before any data is sent to `chainlens-research` or stored in `Memory`.
- **Given** redaction completes, **When** the chunk is persisted or sent, **Then** it contains only masked/dropped PII and audit stats log counts (not values).

### Story 12.4d: Job Chunks Ingest to chainlens-research

As a platform engineer,
I want normalized, deduplicated, redacted job listings handed off to `chainlens-research` reliably,
So that the research index stays fresh without building a local corpus.

**Acceptance Criteria:**
- **Given** the aggregator has normalized listings, **When** `to_chunks()` is called, **Then** each listing becomes a `Chunk` with `metadata.source: 'nowing_scraper'`, `sourceId` (stable: `sha256(company|title|location|posted_at)`), `domain`, `fetchedAt`, `contentType: 'job'`, `salary`, `confidence_score`, `salary_consistency_score`, and `conflict_flags`.
- **Given** a `Chunk[]` batch, **When** `NowingIngestService.ingest()` is called, **Then** it calls `POST /v1/ingest/scraper` on `chainlens-research` with service auth, `workspace_id`, and the batch; it returns `ingestJobId` and stores the job mapping in Nowing Postgres.
- **Given** `chainlens-research` returns `5xx` or times out, **When** `NowingIngestService.ingest()` is called, **Then** it retries with exponential backoff (max 3 attempts) and stores the failed batch in a dead-letter queue; after max retries it marks the job `failed` and emits a `chainlens_ingest_failed` counter.

### Story 12.4e: Vietnam Job Aggregator Exposure

As a research analyst,
I want to call the job aggregator from chat, MCP, and REST,
So that I can ask job market questions anywhere I work.

**Acceptance Criteria:**
- **Given** the aggregator is exposed, **When** called via REST, MCP (`nowing_vn_jobs_aggregate`), or chat agent, **Then** it returns `VnJobAggregateOutput { items: VnJobAggregatedListing[], degraded, degradationReasons, sourceBreakdown, costMicros, ingestJobId }`; it does not query a local Nowing search corpus.
- **Given** `to_chunks()` produces a `Chunk[]`, **When** the batch is sent to `chainlens-research`, **Then** each `Chunk` conforms to the canonical schema and `source` enum defined in `chainlens-research` Story 47-1 (FR-62, AD-35); if `chainlens-research` rejects a chunk for schema violation, `NowingIngestService` logs the first failing chunk and fails the batch.

### Story 12.5: PII Redaction for Job Data

As a workspace owner,
I want job postings to be scanned for personal information before storage,
So that Nowing does not accidentally retain candidate PII.

**Acceptance Criteria:**
- **Given** `job_description` / `job_requirement` from any source, **When** PII redaction runs, **Then** it detects Vietnamese phone numbers and email addresses via regex.
- **Given** person names in JD text, **When** detected, **Then** it flags via NER/heuristic and masks or drops the field.
- **Given** detected PII, **When** logged, **Then** only counts are recorded (no values).
- **Given** redaction runs, **When** storing to memory, **Then** the full raw JD is not stored unredacted.
- **Given** redaction regex thiếu pattern số điện thoại Việt Nam hoặc input JD rỗng, **When** PII redaction chạy, **Then** nó trả `invalid`/`empty` và raw JD không được lưu unredacted.

_Kỹ thuật (không phải AC):_ Shared PII pipeline in `app/services/pii/` or inside jobs aggregator. Unit tests for representative samples from VietnamWorks, TopCV, ITviec.
_FR-47 · NFR-11 · OQ-3 · `feature-brief-hr-vertical-vietnam-2026-08-05.md`._

> **Boundary note (2026-08-10):** Epic 12 outputs are research/job-market data with PII redaction. They are not reused as lead-enrichment contact data for Epic 21. Lead gen uses separate data sources and a separate PII/consent policy (SCP `sprint-change-proposal-nowing-ai-gen-lead-positioning-2026-08-10.md`).

---

### Story 12.6: Saved Searches

As a researcher,
I want to save complex search queries and auto-run them on schedule,
So that I always have fresh results without manual work.

**Acceptance Criteria:**
- **Given** a search query with filters, **When** saved, **Then** it persists with `schedule: 'daily' | 'weekly' | 'none'`, `timezone`, and `enabled` flag; it appears in my saved searches list.
- **Given** a saved search with `schedule='daily'`, **When** the automation scheduler triggers at the configured time (default 00:00 UTC), **Then** it runs as an Epic 6 automation via `RunService` and emits a run record.
- **Given** run N and run N+1 complete, **When** delta is computed, **Then** `new_items = source_ids in run N+1 not present in run N` (by `sourceId`); `removed_items` and `changed_items` are also tagged.
- **Given** `new_items > 0`, **When** the run completes, **Then** a notification is delivered via the configured channel (in-app, email, Telegram) with a link to the saved search and a summary count.
- **Given** the saved search run fails or returns `degraded=true`, **When** it completes, **Then** the notification states the failure/degraded state and `degradation_reasons`, and the next scheduled run still fires unless `enabled=false`.

**Validation:**
- Unit test: `test_saved_search_crud.py` — create/update/delete saved searches
- Integration test: `test_saved_search_schedule.py` — scheduled execution works
- Integration test: `test_saved_search_delta.py` — delta calculation correct

_AD-33 (Generic Alert Engine — Saved Search AlertRule template)._

**Story 12.7: Property Price Alerts — DROPPED per SCP 2026-08-08.**
Nowing does not build canonical property entities. Property price alerting may be implemented on `chainlens-research` index data in a future Phase 2. As originally scoped, this alert required `canonical_entities` storage which is no longer built in Nowing.

**Story 12.8: Cross-Source Entity Timeline — DROPPED per SCP 2026-08-08.**
Nowing does not build canonical entity storage. Cross-source entity timelines (if needed) will be provided by `chainlens-research` as a product feature, not built as a Nowing index. As originally scoped, this timeline required `canonical_entities`, source-lineage and merge-history tables which are no longer built in Nowing.

---

### Story 12.9: Job Market Alerts

As a job market researcher,
I want to receive alerts when new postings match my criteria,
So that I don't have to manually re-run searches every day.

> **Prerequisite:** Saved search infrastructure (Story 12.6 or equivalent) is available. If not, the alert scheduler uses an inline query equivalent to maintain story independence.

**Acceptance Criteria:**
- **Given** a saved job search with filters (title, location, salary range), **When** a new posting matches, **Then** I receive an in-app notification.
- **Given** an alert is triggered, **When** I click it, **Then** I see the new matching results.
- **Given** multiple alerts, **When** viewed, **Then** they are grouped by search query with match count.
- **Given** saved job search bị xóa hoặc source scraper trả về `degraded=true` với không có posting mới, **When** alert job chạy, **Then** nó skip alert, log `search_missing`/`degraded_source`, và scheduler tiếp tục.
**Validation:**
- Unit test: `test_job_alert_matching.py` — new posting triggers alert
- Integration test: `test_job_alert_notification.py` — notification delivered

_AD-33 (Generic Alert Engine — AlertRule template, `new_items` diff strategy)._

### Story 12.10: LinkedIn Public Guest Jobs & Headcount Growth Signals

As an executive recruiter or B2B SaaS founder,
I want to scrape job listings via LinkedIn Public Guest API (`seeMoreJobPostings`) without login and track hiring velocity,
So that I can identify expanding companies and source high-level candidates.

**Acceptance Criteria:**
- **Given** search criteria (keyword, location `geoId`, time filter `f_TPR`), **When** `LinkedInGuestScraper.search_jobs()` runs, **Then** it fetches HTML fragments from `seeMoreJobPostings/search` using rotating residential proxies (`socks5h://` with remote DNS resolution) and token-bucket rate limit $\le 25$ req/min/IP without requiring user credentials.
- **Given** raw HTML chunks, **When** `selectolax` parser processes `data-entity-urn="urn:li:jobPosting:<id>"` with semantic fallback selectors, **Then** it extracts `title`, `company_name`, `company_slug`, `location`, `posted_at`, and `salary` into `linkedin_jobs` with unique constraint on `job_id`.
- **Given** recruiter/contact information inside job descriptions, **When** persisted, **Then** it runs through `app/canonical/services/canonical_pii.py` to redact personal emails/phones before vector embedding generation (`vector(1536)`).
- **Given** new jobs for a target company, **When** ingested, **Then** `linkedin_companies.active_jobs_count` is updated and `hiring_velocity_30d` is recomputed.
- **Given** HTTP 429 or 302 Authwall challenge, **When** encountered, **Then** it triggers exponential backoff jitter with proxy rotation.
- **Given** an AI Agent session, **When** calling `linkedin_search_jobs(query, location, limit)`, **Then** matched job postings with company metrics are returned.

**Validation & Testing:**
- Unit test: `test_linkedin_guest.py` (Hermetic `selectolax` parsing on golden HTML fixtures, 429 backoff).
- Drift Canary: Periodic 6-hour test verifying selector validity against LinkedIn public guest endpoint.

_AD-LI-1 · AD-LI-2 · AD-LI-3 · AD-LI-5 · Governed by `architecture-linkedin-b2b-2026-08-15`_

---

## Epic 14: News Aggregation

### Story 14.1: RSS Feed Integration

As a user,
I want news from major Vietnamese portals available in my workspace,
So that I can search and reference news articles via the Nowing chat agent.

**Acceptance Criteria:**
- **Given** RSS feeds are configured, **When** the system polls (every 15 min), **Then** new articles from VnExpress, Tuổi Trẻ, Dân Trí, Vietnamnet are fetched and parsed.
- **Given** an article is parsed, **When** it is normalized to a `Chunk`, **Then** `metadata` contains: `source: 'nowing_scraper'`, `sourceId` (stable URL hash), `domain` (e.g. `vnexpress.net`), `fetchedAt`, `contentType: 'news'`, `title`, `link`, `category`, `pubDate`, and `source` (portal name).
- **Given** a batch of news `Chunk[]`, **When** `NowingIngestService.ingest()` is called, **Then** it calls `POST /v1/ingest/scraper` on `chainlens-research` with service auth, `workspace_id`, and the batch; it returns `ingestJobId` and stores the job mapping in Nowing Postgres.
- **Given** a batch larger than 1,000 chunks, **When** ingesting, **Then** the service paginates the batch and tracks a parent `ingestJobId` plus child job IDs.
- **Given** `chainlens-research` returns `409` for a duplicate `sourceId`, **When** handling the response, **Then** the duplicate is mapped to `noop` status and the rest of the batch continues.
- **Given** `chainlens-research` returns `5xx` or times out, **When** `NowingIngestService.ingest()` is called, **Then** it retries with exponential backoff (max 3 attempts), stores the failed batch in a dead-letter queue, and after max retries marks the job `failed` and emits a `chainlens_ingest_failed` counter.
- **Given** the user searches for news, **When** the chat agent queries `chainlens-research` `POST /api/v1/search`, **Then** it returns indexed news articles with citations; Nowing does not search a local news corpus.

**Validation:**
- Integration test: `test_news_rss_integration.py` — all 4 portals polled
- Unit test: `test_news_to_chunks.py` — chunk metadata is complete and stable
- Integration test: `test_news_ingest_service.py` — `POST /v1/ingest/scraper` called with correct auth and batch; 409 and 5xx handled
- Integration test: `test_news_search_via_chainlens.py` — user query returns results from `chainlens-research`

_AD-34 · AD-35 · AD-25 · Method: RSS (official feeds, no anti-bot)_

### Story 14.2a: News Entity Extraction

As a researcher,
I want named entities (people, organizations, locations) extracted from news articles and attached to `Chunk` metadata before the article is sent to `chainlens-research`,
So that `chainlens-research` can index those entities later without needing a re-ingest.

**Acceptance Criteria:**
- **Given** a news article is parsed, **When** entity extraction runs, **Then** named entities (people, organizations, locations) are extracted with confidence scores.
- **Given** extracted entities, **When** the article is normalized to a `Chunk`, **Then** `metadata.entities` contains the entity mentions, types, and redacted surface forms; the article is still sent to `chainlens-research` via `NowingIngestService`.
- **Given** the entity extraction model returns an empty entity list or malformed JSON, **When** entity enrichment runs, **Then** it falls back to `metadata.entities = []` and the article is still indexed.
- **Given** the workspace cannot pay for entity extraction (insufficient wallet / `QuotaInsufficientError`, news-entity-extraction budget exceeded, or rate-limited), **When** extraction is requested, **Then** no LLM call is made, extraction degrades to `metadata.entities = []`, logs `news_entity_extraction_{reason}`, and the article is still indexed.
- **Given** `NowingIngestService` fails to ingest a news `Chunk[]` to `chainlens-research` (5xx, auth unavailable, timeout, max retries), **When** the failure occurs, **Then** it logs `chainlens_news_ingest_failed`, emits a metric, persists a `ChainLensIngestJob` with status `failed`, continues processing the rest of the batch, and does not fall back to a local `Document`/`Chunk` index (AD-35).

**Validation:**
- Unit test: `test_news_entity_extraction.py` — entity accuracy ≥ 0.85, fallback, confidence threshold, deduplication
- Unit test: `test_news_entity_redaction.py` — person surface forms masked to `<NAME>` in `Chunk.content` and `metadata.entities`
- Unit test: `test_news_entity_extract_budget.py` — gate blocks when disabled, budget exceeded, rate-limited, wallet insufficient
- Integration test: `test_news_entity_chunk_metadata.py` — `NowingIngestService.ingest()` called with `metadata.entities` and correct AD-34 fields

_AD-34 · AD-35 · AD-25 (PII redaction for person names)_

### Story 14.2b: News Entity Search

> **Blocked-by-external (2026-08-24):** `chainlens-research` chưa hỗ trợ entity search / ingest với entity metadata. Câu chuyện này phụ thuộc vào contract của engine; Nowing chỉ cần agent wiring khi contract sẵn sàng. Giữ `backlog` trong `sprint-status.yaml`.

As a researcher,
I want to ask the chat agent about people, organizations, or locations mentioned in news,
So that the agent can query the canonical index and return relevant articles with citations.

**Acceptance Criteria:**
- **Given** `chainlens-research` exposes entity search and accepts `metadata.entities` at ingest, **When** a `Chunk` with `metadata.entities` is ingested, **Then** the canonical index stores and indexes the entity metadata; `chainlens-research` handles entity linking and disambiguation.
- **Given** entity tracking is active in the canonical index, **When** a user queries an entity in chat, **Then** the agent calls `chainlens-research` and returns mentioning articles with citations; no local entity table is built in Nowing.

**Validation:**
- Integration test: `test_news_entity_search_chainlens.py` — entity query returns indexed articles (stub/mocked until chainlens contract lands)

_AD-34 · AD-35 · AD-27_

---

**Story 14.3: News Alerts & Topic Monitoring — MERGED into Story 6.11 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.11 — Vertical Alert Rule Templates**. Giữ lại để traceability; không implement riêng.

As a news researcher,
I want to monitor topics and receive alerts for new articles,
So that I stay informed without manually checking news sites.

**Acceptance Criteria:**
- **Given** a saved topic query (e.g., `"company X" OR "industry Y"`), **When** the scheduler triggers (daily default), **Then** the alert rule re-runs the RSS fetch, normalizes new articles to `Chunk[]`, and calls `NowingIngestService.ingest()` to send them to `chainlens-research`.
- **Given** the new run completes, **When** `chainlens-research` reports `ingestJobId` success, **Then** `new_items` are computed as `sourceId`s present in the latest run but absent from the previous successful run.
- **Given** `new_items > 0`, **When** the alert fires, **Then** a notification is delivered via the configured channel (in-app, email, Telegram) with a link to the topic and a summary count.
- **Given** an alert is triggered, **When** a user clicks it, **Then** the chat agent queries `chainlens-research` for the topic and displays the indexed articles with citations.
- **Given** RSS feed unavailable, trả về 5xx, hoặc tất cả articles đều là duplicate (409 từ chainlens ingest), **When** alert scheduler trigger, **Then** nó log `feed_unavailable`/`5xx`/`duplicate` và không spam notifications.
**Validation:**
- Integration test: `test_news_alert_topic_matching.py` — new articles trigger alert
- Integration test: `test_news_alert_ingest.py` — `NowingIngestService` called on alert run
- Integration test: `test_news_alert_notification.py` — notification delivered

_AD-33 (Generic Alert Engine — AlertRule template, `new_items` diff strategy) · AD-34 · AD-35_

**Story 14.4: News Digest & Synthesis — MERGED into Story 6.12 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.12 — Narrative Report Engine for Indexed Data**. Giữ lại để traceability; không implement riêng.

As a researcher,
I want daily/weekly synthesis of news across my monitored topics,
So that I can quickly understand what happened without reading 50 articles.

**Acceptance Criteria:**
- **Given** monitored topics, **When** the digest scheduler triggers, **Then** the automation queries `chainlens-research` `POST /api/v1/search` for each topic, fetches indexed articles, and prompts an LLM to produce a structured summary.
- **Given** the summary is generated, **When** it references a claim, **Then** each claim includes the source article link and `sourceId` so the UI can render citations.
- **Given** the digest is viewed, **When** a user clicks a citation, **Then** the source article opens; long-press opens a provenance drawer if `chainlens-research` returns multiple sources for the same entity.
- **Given** the digest run fails (e.g., `chainlens-research` unavailable), **When** it completes, **Then** the user sees a degraded state with `degradation_reasons` and a retry action.

**Validation:**
- Integration test: `test_news_synthesis.py` — synthesis produces coherent narrative
- Unit test: `test_news_digest_structure.py` — structured summary contains key events, entity mentions, sentiment
- Integration test: `test_news_digest_citations.py` — each claim links to indexed source

_AD-34 · AD-35 · Reuses archived `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-ecosystem-search.md` (citation model; UX chuẩn hiện tại: `ux-Nowing-2026-08-15`) · AD-33 (scheduler)_

---

## Epic 15: Financial Data

### Story 15.1: CafeF Financial Data Integration

As an investment researcher,
I want stock prices, financial statements, and market news from CafeF,
So that I can analyze company fundamentals via the Nowing chat agent.

**Acceptance Criteria:**
- **Given** CafeF unofficial API is connected, **When** a user queries a stock symbol, **Then** current price, OHLCV, and key ratios are fetched.
- **Given** financial statements are fetched, **When** normalized to `Chunk[]`, **Then** each chunk has `metadata.source: 'nowing_scraper'`, `sourceId` (stable per symbol + statement type + period), `domain: 'cafef.vn'`, `fetchedAt`, `contentType`, and the statement data (balance sheet, income statement, cash flow).
- **Given** market news is fetched, **When** the batch is ready, **Then** it is ingested into `chainlens-research` via `NowingIngestService`.
- **Given** the user queries financial data, **When** the chat agent calls `chainlens-research` `POST /api/v1/search`, **Then** it returns indexed CafeF data with citations.
- **Given** data is fetched, **When** rate limit approached (20 req/min), **Then** requests are throttled gracefully and a `degraded` flag is set if throttling exceeds a configurable timeout.
- **Given** `chainlens-research` is unavailable, **When** `NowingIngestService.ingest()` is called, **Then** it retries and, after max retries, stores the batch in a dead-letter queue and returns `ingestJobId: null` with `degraded=true`.

**Validation:**
- Integration test: `test_cafef_api_connection.py` — API responds correctly
- Unit test: `test_cafef_financial_parsing.py` — financial statements parsed accurately
- Rate limit test: `test_cafef_throttling.py` — graceful throttling
- Integration test: `test_cafef_to_chainlens.py` — `POST /v1/ingest/scraper` called

_AD-34 · AD-35 · Method: Unofficial public API (no auth needed)_

### Story 15.2: Vietstock Deep Financials

As a deep researcher,
I want comprehensive financial data from Vietstock (3000+ companies, 130K+ statements),
So that I can perform historical analysis and cross-company comparison.

**Acceptance Criteria:**
- **Given** Vietstock scraper is authenticated, **When** a company is queried, **Then** 20+ years of historical data are fetched.
- **Given** financial ratios are extracted, **When** normalized to `Chunk[]`, **Then** P/E, P/B, ROE, ROA are stored as comparable numeric values in `content` and `metadata.ratios`.
- **Given** Vietstock data conflicts with CafeF for the same symbol and period, **When** both source `Chunk[]` are produced, **Then** each chunk is sent with the same canonical `sourceId` (e.g. normalized `symbol + statement + period`) and `metadata.conflict_flags` and `metadata.source_count` so `chainlens-research` canonical index handles cross-source merge; Nowing does not merge them locally.
- **Given** a batch of Vietstock `Chunk[]`, **When** `NowingIngestService.ingest()` is called, **Then** it calls `POST /v1/ingest/scraper` and returns `ingestJobId`.
- **Given** the cookie-based session expires, **When** the scraper detects `401/403`, **Then** it refreshes the cookie and retries once; if refresh fails, it marks `degraded=true` with `degradation_reason: AUTH_REFRESH_FAILED`.

**Validation:**
- Integration test: `test_vietstock_auth.py` — cookie refresh works
- Unit test: `test_vietstock_ratio_normalization.py` — ratios comparable across companies
- Integration test: `test_vietstock_chainlens_feed.py` — chunks sent to `chainlens-research`

_AD-34 · AD-35 · AD-24 (cross-source sourceId convention)_

---

**Story 15.3: Stock Price Alerts — MERGED into Story 6.11 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.11 — Vertical Alert Rule Templates**. Giữ lại để traceability; không implement riêng.

As an investment researcher,
I want alerts when stock prices cross thresholds,
So that I can act on market movements.

**Acceptance Criteria:**
- **Given** a saved stock symbol with alert rules (price > X, change > Y%), **When** the scheduler triggers, **Then** the alert rule fetches fresh data from CafeF/Vietstock, normalizes it to `Chunk[]`, and calls `NowingIngestService.ingest()` to update `chainlens-research`.
- **Given** the new price is ingested, **When** `chainlens-research` returns the latest indexed value, **Then** the rule compares it to the previous indexed value and triggers the alert if a threshold is crossed.
- **Given** an alert is triggered, **When** the user receives the notification, **Then** it includes a chart snapshot and the trigger reason.
- **Given** multiple alerts, **When** viewed, **Then** they are grouped by symbol with trigger history.
- **Given** CafeF/Vietstock data source trả về 5xx, 429 rate limit, hoặc symbol không tìm thấy, **When** alert rule fetch fresh data, **Then** nó đánh dấu run `degraded` với `degradation_reasons` và không fire false alert.
**Validation:**
- Unit test: `test_stock_price_alert_rules.py` — threshold logic correct
- Integration test: `test_stock_ingest_on_alert.py` — `NowingIngestService` called on alert run
- Integration test: `test_stock_alert_notification.py` — notification delivered with chart

_AD-33 (Generic Alert Engine — AlertRule template, `price_change` diff strategy) · AD-34 · AD-35_

**Story 15.4: Financial Trend Detection — MERGED into Story 6.12 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.12 — Narrative Report Engine for Indexed Data**. Giữ lại để traceability; không implement riêng.

As an analyst,
I want automatic detection of financial trends across my watched companies,
So that I don't miss significant patterns.

**Acceptance Criteria:**
- **Given** financial data is indexed in `chainlens-research` over time, **When** the trend detection job runs, **Then** it queries `chainlens-research` for historical financial `Chunk[]` and computes trends (revenue growth, margin change, etc.).
- **Given** a significant trend is detected, **When** the insight is generated, **Then** it includes supporting data points with `sourceId` links to `chainlens-research` results.
- **Given** the insight is viewed, **When** a user clicks a supporting data point, **Then** the source financial statement opens with citation.
- **Given** `chainlens-research` historical data query trả về empty hoặc LLM synthesis fail với `judge_error`, **When** digest job chạy, **Then** nó trả `degraded=true` với `empty_dataset`/`synthesis_failed` và một retry action.
**Validation:**
- Unit test: `test_financial_trend_detection.py` — trend detection logic
- Integration test: `test_trend_chainlens_query.py` — queries `chainlens-research` for historical data
- Integration test: `test_trend_insight_generation.py` — insight generated with source links

_AD-33 (Generic Alert Engine — AlertRule template, `threshold_cross` diff strategy) · AD-34 · AD-35_

---

## Epic 16: Company Directory

### Story 16.1: masothue.com Company Data

> **Implementation status (2026-08-20):** `app/proprietary/platforms/masothue/` scraper and MCP tool `nowing_masothue_scrape` already exist. Missing `app.capabilities.masothue.scrape` executor, `BillingUnit.MASOTHUE_COMPANY`, and mutation-gate retest. Sprint status updated to `in-progress`.

As a business researcher,
I want access to 2M+ Vietnamese company profiles with tax codes and registration data,
So that I can verify business partners and research market players via the Nowing chat agent.

**Acceptance Criteria:**
- **Given** masothue.com scraper is built, **When** a user searches by company name or tax code, **Then** company profile is returned with: name, tax code, address, legal representative, status.
- **Given** company data is fetched, **When** normalized to `Chunk[]`, **Then** `metadata.source: 'nowing_scraper'`, `sourceId` (stable: normalized `tax_code` or normalized `name + address`), `domain: 'masothue.com'`, `fetchedAt`, and `contentType: 'company'` are set.
- **Given** PII such as personal phone numbers or emails appears in the raw profile, **When** chunks are built, **Then** AD-25 redaction is applied before any data is sent to `chainlens-research`.
- **Given** a `Chunk[]` batch, **When** `NowingIngestService.ingest()` is called, **Then** it calls `POST /v1/ingest/scraper` and returns `ingestJobId`.
- **Given** the user searches by tax code, **When** the agent queries `chainlens-research`, **Then** the indexed company profile is returned with citations.
- **Given** masothue.com HTML structure thay đổi hoặc search trả về zero results cho một tax code, **When** scraper chạy, **Then** nó trả `degraded=true` với `not_found` và không sinh company data giả.
**Validation:**
- Integration test: `test_masothue_scrape.py` — company data extracted correctly
- Unit test: `test_company_to_chunks.py` — chunk metadata and stable `sourceId`
- PII redaction test: `test_company_pii_redaction.py` — phone/email/names masked before ingest
- Integration test: `test_company_ingest_chainlens.py` — `POST /v1/ingest/scraper` called

_AD-34 · AD-35 · AD-25 · Method: HTML scrape (simple, low anti-bot)_

### Story 16.2: Official Business Registry

As a compliance researcher, corporate lawyer, or due diligence analyst,
I want official company registration data, authentic charter capital, founding shareholders, and PDF change declarations from `dangkykinhdoanh.gov.vn`,
So that I can verify authentic legal data rather than unverified third-party estimates.

**Acceptance Criteria:**
- **Given** a Tax Code (MST), **When** `NationalBusinessRegistryScraper.lookup_enterprise(tax_code)` runs, **Then** it queries `dangkykinhdoanh.gov.vn` and downloads official public declaration PDFs.
- **Given** the declaration PDF, **When** parsed by Nowing PDF Parser, **Then** text is normalized via `unicodedata.normalize('NFC')` and converted from legacy TCVN3/VNI font encodings to UTF-8 (with OCR fallback for scanned image PDFs), and charter capital, founding shareholders, and legal representative history are saved into `official_enterprise_registrations`.
- **Given** official data is fetched, **When** normalized to `Chunk[]`, **Then** it uses the same canonical `sourceId` as the masothue record with `metadata.conflict_flags` (e.g. `charter_capital_mismatch`) set for `chainlens-research`.
- **Given** government portal returns 403 or tax code is not found, **When** scraper runs, **Then** it returns `degraded=true` with `not_found` and preserves existing data.

**Validation & Testing:**
- Unit test: `test_dangkykinhdoanh_pdf.py` — Vietnamese font & Unicode NFC decoding.
- Integration test: `test_business_gov_vn.py` — official data accessible and stored in `official_enterprise_registrations`.

_AD-GIS-3 · AD-GIS-5 · AD-34 · AD-35 · AD-SOC-1 · AD-SOC-9 · Governed by `architecture-bds-planning-and-dkkd-2026-08-15` & `architecture-medirus-social-integration-2026-08-15`_

> **Medirus Delegation Note (AD-SOC-1 & AD-SOC-9):** Do NOT build raw headless browser crawlers or captcha solvers inside Nowing. Raw portal scraping of `dangkykinhdoanh.gov.vn` (government captcha, session warmup, PDF download) is delegated to Medirus (`x_dangkykinhdoanh` MCP tool). Nowing focuses purely on `DkkdLeadAdapter` ingestion, PDF/Unicode normalization, extraction of charter capital/shareholders into `official_enterprise_registrations`, and Confidence Gate verification (Story 21.21).

---

**Story 16.3: Company Alerts — MERGED into Story 6.11 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.11 — Vertical Alert Rule Templates**. Giữ lại để traceability; không implement riêng.

As a business researcher,
I want alerts when tracked companies have significant events,
So that I stay informed about competitors and partners.

**Acceptance Criteria:**
- **Given** a tracked company (by tax code or canonical `sourceId`), **When** the scheduler triggers, **Then** the alert rule runs the masothue/business.gov.vn scrapers, normalizes new data to `Chunk[]`, and calls `NowingIngestService.ingest()` to update `chainlens-research`.
- **Given** the new run is ingested, **When** `chainlens-research` returns indexed company data, **Then** the rule detects significant changes (e.g., legal representative change, status change, new business lines) compared to the previous indexed version.
- **Given** a significant change is detected, **When** the alert fires, **Then** a notification is delivered with an event summary and source links.
- **Given** a company alert is viewed, **When** the user opens it, **Then** the agent queries `chainlens-research` for the company profile and renders source links; no local entity timeline is required.
- **Given** masothue/business.gov.vn scraper trả về `degraded=true` hoặc company tax code không tìm thấy, **When** alert rule chạy, **Then** nó skip change detection, log `source_degraded`/`not_found`, và lên lịch run tiếp theo.
**Validation:**
- Integration test: `test_company_event_detection.py` — change detection triggers alert
- Unit test: `test_company_alert_rules.py` — rule logic
- Integration test: `test_company_ingest_on_alert.py` — `NowingIngestService` called on alert run

_AD-33 (Generic Alert Engine — AlertRule template, `threshold_cross` diff strategy) · AD-34 · AD-35_

---

**Story 16.4: Company Timeline — MERGED into Story 6.12 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.12 — Narrative Report Engine for Indexed Data**. Giữ lại để traceability; không implement riêng.

As a researcher,
I want to see a company's event history across all sources,
So that I understand its evolution and trajectory.

**Acceptance Criteria:**
- **Given** a company is indexed in `chainlens-research`, **When** the user requests a timeline, **Then** Nowing calls the `chainlens-research` timeline API (or `POST /api/v1/search` with timeline filters) and renders the events chronologically.
- **Given** the timeline response, **When** it contains events from masothue, business.gov.vn, news, and hiring sources, **Then** the UI shows: founding, funding rounds, hiring spikes, product launches, news mentions — all chronologically with source badges.
- **Given** the timeline, **When** the user filters by event type, **Then** only selected event types are displayed.
- **Given** the `chainlens-research` timeline API is unavailable, **When** the user requests a timeline, **Then** the UI degrades to a plain search result list with a banner explaining the timeline is temporarily unavailable.

**Validation:**
- Integration test: `test_company_timeline_chainlens.py` — timeline API called and results rendered
- UI test: `test_company_timeline_render.py` — UI shows events and filters
- Integration test: `test_company_timeline_degradation.py` — graceful degradation when API unavailable

_AD-34 · AD-35 · Timeline data owned by `chainlens-research`_

---

### Story 16.5: National Public Procurement & Tender Intelligence

As a business development manager or bid analyst,
I want to ingest public bidding notices (TBMT), award results (KQLCNT), and parse attached tender dossiers (E-HSMT PDF/ZIP) from `muasamcong.mpi.gov.vn`,
So that I never miss lucrative government procurement projects and can semantically search tender requirements with AI.

**Acceptance Criteria:**
- **Given** search filters (field, date range, price), **When** `MuasamcongScraper.search_tenders()` runs, **Then** it queries the e-GP v2.0 REST API with residential VN proxy, throttled by token-bucket rate limit $\le 15$ req/min/IP, and parses structured JSON bidding notices into `procurement_tenders` with composite unique constraint `(bid_code, bid_turn_no)`.
- **Given** a bidding notice with attached HSMT files (PDF/ZIP/RAR), **When** `download_hsmt_documents_task` runs, **Then** files are streamed into S3 bucket `s3://nowing-procurement-docs/{bid_code}/` in 128KB chunks via `aioboto3` (memory safe, never buffering full file into RAM), ZIP files are safely unarchived decoding CP437/CP1258 filenames, and parsed text is chunked into `procurement_tender_chunks` with `embedding vector(1536)` and HNSW index.
- **Given** an active `AlertRule` matching enterprise field and price threshold, **When** a matching tender is published, **Then** `AlertEngine` fires an instant alert notification.
- **Given** an AI Agent session, **When** calling `procurement_search_tenders()` or `procurement_summarize_hsmt(bid_code)`, **Then** the agent extracts key requirements, contractor financial prerequisite (3-year average revenue, similar contracts, bid guarantee), and submission deadlines directly from vector chunks.

**Validation & Testing:**
- Unit test: `test_muasamcong_client.py` (Rate-limiter throttling, JSON parsing).
- Integration test: `test_muasamcong_s3_stream.py` (S3 128KB streaming memory safety, MD5 hash verification).

_AD-PROC-1 · AD-PROC-2 · AD-PROC-3 · AD-PROC-4 · AD-PROC-5 · AD-PROC-6 · AD-PROC-7 · Governed by `architecture-muasamcong-procurement-2026-08-15`_

---

## Epic 17: E-commerce Intelligence

### Story 17.1: Lazada Product Data

> **Blocked-by-external (2026-08-23):** Raw scraping và anti-bot proxy rotation được giao cho `Medirus` (`x_lazada_search` / `x_lazada_product` MCP tools) theo AD-SOC-1/AD-SOC-9. Story 17.1 chỉ implement `LazadaLeadAdapter` + normalization sau khi MCP tool sẵn sàng. Chuyển `backlog` trong `sprint-status.yaml` cho đến khi Medirus tool tồn tại.

As a product researcher,
I want product data from Lazada Vietnam including price, seller, ratings, and variants,
So that I can perform pricing analysis and competitor tracking.

**Acceptance Criteria:**
- **Given** the `Medirus` `x_lazada_search` / `x_lazada_product` MCP tool is available and returns product data, **When** a user searches by product keyword, **Then** product listings are returned with: title, price, original price, discount, rating, review count, seller name, variants.
- **Given** product data is fetched from Medirus, **When** normalized to `Chunk[]`, **Then** `metadata.source: 'medirus_adapter'`, `sourceId` (stable: normalized `title` + `seller_id` + `sku` if available), `domain: 'lazada.vn'`, `fetchedAt`, `contentType: 'product'` are set.
- **Given** the Medirus tool returns anti-bot/captcha, **When** the adapter handles it, **Then** it propagates `degraded=true` with `degradation_reason: ANTI_BOT`; no in-house Playwright crawler is built inside Nowing.
- **Given** a `Chunk[]` batch, **When** `NowingIngestService.ingest()` is called, **Then** it calls `POST /v1/ingest/scraper` and returns `ingestJobId`.
- **Given** the user queries product data, **When** the agent calls `chainlens-research` `POST /api/v1/search`, **Then** indexed results are returned with citations.

**Validation:**
- Integration test: `test_lazada_scrape.py` — product data extracted
- Unit test: `test_lazada_to_chunks.py` — `sourceId` stable
- Anti-bot test: `test_lazada_graceful_degradation.py` — backs off on 403/CAPTCHA
- Integration test: `test_lazada_ingest_chainlens.py` — chunks sent to `chainlens-research`

_AD-34 · AD-35 · AD-SOC-1 · AD-SOC-9 · Method: Consumes Medirus MCP tool / Fast API JSON_

> **Medirus Delegation Note (AD-SOC-1 & AD-SOC-9):** Do NOT build in-house Lazada Playwright crawlers inside Nowing. Raw product scraping and anti-bot proxy rotation are delegated to Medirus (`x_lazada_search` / `x_lazada_product` MCP tools). Nowing focuses on `LazadaLeadAdapter`, schema normalization into `ecommerce_products`, Confidence Gate verification, and `chainlens-research` ingestion.

### Story 17.2: Shopee Vietnam In-House Scraper & Price Normalization

As a market intelligence analyst,
I want product data from Shopee Vietnam (70%+ market share) via internal fast JSON API (`/api/v4/search/search_items` and `/api/v4/item/get`),
So that I can track products, historical units sold, ratings, and price history with high performance (<200ms) without headless browser overhead.

**Acceptance Criteria:**
- **Given** search parameters (keyword, sort by relevancy/sales/price), **When** `ShopeeScraper.search_items()` is called, **Then** it queries `https://shopee.vn/api/v4/search/search_items` with mobile headers (`User-Agent: Shopee/3.x`, `x-api-source: rsrc`) and residential VN proxy, returning paginated items within $\le 200$ms.
- **Given** item price from Shopee API, **When** parsed, **Then** the engine divides price by `100,000` using `Decimal(raw_price) / Decimal("100000")` quantized to `NUMERIC(18, 2)` with `ROUND_HALF_UP` (preventing floating point inaccuracies) and saves into `ecommerce_products.current_price` and `original_price`.
- **Given** item data is fetched, **When** stored in PostgreSQL, **Then** it executes an idempotent UPSERT on `(platform, item_id, shop_id)` and records a new entry into `ecommerce_price_history` ONLY when `new_price != last_recorded_price` (time-series deduplication).
- **Given** product details request (`item_id`, `shop_id`), **When** calling `ShopeeScraper.get_item_detail()`, **Then** it returns full specs, description, brand, shop location, rating count breakdown, and historical units sold.
- **Given** Shopee API returns 429 or CAPTCHA, **When** detected, **Then** `ScraperPlatformAccountRotator` rotates proxies with backoff jitter and returns `degraded=true` if all retries are exhausted.

**Validation & Testing:**
- Unit test: `test_shopee_price_scaling.py` — verifies `Decimal` division by 100,000 and bounds sanity check.
- Integration test: `test_shopee_search_and_upsert.py` — checks idempotent PostgreSQL persistence and price deduplication.
- Mutation gate target: `ShopeeScraper.normalizer` $\ge 85\%$ mutation score.

_AD-EC-1 · AD-EC-2 · AD-EC-3 · AD-EC-4 · Governed by `architecture-shopee-ecommerce-2026-08-15`_

---

### Story 17.5: TikTok Shop Product & Trending SKUs Ingestion

> **Blocked-by-external (2026-08-23):** Codebase hiện chỉ có public TikTok video scraper, không có TikTok Shop. Raw scraping TikTok Shop được giao cho `Medirus` (`x_tiktok_shop_products` MCP tool) theo AD-SOC-1/AD-SOC-2/AD-SOC-9. Story 17.5 chỉ implement adapter + normalization sau khi MCP tool sẵn sàng. When implemented, reuse `ecommerce_products` + `ecommerce_price_history` schema and alert patterns from Shopee architecture (AD-EC-1..6).

As a social commerce researcher,
I want product, pricing, and sales volume data from TikTok Shop Vietnam,
So that I can analyze viral e-commerce trends, top KOC promoted products, and competitive pricing.

**Acceptance Criteria:**
- **Given** the `Medirus` `x_tiktok_shop_products` MCP tool is available, **When** a user provides a search query or category, **Then** product listings are returned with title, current price (using divisor `1.0`), units sold, shop name, rating, and creator/affiliate metrics.
- **Given** product data is fetched from Medirus, **When** normalized and stored, **Then** records are saved into `ecommerce_products` with `platform: 'tiktok_shop'` and linked to `ecommerce_price_history`.
- **Given** historical product runs, **When** analyzed, **Then** the engine calculates sales velocity `(sold_t2 - sold_t1) / delta_days` to classify trending breakout SKUs.
- **Given** an AI Agent session, **When** calling `ecommerce_search_products(platform='tiktok_shop', query=...)`, **Then** top trending products with sales velocity metrics are returned.

_AD-EC-1 · AD-EC-2 · AD-EC-3 · AD-EC-6 · AD-SOC-1 · AD-SOC-2 · AD-SOC-9_

> **Medirus Delegation Note (AD-SOC-1, AD-SOC-2 & AD-SOC-9):** Do NOT build anti-tamper TikTok signature bridges (`msToken`, `_signature`) inside Nowing. Raw TikTok Shop scraping and crawler sessions are delegated to Medirus (`x_tiktok_shop_products` MCP tool). Nowing focuses on `TikTokShopLeadAdapter`, schema mapping into `ecommerce_products` / `ecommerce_price_history`, trending sales velocity calculations, and AI Agent query tools.



---

**Story 17.3: Price Drop Alerts — MERGED into Story 6.11 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.11 — Vertical Alert Rule Templates**. Giữ lại để traceability; không implement riêng.

As a product researcher,
I want alerts when tracked products change price,
So that I can identify pricing trends and opportunities.

**Acceptance Criteria:**
- **Given** a tracked product (by canonical `sourceId` or keyword), **When** the scheduler triggers, **Then** the alert rule re-runs the Lazada/Shopee scrapers, normalizes product data to `Chunk[]`, and calls `NowingIngestService.ingest()` to update `chainlens-research`.
- **Given** the new price is indexed, **When** `chainlens-research` returns the latest product `Chunk[]`, **Then** the rule compares price to the previous indexed value and triggers an alert if the price dropped or crossed a threshold.
- **Given** a price alert is triggered, **When** it is viewed, **Then** it shows old vs new price and a link to the indexed product in `chainlens-research`.
- **Given** a price alert is viewed, **When** historical prices are requested, **Then** the UI queries `chainlens-research` for historical `Chunk[]` with the same `sourceId` and renders a price history chart.
- **Given** the tracked product `sourceId` is missing in `chainlens-research` or the price history query returns an empty dataset, **When** the alert rule compares prices, **Then** it returns `no_history`/`not_indexed` and does not fire a false price-drop alert.
**Validation:**
- Unit test: `test_product_price_alert.py` — price drop detection
- Integration test: `test_price_ingest_on_alert.py` — `NowingIngestService` called on alert run
- Integration test: `test_price_history_tracking.py` — historical prices queried from `chainlens-research`

_AD-33 (Generic Alert Engine — AlertRule template, `price_change` diff strategy) · AD-34 · AD-35_

**Story 17.4: Competitor Tracking — MERGED into Story 6.11 per 2026-08-20.**

> **Merged 2026-08-20:** Nội dung story này được gộp vào **Story 6.11 — Vertical Alert Rule Templates**. Giữ lại để traceability; không implement riêng.

As a product researcher,
I want to track competitor products and receive change notifications,
So that I stay aware of market movements.

**Acceptance Criteria:**
- **Given** competitor products are tracked (by keyword, seller, or product family), **When** the scheduler triggers, **Then** the alert rule refreshes Lazada/Shopee data, normalizes to `Chunk[]`, and calls `NowingIngestService.ingest()` to update `chainlens-research`.
- **Given** new product `Chunk[]` are indexed, **When** the rule compares them to the previous run, **Then** changes (price, availability, new variants) are detected and a notification is sent.
- **Given** the competitor dashboard is viewed, **When** the user opens it, **Then** the UI queries `chainlens-research` for tracked products and renders a side-by-side comparison with change indicators and source badges.
- **Given** a competitor product source returns 403/429/5xx or the `chainlens-research` comparison query times out, **When** the dashboard refreshes, **Then** it displays a `degraded` banner with cached data and a retry action.
**Validation:**
- Integration test: `test_competitor_change_detection.py` — changes detected after ingest
- UI test: `test_competitor_dashboard.py` — side-by-side comparison renders
- Integration test: `test_competitor_ingest_chainlens.py` — `NowingIngestService` called on refresh

_AD-33 (Generic Alert Engine — AlertRule template, `new_items` diff strategy) · AD-34 · AD-35_

---

## Epic 13: Canonical Entity Storage & Multi-Domain Indexing
## Epic 18: Vertical Client Platform
### Story 18.1: Public Agent-Chat Endpoints

As a vertical client,
I want to create chat threads and send messages via public API,
So that I can integrate Nowing chat into my application.

**Acceptance Criteria:**
- **Given** a valid PAT and workspace membership, **When** `POST /api/v1/workspaces/{workspace_id}/agent-chat/threads` is called, **Then** a chat thread is created and returned with `thread_id` and `research_thread_id`.
- **Given** a valid PAT, **When** `POST /api/v1/workspaces/{workspace_id}/agent-chat/threads/{thread_id}/messages` is called, **Then** the message is processed by the chat agent and a response is returned.
- **Given** an invalid PAT or non-member, **When** any public endpoint is called, **Then** 401/403 is returned.
- **Given** a request with a malformed JSON body or missing required fields (`workspace_id`, `message`), **When** processed, **Then** 422 is returned with field-level errors.
- **Given** an invalid `agent_id` or a valid `agent_id` not allowed for this `client_id`, **When** processed, **Then** 404 is returned with a clear error message.
- **Given** an invalid `client_id` (not in PAT scope or not registered for this workspace), **When** processed, **Then** 400 is returned.
- **Given** a valid PAT, **When** `POST /api/v1/workspaces/{workspace_id}/agent-chat/threads/{thread_id}/messages` is called and the chat service times out or is unavailable, **Then** 503 is returned with `Retry-After` or a `partial` status frame, not 500.
- **Given** a `client_id` in the request, **When** the chat processes, **Then** all data access is filtered by `client_id`.
- **Given** rate limit is exceeded, **When** the endpoint is called, **Then** 429 is returned with `Retry-After` header.
- **Given** a PAT is presented, **When** authorized, **Then** the token's allowed `workspace_id` (and optional `client_id`/`agent_id` scopes from AD-29) are enforced server-side; client-supplied IDs cannot escalate scope.
- **Given** every public call, **When** completed or rejected, **Then** an audit log records actor, workspace, client, agent, route, status and run id without storing message PII bodies by default.

_Kỹ thuật: `app/routes/agent_chat_routes.py`, PAT auth middleware, rate limiter. **AD-29** (public agent-chat surface). **Prerequisite:** AD-13 ResearchThread linkage; if not yet accepted, the endpoint returns 503 for auto-link and falls back to `research_thread_id = null` with a clear warning._

---

### Story 18.2: NewChatRequest Extension

As a vertical chat user,
I want to include `agent_id`, `client_id`, and `platform_metadata` in chat requests,
So that my agent is configured per client and context is forwarded correctly.

**Acceptance Criteria:**
- **Given** a chat request with `agent_id`, **When** it is processed, **Then** the system loads the corresponding `AgentConfig` and injects `system_instructions` into the prompt.
- **Given** a chat request with `client_id`, **When** it is processed, **Then** all memory recall and storage is tagged with `client_id`.
- **Given** `platform_metadata` in the request, **When** it is processed, **Then** the metadata is forwarded to the chat prompt context.
- **Given** no `agent_id`, **When** the request is processed, **Then** the default Nowing chat agent is used (backward compatible).
- **Given** `agent_id` or `client_id` is missing from `AgentConfig`, or the request contains invalid `platform_metadata`, **When** the chat request is processed, **Then** it returns 400/404 with a clear field error and only falls back to the default agent when `agent_id` is absent.

_Kỹ thuật: Extend `NewChatRequest` schema in `app/schemas/new_chat.py`. **AD-29** + **AD-30**._
---

### Story 18.3: Agent Registry

As a platform administrator,
I want to register agents with custom system prompts and tool configurations,
So that different vertical clients can have specialized chat agents.

**Acceptance Criteria:**
- **Given** the migration runs, **When** complete, **Then** an `agent_configs` table exists with fields: `id`, `client_id`, `name`, `system_instructions`, `enabled_tools`, `disabled_tools`, `model_name`, `citations_enabled`, `is_active`.
- **Given** the seed script runs, **When** complete, **Then** `bdsai-listing-assistant` is seeded as the first agent.
- **Given** an `agent_id` is provided in a chat request, **When** processed, **Then** the system loads the corresponding `AgentConfig` or returns 404 if not found.
- **Given** `AgentConfig` is global (not workspace-scoped), **When** same agent is used across workspaces, **Then** the same config applies.

_Kỹ thuật: `app/db.py` (AgentConfig model), Alembic migration (number assigned at implement time), seed script. **AD-30**. UX (đã lưu trữ): `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-agent-registry.md`; UX chuẩn hiện tại: `ux-Nowing-2026-08-15`._

---

### Story 18.4: AgentConfig Prompt Injection

As a vertical chat user,
I want agent-specific system instructions injected into the chat prompt,
So that my client gets a specialized agent experience.

**Acceptance Criteria:**
- **Given** a chat request with `agent_id`, **When** the chat flow starts, **Then** `AgentConfig.system_instructions` is prepended to the default system prompt.
- **Given** an `agent_id` with `enabled_tools`, **When** the chat agent selects tools, **Then** only tools in the allowlist are available.
- **Given** no `agent_id`, **When** the request is processed, **Then** the default Nowing chat agent is used (backward compatible).
- **Given** `agent_id` points to a disabled or non-existent `AgentConfig`, **When** the chat flow starts, **Then** it returns 404 `agent_not_found` and uses the default Nowing chat agent.

_Kỹ thuật: chat orchestrator — load config, inject prompt, filter tools. **AD-30**._
---

### Story 18.5: ResearchThread Auto-Linkage

As a vertical client,
I want chat threads to be automatically linked to ResearchThreads,
So that memory is properly isolated and contextual across sessions.

**Acceptance Criteria:**
- **Given** a chat thread is created with `agent_id`, **When** the thread is created, **Then** a new `ResearchThread` is auto-created and linked.
- **Given** the ResearchThread is created, **When** the API response is returned, **Then** it includes `research_thread_id`.
- **Given** memories are extracted from the chat, **When** stored, **Then** they are tagged with `research_thread_id`.
- **Given** chat thread creation fails because `agent_id` is invalid or the workspace lacks permission, **When** the API processes the request, **Then** it returns 400/403 with a clear error and does not create an orphan `ResearchThread`.

_Kỹ thuật: `app/routes/agent_chat_routes.py` — auto-create ResearchThread, update response schema. **AD-13** + **AD-29**. **Prerequisite:** AD-13 ResearchThread linkage accepted; if not, the response omits `research_thread_id` and logs `research_thread_link_degraded`._
---

### Story 18.6: Memory Tagging + RAG Filter

As a workspace owner,
I want memories tagged with `client_id`/`agent_id` and RAG recall to hard-filter by tenant,
So that one client's data never leaks into another client's chat.

**Acceptance Criteria:**
- **Given** a memory is created from a chat with `client_id`, **When** it is stored, **Then** the memory row has `client_id` set.
- **Given** a recall query with `client_id`, **When** the RAG system searches, **Then** only memories with matching `client_id` are returned (hard filter, not boost).
- **Given** a recall query without `client_id`, **When** it is processed, **Then** only memories with `client_id = NULL` (Nowing-internal) are returned.
- **Given** `client_id` is missing from the request or the tenant RLS context is not set, **When** RAG recall runs, **Then** it returns an empty result set and logs `tenant_filter_missing` instead of leaking memory across tenants.

_Kỹ thuật: Alembic migration for memory tenant tags, update `app/retriever/`. **AD-31**, NFR-MULTI-1. **Prerequisite:** AD-31 tenancy design accepted; ACs are conditional on `AD-31_accepted=true`._
---

### Story 18.7: Cost Traceability

As a vertical client,
I want to attribute costs to my users and listings,
So that I can track and bill for Nowing usage.

**Acceptance Criteria:**
- **Given** a chat request with `external_metadata` (listing_id, broker_id, user_id), **When** it is processed, **Then** the `TokenUsage` row stores the metadata.
- **Given** a `client_id`, **When** querying TokenUsage, **Then** cost reports can be generated per client per day.
- **Given** an `X-Run-Id` header in the response, **When** the client receives it, **Then** they can correlate costs with their internal records.
- **Given** `external_metadata` is missing required fields (`listing_id`, `broker_id`, `user_id`) or the `TokenUsage` cost is `null`, **When** the chat request completes, **Then** the row is marked `invalid` and queued for manual reconciliation.

_Kỹ thuật: Alembic migration for TokenUsage/Run external_metadata, update `app/services/token_tracking_service.py`. **AD-29** cost attribution; FR-37 patterns reused. Not AD-28._
---

### Story 18.8: Rate Limiting + Tenant Isolation

As a workspace owner,
I want rate limits enforced per workspace and per client,
So that no single client can degrade service for others.

**Acceptance Criteria:**
- **Given** a public chat endpoint is called, **When** the rate limit is exceeded, **Then** 429 is returned with a `Retry-After` header.
- **Given** a PAT is validated, **When** the request is processed, **Then** the PostgreSQL RLS context is set (`SET LOCAL app.current_client_id`).
- **Given** RLS is active, **When** any query runs, **Then** rows are filtered by `client_id` automatically.
- **Given** a request with a valid PAT but no `client_id` in a workspace that requires one, **When** the rate limiter or RLS check runs, **Then** the request is rejected with 403 and does not reach the database.

_Kỹ thuật: Middleware in `app/middleware/tenant_context.py`, rate limiter with Redis. **AD-29** + **AD-31**, NFR-MULTI-1. **Prerequisite:** AD-31 composite RLS design accepted; if AD-31 is not yet accepted, this story is conditional and may be split into an AD-31 prerequisite plus implementation story._

---


---


## Epic 21: Lead Gen Intelligence `[in-progress]` *(umbrella

> **Epic Goal:** Umbrella / tracking epic cho hệ sinh thái săn lead. Implementation chi tiết đã phân tán sang các epic con: E23 (Lead Capture, Real-Time Enrichment & Automated Outreach), E24 (Enterprise Lead Conversion & Multi-Channel Outreach + Team CRM), E25 (Platform Administration & Multi-Tenant Operations), E26 (Autonomous Lead Missions & Deep Sales Research). Epic 21 detailed stories (21.1–21.21) below are **superseded** by E23–E26 stories; kept for historical traceability.

**Status:** `[in-progress]`  
**Governed by Architecture Spines:** `architecture-medirus-social-integration-2026-08-15`, `architecture-linkedin-b2b-2026-08-15`, `epic21-architecture-update.md` (AD-31 to AD-49).  
**UX Contracts (đã lưu trữ):** `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-lead-intelligence-panel.md`, `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-workspace-mode-switch.md`, `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-sidebar-onboarding.md`, `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-positive-reply-notifications.md`. UX chuẩn hiện tại: `ux-designs/ux-Nowing-2026-08-15/`.

---

### Story 21.1: Intent Signal Detection

As a sales development representative or investor,
I want to detect buying signals from target companies and market posts (funding, hiring surges, tech stack changes, executive moves, social buy/sell requests),
So that I can reach out at the exact moment of highest conversion intent.

**Acceptance Criteria:**
- **Given** a monitored company or social feed in workspace, **When** signals are detected, **Then** funding events, job postings, tech stack changes, and executive moves are surfaced with `signal_type`, `confidence` (float 0.0–1.0), `source_url`, and `detected_at` timestamp.
- **Given** a signal is detected, **When** stored, **Then** it writes a `SignalEvent` row (with `id: UUID`, `workspace_id`, `client_id`) and a redacted `Memory` row of type `semantic` with tag `lead_signal` and `source_uuid: UUID`, `source_entity_type: 'signal_event'` (AD-44).
- **Given** a signal trigger is configured, **When** it fires, **Then** it uses an AD-33 `AlertRule` template with `capability_id` set to a registered signal capability (e.g. `funding.signal`, `hiring.signal`) and `notification_channels` (`in_app`, `telegram`, `email`).
- **Given** a signal scan runs, **When** metered, **Then** LLM token costs go to `TokenUsage`, and the business scan event writes to `BillingEvent` with `usage_type = "signal_scan"`.

_FR-63 · AD-31 · AD-33 · AD-37 · AD-44_

---

### Story 21.2: Lead Scoring & Prioritization

As a sales manager,
I want leads automatically scored and ranked by conversion likelihood (Fit Score & Intent Score),
So that my team focuses attention on the highest-value prospects.

**Acceptance Criteria:**
- **Given** a lead list, **When** scored by `LeadScoringService`, **Then** each lead receives a composite score ($0.0 \le \text{Score} \le 100.0$) calculated as: $\text{Composite} = 0.5 \times \text{FitScore} + 0.5 \times \text{IntentScore}$.
- **Given** computed scores, **When** displayed on UI, **Then** badges render in 3 color tiers (`🟩 Hot >= 80`, `🟨 Warm 50-79`, `⬜ Cold < 50`) with inline breakdown factors in a clickable popover.
- **Given** a score calculation completes, **When** persisted, **Then** it writes a `LeadScore` row (`id: UUID`, `workspace_id`, `client_id`, `factors_json`, `computed_at`) and records a `BillingEvent` row with `usage_type = "lead_scoring"`.
- **Given** vector search is unavailable, **When** scoring runs, **Then** it falls back to heuristic rule-based firmographic scoring without failing the request.

_FR-64 · AD-31 · AD-38 · AD-42_

---

### Story 21.3: Vietnam Phone & Contact Waterfall Engine

As an SDR or real estate broker in Vietnam,
I want a multi-tiered phone resolution engine that unlocks hidden mobile numbers from scraped listings with real-time verification and auto-refund SLA,
So that I obtain verified, callable phone numbers without wasting credits on dead contacts.

**Acceptance Criteria:**
- **Given** a raw lead or scraped property listing (Batdongsan, Muaban, Chotot), **When** phone resolution is triggered, **Then** `PhoneWaterfallEngine` executes a 3-tier fallback sequence:
  1. *Tier 1 (Batdongsan/Muaban Token Pool):* Uses internal session token pool with Redis Mutex rotation (`batdongsan:token:{id}`) to decode masked phone numbers (`0908 123 ***` $\to$ `0908 123 456`).
  2. *Tier 2 (Chotot Mobile API):* Fallbacks to Chotot Mobile API `/v1/public/ad-listing/{id}?phone=true` with device UUID spoofing.
  3. *Tier 3 (Zalo UID & Carrier Prefix Verification):* Validates carrier prefix (Viettel, VNPT, Mobi) and performs passive HLR/Zalo verification.
- **Given** successful phone resolution, **When** contact is stored, **Then** raw phone is encrypted via AES-256 in `VerifiedContact` table (PII Vault, AD-25) and masked in standard API responses (`0908***456`).
- **Given** phone resolution succeeds, **When** billed, **Then** it debits 1.5 credits (1,500đ) into `BillingEvent` with `usage_type = "contact_enrichment"`. If all tiers fail, 0 credits are debited.
- **Given** a user reports a dead/disconnected number within 24h, **When** verified, **Then** `BillingService.auto_refund_lead()` refunds 100% credits back to `User.credit_micros_balance` and marks the number `invalid`.

**Validation & Testing:**
- Unit test: `test_waterfall_failover_circuit.py` — verifies transition Tier 1 $\to$ Tier 2 $\to$ Tier 3.
- Unit test: `test_pii_encryption_at_rest.py` — asserts phone is encrypted in DB and redacted in logs.
- Integration test: `test_auto_refund_credit_ledger.py` — verifies credit refund on dead number report.

_FR-65 · AD-25 · AD-31 · AD-36 · AD-42 · Nghị định 13/2023/NĐ-CP_

---

### Story 21.4: Outbound Prospecting Automation & Panel

As a sales team,
I want to create multi-step outbound email sequences connected to dynamic lead lists in a 2-panel split interface,
So that I can scale personalized outreach while tracking live delivery, open, and reply rates.

**Acceptance Criteria:**
- **Given** a lead list, **When** a sequence is created, **Then** it uses independent Bounded Context tables (`Sequence`, `SequenceStep`, `SequenceEnrollment`, `SequenceEvent`, `SequenceRun`) with `id: UUID`, `workspace_id`, `client_id` (AD-39, not polluting `automations` table).
- **Given** step execution, **When** personalized emails are sent via Amazon SES / SMTP, **Then** Jinja template renders lead attributes (name, company, property details) and records `BillingEvent` (`usage_type = "email_send"`).
- **Given** inbound email replies, **When** received via SES webhook / IMAP idle, **Then** `ReplyClassifier` detects positive replies and dispatches instant notifications to user's Telegram / In-app inbox.

_FR-66 · AD-31 · AD-33 · AD-39 · AD-42_

---

### Story 21.5: CRM Integration & Lark Base / Google Sheets 1-Click Sync

As a sales operations manager,
I want to sync lead data bi-directionally with HubSpot, Salesforce, Lark Base, and Google Sheets,
So that reps work seamlessly within their existing company workflows.

**Acceptance Criteria:**
- **Given** an authorized CRM connection, **When** lead data changes, **Then** `CrmSyncService` executes read-first deduplication before pushing records to prevent overwriting existing CRM data (AD-40).
- **Given** a user triggers "Export to Lark Base / Google Sheets", **When** processed by Celery worker, **Then** it batches rows (500 records/chunk) with column type mapping (Text, Phone, SingleSelect, Email) using idempotency header `X-Nowing-Sync-Id`.
- **Given** local Vietnam CRMs (Pancake, Haravan, KiotViet, Getfly), **When** configured, **Then** webhook payloads are dispatched on lead status update events.

_FR-67 · AD-3 · AD-31 · AD-40_

---

### Story 21.6: Vietnam Outbound Automation

As a Vietnamese sales representative or real estate agent,
I want 1-click Zalo outreach assistance and Telegram notifications for high-intent leads,
So that I can communicate with prospects on Vietnam's primary messaging channels (85%+ open rate) safely without account ban risks.

**Acceptance Criteria:**
- **Given** a verified lead with phone number, **When** SDR clicks `[ 💬 Nhắn Zalo ]` in UI, **Then** the client opens direct deep-link `https://zalo.me/{phone}` with AI pre-composed personalized greeting message based on listing details (Assisted Outbound Co-pilot mode, 100% ToS compliant).
- **Given** an enterprise workspace with connected Zalo OA, **When** official transactional/meeting notifications are triggered, **Then** backend sends official ZNS (Zalo Notification Service) templates via Zalo OpenAPI.
- **Given** a lead showing positive buying signal or reply, **When** triggered, **Then** Telegram Bot sends instant rich alert with inline action buttons (`[ Xem Lead ]`, `[ Gọi ngay ]`).

_FR-68 · AD-31 · AD-41 · AD-SOC-7_

---

### Story 21.7: Outcome-Based Pricing & Transparent Credit Ledger

As a sales team founder,
I want a transparent economic model with $0 cost for AI Chat & Sequencer and pay-as-you-go credits for verified leads and booked meetings,
So that software costs directly reflect business value generated.

**Acceptance Criteria:**
- **Given** any workspace, **When** using AI Chat, transforming tables, creating sequences, or exporting CSVs, **Then** cost is 0 credits ($0.00).
- **Given** enrichment or outcome events, **When** recorded, **Then** `BillingEvent` debits `User.credit_micros_balance`:
  - Verified Phone Unlock: 1.5 credits (1,500đ / $0.06).
  - Deep Research Dossier: 5.0 credits (5,000đ / $0.20).
  - Qualified Meeting Booked (`OutcomeEvent`): 50.0 credits (50,000đ / $2.00).
- **Given** the usage dashboard, **When** viewed, **Then** it renders real-time donut & bar charts breakdown by service (`AI Generation`, `Web Search`, `Social Media`, `Phone Waterfall`) with `[ 🎁 Claim Promo Code ]` input.

_FR-69 · AD-8 · AD-10 · AD-31 · AD-42_

---

### Story 21.8: Social Ingress via Medirus Integration — Foundation

As a B2B sales development representative or real estate investor,
I want a foundation to ingest social posts via Medirus (`/Users/luisphan/Documents/GitHub/Medirus`),
So that I can capture real-time conversations and extract contact numbers without building scrapers from scratch.

**Baseline Scope (Done):**
- PostgreSQL schema `social_monitored_targets` and `social_posts` with unique constraint `(platform, external_post_id)`.
- `SocialEntityExtractor` for Vietnamese phone/price/location/intent extraction (50ms ReDoS timeout).
- Redis Stream `stream:social:raw_posts` producer from Python `MedirusSocialAdapter`.
- Unit and integration tests for regex and Redis stream.

**Deferred to Stories 21.8a–f:**
- StreamableHTTP MCP transport (21.8a).
- Redis Stream consumer Celery wiring (21.8b).
- Multi-domain social target expansion (21.8c).
- Universal scrape target mapper (21.8d).
- Per-account proxy and cookie binding (21.8e).
- Medirus governance and health integration (21.8f).

**Validation & Testing:**
- Unit test: `test_obfuscated_phone_regex.py` — verifies extraction of 10+ obfuscated VN phone variants.
- Unit test: `test_phone_regex_redos_safety.py` — asserts execution $\le 50$ms on pathological input strings.
- Integration test: `test_social_redis_stream.py` — verifies Redis Stream producer and consumer.

**Status:** `[done]` foundation; `[reopened]` via 21.8a–f.

_AD-SOC-1 · AD-SOC-2 · AD-SOC-4 · AD-SOC-5 · AD-SOC-6 · AD-SOC-7_

---

### Story 21.8a: Medirus Universal Ingress Productionization

As a Nowing B2B sales development representative and real estate investor,
I want Medirus social ingress to run over MCP streamable-http, support every configured platform, process the Redis stream end-to-end, and expose health/governance telemetry,
so that I can ingest leads from any vertical reliably, without spawning Node subprocesses, without duplicate posts, and without losing data when Medirus throttles or proxies fail.

**Consolidated from Stories 21.8a–f:**
- 21.8a: MCP StreamableHTTP transport
- 21.8b: Redis Stream consumer Celery wiring
- 21.8c: Multi-domain social target expansion
- 21.8d: Universal scrape target mapper
- 21.8e: Per-account proxy and cookie binding
- 21.8f: Medirus governance and health integration

**Acceptance Criteria:**
1. **Given** `MEDIRUS_MCP_URL`, `MEDIRUS_MCP_API_KEY`, `MEDIRUS_CONSUMER_ID` configured, **When** the adapter runs, **Then** it uses `mcp.client.streamable_http.streamablehttp_client` with Bearer auth and `X-Consumer-Id` headers, and reuses sessions across calls.
2. **Given** a tool call, **When** Medirus returns JSON, **Then** the client parses `success`, `data`, `meta` (incl. `datasetArtifactPath`), and `summary` correctly, and empty/non-JSON responses degrade safely.
3. **Given** `XACT_4291`, `PROXY_EXHAUSTED`/`XACT_5030`, `ACCOUNT_HIBERNATION`, `XACT_4010`, `XACT_5000`, **When** they occur, **Then** the client raises `MedirusMcpError` with `code`, `retry_after`, `suggested_action`; the scheduler retries 4291 after `retry_after`, pauses target on hibernation/proxy exhaustion, and stops on auth expired.
4. **Given** messages in `stream:social:raw_posts`, **When** Celery beat enqueues `process_social_stream` every 30 seconds, **Then** the consumer group `social_processors` persists posts to `SocialPost`, creates `Lead` for high-intent posts, evaluates `AlertRule`, ACKs, and DLQs failures.
5. **Given** `POST /workspaces/{id}/social-monitored-targets`, **When** any supported platform is used, **Then** it is accepted and persisted. Supported: `facebook_group`, `facebook_page`, `twitter_keyword`, `twitter_user`, `tiktok_hashtag`, `chotot_category`, `shopee_keyword`, `topcv_search`, `vietnamworks_search`, `linkedin_company`, `batdongsan_category`, `masothue_lookup`, `b2b_registry_search`.
6. **Given** an existing target, **When** `GET`/`PATCH`/`DELETE` endpoints are called, **Then** the operation succeeds with workspace-scoped tenancy and permission check.
7. **Given** a `SocialMonitoredTarget`, **When** `UniversalScrapeTargetMapper.map(target)` runs, **Then** it returns `(tool_name, arguments)` for the matching Medirus tool (Facebook/Twitter named tools or `x_scrape` for VN domains; fallback to `x_crawl_post`).
8. **Given** a target with `account_id`/`proxy_url`, **When** the scheduler runs, **Then** the request includes those values; fallback to `MEDIRUS_FACEBOOK_ACCOUNT_ID` or `x_facebook_list_accounts`; bindings stored in `medirus_proxy_bindings`.
9. **Given** admin telemetry, **When** `x_governor_status` and `x_admin_stream_metrics` are called, **Then** health/proxy/quota and stream lag metrics are returned; and `x_admin_stream_alerts` breaches send admin Telegram/Email alerts.
10. **Given** the implementation complete, **Then** unit/integration tests cover transport, error matrix, mapper, stream end-to-end, and an opt-in MCP smoke test.

**Validation & Testing:**
- Unit test: `test_medirus_mcp_client.py` — session reuse, auth headers, envelope parsing, error codes.
- Unit test: `test_medirus_mapper.py` — all 13 platforms return correct tool/args.
- Integration test: `test_social_redis_stream.py` — producer/consumer end-to-end.
- Optional smoke: `test_medirus_mcp_smoke.py` — live daemon `list_tools()`.

**Status:** `[ready-for-dev]`

_AD-SOC-1 · AD-SOC-2 · AD-SOC-3 · AD-SOC-4 · AD-SOC-5 · AD-SOC-6 · AD-SOC-7 · AD-SOC-8 · AD-SOC-9 · AD-SOC-10 · AD-SOC-11 · TRINITY-4_

---

### Story 21.8b: Redis Stream Consumer Celery Wiring
*Status: done.* Consolidated into 21.8a; kept for historical traceability. Registers `process_social_stream` as Celery beat task.

_AD-SOC-4 · AD-SOC-6 · AD-SOC-7_

### Story 21.8c: Multi-Domain Social Target Expansion
*Status: done.* Consolidated into 21.8a; kept for historical traceability. Expands platform enum to 13+ platforms.

_AD-SOC-9 · AD-SOC-1_

### Story 21.8d: Universal Scrape Target Mapper
*Status: done.* Consolidated into 21.8a; kept for historical traceability. Maps `SocialMonitoredTarget` to Medirus tool and arguments.

_AD-SOC-9 · AD-SOC-4_

### Story 21.8e: Per-Account Proxy and Cookie Binding
*Status: done.* Consolidated into 21.8a; kept for historical traceability. Per-account Medirus account and proxy binding.

_AD-SOC-3 · AD-SOC-11_

### Story 21.8f: Medirus Governance and Health Integration
*Status: done.* Consolidated into 21.8a; kept for historical traceability. Admin telemetry and alert hooks.

_AD-SOC-11 · AD-SOC-7_

### Story 21.8g: Medirus MCP Chat Connector
*Status: done.* Consolidated into 21.8a; kept for historical traceability. MCP chat connector integration.

_AD-SOC-1 · AD-SOC-4_

---

### Story 21.9: Executive Decision Maker Mapping & B2B Lead Outreach

As an enterprise sales team or SaaS founder,
I want to identify C-Level executives and HR leaders of expanding companies,
So that I can initiate personalized outreach and CRM synchronization.

**Acceptance Criteria:**
- **Given** a target company (`company_slug` or company name), **When** `LinkedInCompanyService.enrich_executives()` runs, **Then** it executes public Google SERP dorking (`site:linkedin.com/in/ "Company" ("CEO" OR "Director" OR "Founder")`) avoiding login wall, extracting public professional leadership profiles into `linkedin_companies.decision_makers JSONB` in strict compliance with Nghị định 13/2023/NĐ-CP.
- **Given** an AI Agent session, **When** calling `linkedin_lookup_company_executives(company_name)` or `social_search_posts(platform, intent, keyword)`, **Then** verified leadership names, titles, and public contact signals are returned.

_AD-LI-4 · AD-LI-6_

---

### Story 21.10: 1-Click Reverse-ICP from Website / Project URL

As a business owner or broker,
I want to paste my website domain or a real estate project link and have Nowing automatically generate the Ideal Customer Profile (ICP), search filters, and lead table,
So that I can launch targeted lead discovery in under 10 seconds without manual prompt writing.

**Acceptance Criteria:**
- **Given** a valid URL (e.g. `vinhomes.vn`, `topcv.vn`, or project landing page), **When** `ReverseIcpService.analyze_url(url)` executes, **Then** `FastCrawler` extracts OpenGraph tags, schema JSON-LD, and hero content within 2.5s.
- **Given** extracted metadata, **When** processed by `LLMBundle`, **Then** it generates `ReverseIcpResponse`: Value Proposition, 3 Target Buyer Personas (Title, Industry, Company size), Suggested Search Queries, Negative Keywords, and Auto-configured Filter Presets.
- **Given** generated ICP response, **When** returned to frontend, **Then** the UI auto-populates the Multi-Table filter bar and pre-fills the chat prompt box with ready-to-run discovery tasks.

_FR-80 · AD-31 · AD-37_

---

### Story 21.11: Actionable Turn Dispatches

As an active user in the split-view chat interface,
I want AI responses to include contextual 1-click execution chips (Suggested Action Pills),
So that I can advance lead workflows (decode numbers, trigger Zalo drafts, find similar leads) with zero typing friction.

**Acceptance Criteria:**
- **Given** any discovery or scraper chat turn completion, **When** `ChatOrchestrator` emits response stream, **Then** it appends structured JSON `suggested_actions`: array of `{ id, label, icon, action_type, prompt_template, cost_credits, payload }` (max 3 pills).
- **Given** action pills rendered below chat bubble, **When** user clicks a pill (e.g. `[ 📱 Giải mã 9 SĐT (13.5 credits) ]`), **Then** frontend dispatches the linked action immediately without requiring user re-typing.
- **Given** action execution, **When** table rows update via Zero-cache, **Then** newly affected cells flash a brief green pulse highlight (`1s ease-out`).

_FR-81 · AD-31 · UX-Contract-Lead-Panel_

---

### Story 21.12: Viral Social Outbound Co-pilot

As a founder or real estate influencer,
I want AI to analyze high-performing viral posts in my industry across Facebook, X, and TikTok, learn my voice, and rewrite proven formats into original lead-magnet posts,
So that I can build an organic inbound lead engine alongside outbound prospecting.

**Acceptance Criteria:**
- **Given** user's social profile handle or sample writings in `Content Mode`, **When** `VoiceProfileLearner` runs, **Then** it analyzes tone, sentence structure, hook patterns, and vocabulary, saving a `VoiceProfile` record in Knowledge Base (`tag: "voice_profile"`).
- **Given** industry niche keywords, **When** `ViralPostAnalyzer` queries Medirus feed, **Then** it identifies outlier posts (engagement $\ge 3\times$ author baseline), categorizes "Why it worked" (`contrarian_hook`, `story_shift`, `value_list`), and generates draft variations matching user's voice.
- **Given** generated post draft, **When** presented on UI, **Then** the user reviews, edits, and copies the post (Human-in-the-loop: AI never auto-posts to user's personal account).

_FR-82 · AD-SOC-1 · AD-SOC-6_

---

### Story 21.13: Multi-Table Tabs & Send/Export Hub

As a sales rep managing multiple target campaigns,
I want a browser-tabbed spreadsheet interface supporting multiple simultaneous lead tables with live Zero-cache sync and multi-format export,
So that I can switch between property types, industries, and candidate lists without losing filter state.

**Acceptance Criteria:**
- **Given** a workspace with multiple lead tables, **When** user opens the workspace, **Then** the top toolbar renders scrollable tabs (`TableTabs`), persisting active tab ID in URL query parameter `?table={id}`.
- **Given** active table view, **When** backend streams new leads from scrapers, **Then** Zero-cache (`zero.nowing.net`) updates the reactive table grid with sub-100ms latency without full-page reload.
- **Given** table export, **When** clicking `Send & Export ⌄`, **Then** options modal allows: (1) `Download CSV`, (2) `Sync to Lark Base`, (3) `Sync to Google Sheets`, (4) `Share Read-only Team Link`.

_FR-83 · AD-31 · AD-40 · Zero-Cache-Publication_

---

### Story 21.14: Smart Whitelist & Do-Not-Call (DNC) Compliance Engine

As a compliance manager and sales leader,
I want to manage Do-Not-Call / Exclusion lists for contacts and domains with CSV bulk import,
So that Nowing automatically blocks outreach to existing clients, competitors, and opt-out leads, ensuring strict compliance with Decree 91/2020/NĐ-CP.

**Acceptance Criteria:**
- **Given** a workspace DNC list, **When** importing CSV or adding individual phone/email/domain, **Then** records are persisted in `workspace_dnc_records` with fields `(workspace_id, entity_type, entity_value, reason, added_by_user_id)`.
- **Given** an active Outbound Sequence, AI Agent session, or phone decode action, **When** a candidate lead matches any DNC rule, **Then** the outreach action is immediately aborted with status `blocked_by_dnc`, and 0 credits are charged.
- **Given** customer right-to-delete requests (Decree 13/2023/NĐ-CP), **When** admin invokes `DELETE /api/leads/{id}/pii`, **Then** all raw PII records are permanently purged within 60s while preserving anonymous aggregated analytical metrics.

_FR-84 · AD-25 · AD-31 · Nghị định 91/2020/NĐ-CP · Nghị định 13/2023/NĐ-CP_

---

### Story 21.15: Unified Multi-Source AI Lead Generation Orchestrator & Universal Scraper Adapters

As an active sales rep or researcher,
I want to describe my target prospect in natural language in the chat,
So that Nowing's AI Orchestrator automatically plans and triggers parallel searches across ALL available scrapers (Batdongsan, Chợ Tốt, TopCV, ITviec, Masothue, Mua Sắm Công, Facebook Groups, Twitter, Telegram, Google SERP), deduplicates results, enriches verified phone numbers, and streams a structured Lead Table in real-time.

**Acceptance Criteria:**
- **Given** the multi-source scraper ecosystem, **When** `LeadSourceAdapter` abstract base class is defined, **Then** it enforces 3 standardized methods: `search_leads(workspace_id, query)`, `normalize_lead(raw_record)`, and `extract_contact_candidates(raw_record)`.
- **Given** existing implemented scrapers, **When** retrofitted, **Then** 5 concrete adapters are implemented and registered into `LeadSourceAdapterRegistry`:
  1. `BatdongsanLeadAdapter` (Batdongsan.com.vn & Muaban.net BĐS)
  2. `ChototLeadAdapter` (Chợ Tốt Nhà, BĐS, Xe, Đồ điện tử)
  3. `JobMarketLeadAdapter` (TopCV & ITviec recruitment postings)
  4. `EnterpriseProcurementLeadAdapter` (Masothue & Cổng Mua Sắm Công)
  5. `SocialLeadAdapter` (Facebook Groups & Twitter Feed via Medirus)
- **Given** a chat prompt (e.g. *"Tìm 30 công ty IT tại Hà Nội và 20 môi giới BĐS Cầu Giấy"*), **When** `LeadGenOrchestrator` executes, **Then** it decomposes the query into sub-tasks and invokes all relevant scraper adapters concurrently via `asyncio.gather(return_exceptions=True)`.
- **Given** raw multi-source streams, **When** ingested, **Then** `EntityDeduplicationService` unifies duplicates by Phone/Email/TaxID into standard `Lead` records.
- **Given** lead creation, **When** persisted, **Then** Zero-cache (`zero.nowing.net`) streams rows directly into the active Table tab with cell highlight animation.

_FR-85 · AD-31 · AD-37 · AD-44_

---

### Story 21.16: Nowing Split-View Canvas & Workspace Modernization

As a workspace user,
I want a 2-panel split canvas (340px Chat Co-pilot on the left + Resizable Dynamic Canvas on the right) with Mint Green theme, Sọc Caro grid background, bi-directional context sync, and 100% production-ready real APIs,
So that I can interactively chat with AI while inspecting, filtering, and managing real-time leads, research reports, and automations simultaneously without placeholder mocks.

**Acceptance Criteria:**
- **Given** `/dashboard/[workspace_id]/new-chat/[[...chat_id]]`, **When** loaded, **Then** it renders a Split-View (Chat Left + Dynamic Canvas Right) with a draggable divider (`cursor: col-resize`), double-click reset to 340px, and full-screen toggle.
- **Given** the visual system, **When** rendered, **Then** it applies CSS Design Tokens: Emerald `#10B981`, Sọc Caro Grid Paper background, font `Plus Jakarta Sans` and `JetBrains Mono` numbers with proportional sizing (13.5px body, 11px uppercase headers, h-10 row height).
- **Given** user navigation, **When** clicking the 4-Mode Switcher, **Then** the canvas switches smoothly between `Leads Matrix`, `Research Studio`, `Automation Flow`, and `Scraper Health` without losing chat history.
- **Given** real features integration, **When** interacted with, **Then** Credits balance dynamically tracks `currentUserAtom`, Empty State renders 1-click Quickstart Action cards, Research Studio exports real `.md` downloads and printable PDF, and Scraper / Automation tabs connect to live backend APIs.

_FR-86 · AD-31 · UX-Contract-Lead-Panel_

---

### Story 21.17: Complete Origami Landing Page & Public Site Transformation

As a prospective visitor,
I want a world-class, clean, editorial-style Landing Page with 10 full sections, interactive 3-tab product demo, 12 verticals menu, and clear $0 pricing,
So that I immediately understand Nowing's value proposition as Vietnam's #1 AI Lead Intelligence Platform.

**Acceptance Criteria:**
- **Given** `nowing_web/app/(home)/page.tsx`, **When** deployed, **Then** it replaces the old homepage with the 10-section structure from `landing-page.html`:
  - Section 1: Hero Header with Mint Origami Logo, Badge, Sọc Caro background.
  - Section 2: Interactive 3-Tab Product Showcase (`Lead Generation`, `Data Enrichment`, `Viral Content`).
  - Section 3: Value Metrics & Live Data Feed Counter.
  - Section 4: 12 Industry Verticals Grid (BĐS, Tuyển dụng, Bán sỉ, F&B, Logistics...).
  - Section 5: Step-by-Step Workflow ("From URL to 1000 Leads in 3 Clicks").
  - Section 6: Compare Table (Nowing vs. Apollo / Clay / Manual Scraping).
  - Section 7: Live Pricing Matrix ($0 Chat & Sequencer).
  - Section 8: Affiliate Partner Banner (15% Recurring Commission).
  - Section 9: FAQ Accordion & Knowledge Guide Teaser.
  - Section 10: Final CTA & Editorial Footer.
- **Given** site branding, **When** loaded, **Then** favicon, open-graph cards, and navbar brand render the new **Origami Mint Green Logo**.

_FR-87 · UX-Design-Landing-Page_

---

### Story 21.18: Partners Affiliate Portal & $0 Pricing Page Deployment

As an affiliate partner or agency,
I want dedicated `/pricing` and `/partners` pages with commission tracking and Stripe/VietQR payout ledger,
So that I can refer clients and earn 15% lifetime recurring commissions.

**Acceptance Criteria:**
- **Given** `/pricing`, **When** viewed, **Then** it displays $0 Free Tier (Unlimited Chat, Sequencer, CSV export) and transparent Credit Pay-as-you-go table for Phone Unlock & Deep Research.
- **Given** `/partners`, **When** an agency applies, **Then** it generates unique referral links with cookie tracking (30 days) and registers a Partner Profile in the database.

_FR-88 · AD-42_

---

### Story 21.19: Lead Source Adapter Live Data Integration & Persistence

As a sales rep or real estate broker in Vietnam,
I want to describe my target prospects in natural language in chat and get a live multi-source lead table,
So that I can immediately see, persist, and act on verified BĐS, recruitment, and company leads without manual scraping.

**Acceptance Criteria:**

- **Given** a chat prompt like "Tìm 20 nhà đất Hà Nội giá dưới 5 tỷ" or "Tìm công ty logistics tuyển dụng tại TP.HCM", **when** the user sends it, **then** the main agent can trigger `multi_source_lead_gen` and receive a formatted markdown table.
- **Given** the `multi_source_lead_gen` capability, **when** executed, **then** it calls `LeadGenOrchestrator` which dispatches the right adapters (`batdongsan`, `chotot`, `topcv`, `itviec`, `enterprise`) concurrently with `asyncio.Semaphore(5)` and 12s timeout.
- **Given** each adapter, **when** it runs, **then** it calls the existing live scraper function and returns `RawLeadRecord`s with data shapes the `normalize_lead` method can consume.
- **Given** normalized leads, **when** persistence is triggered, **then** `LeadBatchService.ingest_batch` is used to create `Lead` and `VerifiedContact` rows with correct `value_hmac`, DNC filtering, and PII encryption.
- **Given** a lead with phone or email, **when** persisted, **then** `VerifiedContact` is created with `verification_status="verified"`, `consent=True`, `legal_basis="legitimate_interest"`.
- **Given** job-market leads without direct contact, **when** persisted, **then** `Lead` is still created using `company_name` for `value_hmac` and no `VerifiedContact` is created.
- **Given** the feature, **when** `ruff check` and `pytest` run, **then** lint/type errors are 0 and relevant tests pass.

_FR-89 · AD-42 · AD-44_

---

### Story 21.20: Extend Multi-Source Lead Gen Adapters

As a sales rep or real estate broker in Vietnam,
I want `multi_source_lead_gen` to also cover the sources it currently advertises but does not yet wire (`muaban_bds`, `vn_jobs`/`VietnamWorks`, `Mua Sắm Công` / `muasamcong`),
So that the prompt, routing, capability description, and adapter registry stay consistent and those sources are searchable through the same natural-language tool.

**Acceptance Criteria:**

- **Given** a BĐS-related chat prompt, **when** `multi_source_lead_gen` runs, **then** `MuabanBdsLeadAdapter` is dispatched alongside `batdongsan` and `chotot`, calls `scrape_muaban_bds`, and returns `RawLeadRecord`s with `degraded` handling consistent with 21.19.
- **Given** a recruitment-related chat prompt, **when** `multi_source_lead_gen` runs, **then** `VnJobsLeadAdapter` calls `aggregate_jobs(..., ctx=None)` to fetch across TopCV/ITviec/VietnamWorks without self-persisting, and `VietnamWorksLeadAdapter` is dispatched only when the query explicitly mentions "vietnamworks".
- **Given** a public-procurement-related chat prompt, **when** `multi_source_lead_gen` runs, **then** `MuaSamCongLeadAdapter` calls `MuasamcongScraper.search_tenders()` and returns company/tender leads.
- **Given** the new adapters are registered, **when** `LeadSourceAdapterRegistry.resolve_adapters_for_intent(query)` is called, **then** it returns the right adapters and avoids duplicate calls across `vn_jobs`/`vietnamworks`/`job_market`.
- **Given** the feature, **when** `ruff check` and `pytest` run, **then** lint/type errors are 0 and relevant tests pass.

_FR-85 · FR-43 · FR-44 · FR-45 · FR-46 · AD-42_

---

### Story 21.21: Deterministic Confidence Gate & Selective Micro-LLM Fallback Worker

As a sales rep or lead researcher,
I want scraped lead records to be automatically classified by schema completeness and only the truly incomplete records to be selectively enriched by a lightweight micro-LLM,
So that lead data completeness reaches ≥98% while keeping LLM token cost near $0 and maintaining sub-second deterministic parsing speed.

**Acceptance Criteria:**

- **Given** raw records processed by Pass 1 deterministic parsers (`parsers.py` / `normalize_lead()`), **When** schema completeness is evaluated after normalization, **Then** each record receives a `schema_completeness_score` based on the ratio of required fields successfully matched (Phone, Price, Address District, Area, Title):
  - `schema_completeness_score >= 0.85`: Record goes directly to Data Plane (Deduplication → Scoring → Persistence) with **0 LLM calls**.
  - `0.70 <= schema_completeness_score < 0.85`: Record goes to Data Plane but is marked `needs_enrichment = True` for non-blocking async batch enrichment.
  - `schema_completeness_score < 0.70` OR missing critical required fields (Phone, Price, or District-level Address): Record is enqueued to `MicroExtractionWorker`.
- **Given** an enqueued low-confidence record, **When** `MicroExtractionWorker` processes it, **Then** it isolates ONLY the ambiguous text snippet using Anchor Sliding-Window regex (`lh`, `sđt`, `alo`, `zalo`, `không`, `chín`...) capped at **≤ 250 characters (≤ 200 input tokens)**, supports dynamic micro-batching (5–10 snippets/call) with `asyncio.Semaphore(20)`, and routes to Tier 1 Model (Google Gemini Flash Free / Local Qwen via `HybridLLMRouter` per AD-103).
- **Given** the Micro-LLM returns an extraction result, **When** the result is received, **Then** the extracted values (phone digits, numeric price, district) are **re-validated** against Pass 1 Regex/Schema rules (E.164 phone format, 1900/1800 suppression, positive price). Validated fields are merged **ONLY into missing (`None`) fields** without overwriting valid Pass 1 fields; LLM output failing re-validation is discarded.
- **Given** extracted contact information, **When** persisted, **Then** raw phone numbers are immediately encrypted via AES-256 (`VerifiedContactEncryption`), blind `phone_hmac` is generated for deduplication, and database update executes via atomic `COALESCE` SQL to ensure zero-locking and immediate Zero-cache WAL synchronization (`zero.nowing.net`).
- **Given** a batch of 100 scraped records from any adapter (Batdongsan, Chotot, Muaban, TopCV, ITviec), **When** end-to-end extraction completes, **Then** ≥85% of records bypass LLM entirely (confidence ≥ 0.85 after Pass 1), and total LLM token spend across the batch is **< 4,000 tokens** (avg < 40 tokens per micro-extraction call).
- **Given** `MicroExtractionWorker` encounters a Tier 1 model timeout (>2.0s per call, >3.5s per batch) or HTTP 429 rate limit, **When** the circuit breaker trips, **Then** it gracefully degrades: the record is persisted with its original low confidence score and `needs_enrichment = True`, no error is raised, and the worker continues processing remaining records.
- **Given** the feature is deployed, **When** regression tests in `tests/unit/lead_intelligence/` run against a 100-record Golden Dataset (covering Vietnamese word numbers, homoglyphs, and false-positive traps like "không thương lượng"), **Then** Phone F1 score improves from baseline ~85% to ≥95% without regression on records that were already passing Pass 1.
- **And** the existing `LeadGenOrchestrator` and `EntityDeduplicationService` interfaces remain unchanged — `MicroExtractionWorker` operates as a post-normalization enrichment step that feeds back into the existing pipeline.

_FR-85 · AD-103 · AD-119 (Rules 1-3, 6) · Decree 13/2023 Compliance_

---

### Story 26.25: Customer Location Profile Selector with Progressive Disclosure

As a sales rep or broker in Vietnam,
I want to specify where my target customers live, work, and transact using a structured province/district/ward selector that starts simple and expands only when I need more detail,
So that lead searches match the right geography without overwhelming me with too many fields up front.

**Acceptance Criteria:**
- **Given** the Playbook Builder reaches the location step, **When** the user opens it, **Then** a `LocationSelector` component is displayed with a required Province/Thành phố combobox, an optional Quận/Huyện multi-select that appears after a province is selected, and an optional Phường/Xã multi-select collapsed behind a "Khu vực chi tiết (nâng cao)" toggle.
- **Given** the location type row, **When** the user sees it, **Then** the default is "both" (residence + transaction) and the user can switch to "customer_residence", "customer_work", or "transaction".
- **Given** a smart-search text box, **When** the user types a ward, district, province, or common alias ("HCM", "Saigon", "Hà Nội", "Ha Noi"), **Then** the system normalizes Unicode and diacritics, suggests matching GSO/TCTK codes, and tags the selected location as chips.
- **Given** quick-location chips ("Hà Nội", "TP.HCM", "Đà Nẵng", "Hải Phòng", "Cần Thơ"), **When** the user clicks one, **Then** the corresponding province code is selected and nearby districts are optionally suggested.
- **Given** a selected province, **When** the user opens the district dropdown, **Then** it lists only districts belonging to that province; when a district is selected, the ward dropdown lists only wards belonging to that district.
- **Given** the user selects multiple districts or wards, **When** the selection is saved, **Then** the UI displays compact chips with remove buttons and `location_text` is updated for the final summary.
- **Given** no province selected, **When** the user tries to proceed, **Then** the form shows a validation error and prevents advancing.

_FR-69.2 · FR-85 · AD-31 · UX-Origami-Split-Canvas_

---

### Story 26.26: Location-Aware Adapter Routing & Coverage Quality

As a lead generation orchestrator,
I want the system to prefer and rank adapters that actually cover the selected provinces, districts, and wards,
So that scraping budget is spent on sources that are most likely to return relevant local leads.

**Acceptance Criteria:**
- **Given** a `LeadSourceAdapter` implementation, **When** it is registered, **Then** it may declare `supported_provinces: list[str]` and `coverage_quality_by_location: dict[str, float | str]` (province/district code → quality enum or score).
- **Given** a campaign with a `LocationProfile`, **When** `resolve_adapters_for_campaign()` runs, **Then** the system first resolves adapters by intent/keyword/category as today, then re-orders the result using a composite score: `location_coverage_score * 0.4 + vertical_relevance_score * 0.4 + cost_efficiency_score * 0.2`.
- **Given** two adapters in the same category, **When** one has `coverage_quality_by_location` >= "medium" for the target province and the other has "low" or none, **Then** the higher-coverage adapter gets a larger budget share and higher execution priority.
- **Given** no location match, **When** all adapters are otherwise available, **Then** the system falls back to keyword-based routing and surfaces a warning in the plan summary.
- **Given** the orchestrator filters leads, **When** `pre_filter_by_icp()` runs with a `LocationProfile`, **Then** it tokenizes and normalizes the lead's `city`, `address`, `title`, and `content_snippet`, matches province/district/ward codes against the location name trie with Unicode normalization and diacritic stripping, and rejects leads that do not match.
- **Given** adversarial inputs (e.g. "Quận 1" vs "Quận 10-12", "Châu Thành" in multiple provinces, mixed NFD/NFC), **When** the matcher runs, **Then** it uses word-boundary token matching and hierarchical precedence (ward → district → province) to avoid false positives.
- **Given** a lead matches the target location, **When** fit scoring runs, **Then** `location_weight` (default 0.3) is applied to blend the location match (0–100) with the existing `fit_score`.

_FR-69.2 · FR-69.3 · FR-85 · AD-31 · AD-42 · NFR-1_

---

### Story 26.27: Pre-Flight Lead Plan Summary & PlanSummaryCard

As a sales rep,
I want to review a concise plan summary (sources, locations, intent, product, channels, estimated lead count, estimated cost) before the system starts scraping,
So that I can adjust inputs without wasting credits on a poorly targeted run.

**Acceptance Criteria:**
- **Given** a completed playbook wizard, **When** the user reaches the final step, **Then** a `PlanSummaryCard` is rendered inside the playbook dialog and a mirror of the card is available in the Right-Canvas (Origami split-view) for persistent review.
- **Given** the plan summary, **When** it is displayed, **Then** it shows: selected preset, intent, product, `LocationProfile` summary, active channels, target sources, estimated reachable lead count, and estimated credit cost.
- **Given** each source in the plan, **When** the user expands its coverage badge, **Then** the card displays `supported_provinces`, `coverage_quality_by_location` for the selected locations (high/medium/low/none), and any `degraded` reason.
- **Given** a source with insufficient coverage for the selected location, **When** the plan is rendered, **Then** the card shows a warning and suggests a broader province or nearby alternative.
- **Given** the smoke-test button, **When** clicked, **Then** the plan runs with `limit=5`, updates the card with actual reachable and cost numbers, and switches the CTA to "Chạy đầy đủ" or "Chỉnh sửa kế hoạch".
- **Given** the plan summary, **When** the user clicks "Quay lại", **Then** they can edit any previous step without losing selections; when they click "Chạy chiến dịch", **Then** the multi-source lead orchestrator starts the full run.

_FR-69.4 · FR-85 · FR-86 · AD-31 · UX-Origami-Split-Canvas_

---

### Story 26.28: Source Coverage Badge in Right-Canvas

As a sales rep actively monitoring a lead discovery run,
I want to see source status and coverage context inside the Right-Canvas instead of a separate page,
So that I can keep the chat/table in focus while checking why a source is slow, degraded, or missing from the plan.

**Acceptance Criteria:**
- **Given** a playbook run or active multi-source search, **When** the Right-Canvas is open, **Then** it renders a `SourceStatusPanel` showing each source's `last_execution_status`, `coverage_quality_by_location` for the current `LocationProfile`, and toggle to enable/disable the source for this run.
- **Given** a source in the panel, **When** its coverage for the selected location is "high", "medium", "low", or "none", **Then** the badge uses the corresponding color and tooltip text, and the panel explains what the rating means.
- **Given** a degraded source, **When** the user expands it, **Then** the panel shows the reason (rate-limited, proxy down, anti-bot, location unsupported) and the last successful/failed heartbeat time.
- **Given** a source is toggled off, **When** the user runs the playbook, **Then** the orchestrator excludes that source for this run only and updates the plan summary in real time.
- **Given** the user is not in an active run, **When** they open Right-Canvas, **Then** the panel shows the global source health dashboard from cached `capability status` data without requiring a new run.

_FR-69.4 · FR-86 · AD-31 · AD-42 · UX-Origami-Split-Canvas_

---

### Story 26.29: Smoke Test Feedback Loop for Location Refinement

As a sales rep,
I want a 5-lead smoke test that previews real results and lets me refine the location profile before committing a full run,
So that I can correct location mismatches early and avoid paying for irrelevant leads.

**Acceptance Criteria:**
- **Given** a playbook plan summary, **When** the user clicks "Chạy thử 5 lead", **Then** the orchestrator runs a low-cost preview, returns up to 5 leads, and renders a compact `NowingLeadMatrix` preview with location, source, and content snippet.
- **Given** the smoke test results, **When** the user is asked "Địa điểm có đúng không?", **Then** they can choose "Đúng — chạy đầy đủ", "Thu hẹp khu vực", "Mở rộng khu vực", "Đổi nguồn", or "Chỉnh vị trí chi tiết".
- **Given** the user chooses to refine the location, **When** the location step reopens, **Then** the previous `LocationProfile` is pre-filled and the user can add/remove province, district, or ward selections.
- **Given** a refined location, **When** the user re-runs smoke test, **Then** the new 5-lead preview reflects the updated profile and a diff summary highlights what changed (added/removed locations, source order, estimated cost).
- **Given** the user approves after smoke test, **When** they click "Chạy đầy đủ", **Then** the full run uses the final `LocationProfile` and the smoke-test leads are included in the final results with deduplication.
- **Given** the smoke test returns 0 leads, **When** the panel renders, **Then** it explains why (no source coverage, too narrow, source degraded) and suggests next actions.

_FR-69.4 · FR-85 · AD-31 · UX-Origami-Split-Canvas_

---

---

## Epic 22: Telegram Scraper & Channel Ingestion Engine

> **Epic Goal:** Cung cấp giải pháp trích xuất dữ liệu đa nguồn từ Telegram (kênh công khai, nhóm thảo luận, bài đăng, bình luận, media), tự động phân tích thực thể (SĐT, giá BĐS, email), bảo vệ tài khoản chống khóa (Anti-ban/FloodWait), tích hợp thông báo tức thời (Alert Engine) và cung cấp công cụ tra cứu cho AI Agent.

**Status:** `[ready-for-dev]`
**Governed by Architecture Spine:** `_bmad-output/planning-artifacts/architecture/architecture-telegram-scraper-2026-08-15/ARCHITECTURE-SPINE.md` (AD-1 to AD-8).
**UX Contract (đã lưu trữ):** `_bmad-output/planning-artifacts/ux-designs/archive/ux-Nowing-2026-07-22-superseded/ux-contract-telegram-scraper-engine.md` (U1 to U7). UX chuẩn hiện tại: `ux-designs/ux-Nowing-2026-08-15/`.

### Story 22.1: Telegram Storage Schema & Public Web Preview Ingestion Engine

As a data analyst or automated research agent,
I want to store Telegram metadata and scrape public channels via HTTP Web Preview (`t.me/s/{channel}`),
So that I can ingest public channel posts reliably without configuring Telegram phone accounts or risking rate limits.

**Acceptance Criteria:**

**Given** a clean or existing database environment,
**When** Alembic migrations are executed,
**Then** tables `telegram_channels`, `telegram_messages`, and `telegram_media` are created with composite unique constraint `(channel_id, message_id)`, `embedding vector(1536)` indexed via HNSW (`vector_cosine_ops`), and appropriate GIN indexes for full-text search and `raw_entities` JSONB.

**Given** a valid public Telegram channel username or URL (e.g. `batdongsan_vietnam` or `https://t.me/s/batdongsan_vietnam`),
**When** `TelegramWebPreviewScraper.scrape_channel(channel_name, limit=50)` is executed,
**Then** the HTTP/2 client queries `https://t.me/s/{channel_name}` with custom User-Agent and parses message text, publication date, views count, forward headers, and media thumbnail URLs.

**Given** a public channel with non-text messages (e.g. photos/stickers without caption) or edited posts,
**When** `TelegramWebPreviewScraper.scrape_channel()` parses the page,
**Then** it gracefully sets `text=""`, `has_media=True`, extracts media thumbnail URLs, and does not raise unhandled parsing exceptions.

**Given** existing messages in `telegram_messages` for a channel,
**When** a subsequent scrape processes the same `(channel_id, message_id)`,
**Then** PostgreSQL executes `ON CONFLICT (channel_id, message_id) DO UPDATE` updating `text`, `views`, and `updated_at` without duplicating rows or raising unique constraint errors.

**Given** a periodic Celery scrape task for registered public channels,
**When** the scheduler triggers `scrape_telegram_public_channels_task`,
**Then** it updates `last_scraped_message_id` on `telegram_channels` and syncs new records to Zero Cache.

### Story 22.2: Telegram MTProto Userbot Client, Encrypted Session Pool & Anti-Ban Cooldown

As a system administrator and background worker,
I want to onboard Telegram phone accounts into encrypted `StringSession` records with distributed mutex locks and automatic `FloodWait` cooldowns,
So that Nowing workers can securely access private channels and deep discussion threads without risking account bans or session conflicts.

**Acceptance Criteria:**

**Given** an admin supplying phone number, `api_id`, and `api_hash`,
**When** calling `/api/admin/scraper-accounts/telegram/request-otp` or running `scripts/telegram_auth_helper.py`,
**Then** Telegram sends an authentication code, and the backend stores `phone_code_hash` and temporary session string in Redis (`telegram:auth_flow:{phone}`, TTL=300s).

**Given** a pending Telegram authentication request with 2FA enabled,
**When** `/api/admin/scraper-accounts/telegram/verify-otp` is called with valid OTP,
**Then** if 2FA password is required, the API returns HTTP 200 with `status: "2fa_required"`; upon calling `/api/admin/scraper-accounts/telegram/verify-2fa` with Cloud Password, `TelethonScraperClient` exports a `StringSession`, encrypts it using `TokenEncryption(config.SECRET_KEY)`, and persists it in `scraper_platform_accounts.encrypted_credentials` with `platform="telegram"`.

**Given** an authorized `ScraperPlatformAccount`,
**When** a worker initializes `TelethonScraperClient.from_credentials(credentials)`,
**Then** the session string is decrypted in memory, connected over MTProto via SOCKS5 proxy (`socks5h://` with remote DNS resolution), and zero `.session` files are written to the container disk.

**Given** multiple enabled Telegram accounts in `scraper_platform_accounts`,
**When** `ScraperPlatformAccountRotator.get_credentials()` is requested across distributed Celery workers,
**Then** it acquires a Redis distributed mutex lock `telegram:session:lock:{account_id}` (TTL 120s) preventing concurrent multi-worker session clashes on the same account.

**Given** Telegram API raises `FloodWaitError(seconds=N)` during an MTProto operation,
**When** the worker catches the error,
**Then** it calls `rotator.record_use(account, success=False, error_type="rate_limited")`, sets `banned_until = now + N + uniform(2, 5)`, releases the Redis lock, and rotates to an alternate account without retrying immediately.

### Story 22.3: Telegram Data Enrichment, Realtime Alert Trigger, AI Agent Tools & Scraper UI

As a market intelligence user and AI researcher,
I want scraped Telegram messages to have entities extracted, media offloaded to S3, real-time alerts fired for matching posts, AI agent search tools enabled, and account status visible on the dashboard,
So that I receive instant listing leads, query Telegram history via AI chat, and manage scraper channels easily.

**Acceptance Criteria:**

**Given** raw Telegram message text containing Vietnamese phone numbers (`0912.345.678`, `+84987654321`), prices (`12.5 tỷ`, `35 triệu/tháng`), or emails,
**When** `TelegramEntityExtractor.extract_entities(text)` runs,
**Then** all detected entities are normalized and stored in `telegram_messages.raw_entities` JSONB, falling back safely to `[]` when message has no text.

**Given** a Telegram message containing media files,
**When** text ingestion finishes,
**Then** `download_telegram_media_task` streams media < 5MB directly via single `put_object` (or multipart upload with >= 5MB parts for large files) directly to S3/MinIO using `aiobotocore`, updating `telegram_media` with `storage_url` without buffering the full file on worker disk.

**Given** the `TelegramStreamDaemon` running with Redis leader election (`telegram:daemon:leader`),
**When** a new message arrives on a monitored channel via `@client.on(events.NewMessage)`,
**Then** the event is pushed to Redis Stream `stream:telegram:raw_events`, processed by Celery, and evaluated against active `AlertRule` saved searches in `app/alerts/engine/notify.py`.

**Given** a user chatting with Nowing AI Assistant,
**When** the agent calls `telegram_search_channel(channel, query, limit)` or `telegram_fetch_recent_posts(channel, limit)`,
**Then** it queries `telegram_messages` and returns formatted post summaries with author, date, views, and extracted phone numbers.

**Given** an administrator accessing `/admin/scraper-accounts` on `nowing_web`,
**When** viewing the Telegram tab,
**Then** the UI displays account statuses (`Active`, `Rate-Limited`, `Cooldown` with live countdown timer), token balances, an OTP/2FA onboarding modal, and a channel management table with realtime stream toggles.

**Given** Telegram messages containing lead contacts,
**When** queried by `LeadGenOrchestrator` (Story 21.15),
**Then** `TelegramLeadAdapter` implements `LeadSourceAdapter` (AD-44), converting message entities and contacts into standard `Lead` records streamed directly into the Split-View Table Matrix.

---

## Epic 23: Lead Capture, Real-Time Enrichment & Automated Outreach
*Governed by Architecture Spine: `architecture-epic23-lead-infrastructure.md`*
*Reviewed & Ratified: 2026-08-16 by Winston (Arch), Mary (BA), Sally (UX), Amelia (Dev), Murat (QA)*

### Architectural Invariants (INV-23.1 – INV-23.11)
- **INV-23.1 (Worker Queue Isolation):** Scraper tasks BẮT BUỘC route vào Celery queue riêng biệt `nowing.lead_scrapers` với priority thấp hơn chat/gateway queue.
- **INV-23.2 (Bounded Redis Streams):** Mọi lệnh đẩy vào stream BẮT BUỘC dùng approximate cap: `XADD stream_key MAXLEN ~ 10000`. Redis chỉ đóng vai trò transit buffer.
- **INV-23.3 (Circuit Breaker Persistence):** Trạng thái Circuit Breaker per-platform BẮT BUỘC lưu trữ trên Redis với key `circuit_breaker:scraper:{platform}` có TTL 10 phút.
- **INV-23.4 (Composite Partition Key):** Bảng `leads` và các bảng quan hệ BẮT BUỘC định nghĩa Primary Key bao gồm `workspace_id`: `PRIMARY KEY (id, workspace_id)`.
- **INV-23.5 (Zero-Cache Partition CDC Replication):** PostgreSQL Logical Publication cho Zero-cache BẮT BUỘC phải bật cờ `ALTER PUBLICATION zero_publication SET (publish_via_partition_root = true);`.
- **INV-23.6 (Fail-Closed RLS Enforcement):** Mọi query tương tác với `leads` BẮT BUỘC phải thiết lập `SET LOCAL app.current_workspace_id = :ws_id` và bật `FORCE ROW LEVEL SECURITY`.
- **INV-23.7 (Payout Mutual Exclusion & Row Lock):** Mọi bước chuyển trạng thái của `PartnerPayout` BẮT BUỘC phải acquire Database Row Lock (`SELECT ... FOR UPDATE`).
- **INV-23.8 (Reconciliation-Before-Retry):** Khi gặp timeout khi gọi Napas/VietQR Gateway, worker TUYỆT ĐỐI KHÔNG retry chuyển tiền mà BẮT BUỘC phải gọi API tra cứu trạng thái giao dịch trước.
- **INV-23.9 (Cryptographic Audit Signatures):** Mọi payout hoàn tất BẮT BUỘC lưu trữ chữ ký HMAC-SHA256 gồm `(payout_id + partner_id + amount_micros + tx_reference + timestamp)` vào trường `audit_signature`.
- **INV-23.10 (Constant-Time HMAC Webhook Verification):** Webhook Zalo OA và VietQR Gateway BẮT BUỘC xác thực bằng `hmac.compare_digest()`, kiểm tra `timestamp` không lệch quá 300 giây.
- **INV-23.11 (Async Webhook ACK < 500ms):** Webhook endpoint chỉ làm nhiệm vụ verify chữ ký, validate payload schema, đẩy event vào Celery/Redis queue và trả về HTTP 200 trong < 100ms.

---

### Story 23.1: Asynchronous Scraper Worker Pool
- **User Value:** Lead scraping across 15+ Vietnamese platforms runs asynchronously in parallel Celery workers without blocking chat SSE responses, streaming individual leads to the browser matrix via Zero-cache / Redis pub-sub as they are found.
- **Key Deliverables:**
  - `LeadScraperWorker`: Celery tasks on dedicated queue `nowing.lead_scrapers` with per-platform rate limiters (Leaky bucket in Lua) and circuit breaker.
  - Redis Stream channel `workspace:{id}:leads_stream` with dual flush triggers (Batch size >= 5 OR Time window >= 3s).
  - Zero-cache reactive ingestion into PostgreSQL with `ON CONFLICT (workspace_id, value_hmac) DO UPDATE`.
  - Frontend Hardware-Accelerated Cell Pulse Shimmer animation (`.streamed-lead-row-entering`).
- **Acceptance Criteria:**
  - **Given** a lead generation prompt requiring multi-source scraping (Batdongsan, Chợ Tốt, TopCV, Masothue),  
    **When** `LeadGenOrchestrator` dispatches scraping tasks,  
    **Then** Celery returns a `job_id` within 100ms and executes workers concurrently across independent worker pools.
  - **Given** active scraping workers discovering leads in real time,  
    **When** any individual worker extracts 5+ leads OR when 3 seconds elapse with buffered leads,  
    **Then** it pushes records directly to Redis Stream `workspace:{id}:leads_stream`, triggering Zero-cache WAL mutation and CSS cell pulse animations in the frontend table without waiting for full job completion.
  - **Given** a scraper encountering Cloudflare anti-bot challenge or HTTP 429 rate limit,  
    **When** consecutive failures reach 3,  
    **Then** the circuit breaker trips for that specific adapter for 10 minutes, logging the incident to `AntiBotEscalation` while remaining adapters continue execution uninterrupted.
  - **Given** a worker process experiencing an unexpected crash (`SIGKILL`/OOM),  
    **When** Celery retries the task (`acks_late=True`),  
    **Then** `ON CONFLICT (workspace_id, value_hmac) DO UPDATE` ensures zero duplicate rows are created in the database.

### Story 23.2: Official Zalo OA Webhook & ZNS Template Automation Hub
- **User Value:** Integrate official Zalo OpenAPI v3 Webhooks and ZNS (Zalo Notification Service) templates, allowing automated verification, instant template messaging, and two-way chat logging directly in Nowing.
- **Compliance Gates:**
  - **Nghị định 91/2020/NĐ-CP (Anti-Spam):** ZNS chỉ dùng cho giao dịch/CSKH (Verified Opt-in Leads). Khung giờ gửi tin bị chặn nghiêm ngặt trong khoảng **08:00 – 21:30**.
  - **National DNC Check:** Mọi số điện thoại gửi đi phải được kiểm tra qua blacklist và DNC.
- **Key Deliverables:**
  - Backend Webhook endpoint `/api/v1/workspaces/{id}/gateways/zalo/webhook` đọc raw body bytes và xác thực `hmac.compare_digest`.
  - Fast ACK (< 100ms) enqueuing payload to `zalo_inbox_events`.
  - Split-Pane ZNS Template Modal with dynamic variable mapping (`{customer_name}`, `{property_name}`, `{price}`) and live mobile preview.
  - Two-way conversation sync: Prospect reply (`user_send_text`) updates `Lead.status = 'responded'`.
- **Acceptance Criteria:**
  - **Given** an incoming webhook POST from Zalo Official Account server,  
    **When** validated against the workspace app secret using HMAC-SHA256 with timestamp delta <= 300s,  
    **Then** the event is enqueued into `zalo_inbox_events` and acknowledged with `HTTP 200 OK` in < 100ms.
  - **Given** a verified lead with an unlocked Vietnamese mobile number within the valid sending window (08:00–21:30),  
    **When** a user clicks `⚡ Send ZNS`,  
    **Then** Nowing opens the Split-Pane Modal with pre-filled variables, live preview, dispatches via Zalo OpenAPI v3, and records the delivery receipt in `outbound_messages`.
  - **Given** a prospect responding to an outbound Zalo message,  
    **When** Zalo OA fires the `user_send_text` webhook event within the 48h active conversation window,  
    **Then** the lead record status updates to `responded`, and an in-app notification alerts the workspace owner with the prospect's reply.

### Story 23.3: Automated VietQR Affiliate Payout Reconciliation
- **User Value:** Affiliate partners and agencies receive instantaneous, automated 24/7 bank payouts via VietQR / Napas API as soon as payout requests are approved.
- **Compliance & Financial Invariants:**
  - **Double-Entry Ledger Integrity:** Tách `available_balance` và `hold_balance`. Chỉ ghi nhận `total_paid_micros` khi có xác nhận thành công từ cổng thanh toán.
  - **Thuế TNCN (TT 111/2013/TT-BTC):** Tự động tính và khấu trừ 10% thuế TNCN cho các giao dịch rút tiền > 2.000.000 VNĐ.
- **Key Deliverables:**
  - Payout reconciliation service (`nowing_backend/app/services/payout_reconciliation_service.py`) với Row Lock `SELECT ... FOR UPDATE`.
  - Webhook listener `/api/v1/partners/payouts/webhook` với HMAC-SHA256 verification.
  - Celery Beat task `reconcile_pending_payouts` chạy định kỳ 2 phút xử lý giao dịch treo (`processing`).
- **Acceptance Criteria:**
  - **Given** an approved affiliate payout request with valid Napas 24/7 bank account details,  
    **When** admin or automated policy triggers payout execution,  
    **Then** the database locks the row, moves funds to `hold_balance`, calls the gateway API with an idempotent `tx_reference`, and transitions state to `processing`.
  - **Given** a webhook callback confirming bank transfer success,  
    **When** signature and checksum match the gateway secret key,  
    **Then** `hold_balance` is deducted, `total_paid_micros` is credited, `PartnerPayout.status` becomes `completed`, and an automated email receipt with the Napas transaction ID and cryptographic HMAC audit signature is dispatched.
  - **Given** a transient network failure or timeout (Two-Generals problem),  
    **When** the reconciliation background worker runs,  
    **Then** it queries the gateway transaction status API (`GET /transactions/{tx_ref}`) before attempting any retry, preventing duplicate bank payouts.

### Story 23.4: PostgreSQL Row-Level Security (RLS) & Table Partitioning for Multi-Million Lead Scale
- **User Value:** High-performance database infrastructure capable of handling millions of scraped leads across multi-tenant workspaces with sub-10ms query latency and strict tenant isolation.
- **Key Deliverables:**
  - Alembic migration `217_partition_leads_table_zero_downtime.py`: 5-phase zero-downtime shadow table pattern with 16 hash partition shards (`leads_p0` .. `leads_p15`) and fallback `leads_default`.
  - Composite Primary Key `(id, workspace_id)` on `leads` and composite FKs on child tables (`lead_scores`, `verified_contacts`, `zalo_message_logs`).
  - Zero-cache publication configured with `publish_via_partition_root = true`.
  - PostgreSQL Row-Level Security (`FORCE ROW LEVEL SECURITY`) with session context `app.current_workspace_id`.
- **Acceptance Criteria:**
  - **Given** a database connection with tenant session variable set to `app.current_workspace_id = '1'`,  
    **When** executing `SELECT * FROM leads`,  
    **Then** PostgreSQL engine-level RLS strictly filters out rows belonging to any other `workspace_id`, even in raw SQL queries.
  - **Given** a partitioned `leads` table containing over 5,000,000 lead records,  
    **When** executing workspace-scoped filter and search queries,  
    **Then** `EXPLAIN ANALYZE` confirms partition pruning eliminates unneeded partitions, maintaining p95 query response time under 15ms.
  - **Given** an active production database,  
    **When** applying partition migration,  
    **Then** shadow table creation, dual-write triggers, and batched backfill migrate records with zero table locking and zero downtime.

---

---

## Epic 24: Enterprise Lead Conversion, Automated Multi-Channel Outreach & Team CRM Ecosystem
*Governed by Strategic Product Plan: 2026-08-16 by Mary (BA), Winston (Arch), Sally (UX), Amelia (Dev), Murat (QA)*

### Architectural Invariants (INV-24.1 – INV-24.8)
- **INV-24.1 (Stateful Cadence Scheduler & Quiet Hours Deferral):** Multi-channel outbound drip steps BẮT BUỘC lưu trạng thái execution step trong bảng `campaign_steps` và schedule qua Celery Beat / Redis delayed sets. Khung giờ gửi tin tuân thủ nghiêm ngặt **08:00 – 21:30 (Asia/Ho_Chi_Minh)**; các tin nhắn đến hạn ngoài khung giờ BẮT BUỘC tự động lùi `eta` thực thi sang `08:05` sáng hôm sau kèm Jitter & Leaky Bucket rate limiting.
- **INV-24.2 (Opt-Out, DNC & ZNS Template Compliance):** Mọi tin nhắn gửi đi BẮT BUỘC kiểm tra trạng thái Unsubscribe, `workspace_dnc_records` và `global_dnc_records` (Fail-closed). Với Zalo ZNS, BẮT BUỘC sử dụng `zns_template_id` đã được VNG duyệt; tin nhắn chat tự do chỉ gửi trong cửa sổ 24h tương tác chủ động từ prospect. Khi nhận phản hồi "STOP"/"HUY", chiến dịch tự động hủy ngay lập tức.
- **INV-24.3 (Waterfall Phone & Tax Code Isolation):** API tra cứu MST (masothue, dangkykinhdoanh) và Phone Waterfall BẮT BUỘC có caching Redis (TTL 7 ngày cho MST, 24h cho Phone), Circuit Breaker (`circuit_breaker:scraper:masothue`) và Proxy Rotation.
- **INV-24.4 (Team Credit Pooling & Atomic Quota Locks):** Thành viên trong Workspace dùng chung `Workspace.credit_micros_balance` với Row-level Locking (`SELECT ... FOR UPDATE`), hỗ trợ cấu hình Spend Cap cho từng User qua Atomic SQL Query trên `workspace_memberships.monthly_spent_micros`.
- **INV-24.5 (Clipper Extension Isolated Token Architecture):** Chrome Extension (Manifest V3) giao tiếp với Nowing qua Personal Access Token (PAT) có scope `leads:clipper:write`. Content Script TUYỆT ĐỐI KHÔNG lưu PAT; mọi API request BẮT BUỘC chuyển tiếp qua Background Service Worker để tránh vi phạm CSP và ngăn ngừa rò rỉ token.
- **INV-24.6 (Template Sandbox & AST Security):** Vertical Playbooks BẮT BUỘC khai báo JSON Schema đầu vào (`inputs_schema`), có giới hạn cứng `max_leads_per_run` (mặc định <= 200), và được validate trước khi khởi chạy. Community Playbooks phải qua kiểm duyệt `is_approved = True` trước khi xuất hiện trên Marketplace.
- **INV-24.7 (Inbound Auto-Reply Grounding & Async ACK SLA):** Webhook Zalo/Telegram BẮT BUỘC trả về `HTTP 200 OK` trong `< 100ms` và đẩy payload vào Redis Queue. AI Auto-Reply Bot chạy bất đồng bộ với `temperature = 0.0`, RAG Embedding Cosine Threshold `>= 0.75`, tuyệt đối từ chối tự ý cam kết giá/chiết khấu/hợp đồng ngoài tài liệu tham chiếu.
- **INV-24.8 (Human Escalation Handover & Auto-Reply Pause):** Khi phát hiện ý định mua hàng (Buying Signals) hoặc khi Sales Rep nhắn tin thủ công/nhận tư vấn, bot tự động tạm dừng (`auto_reply_paused`) 24 giờ cho cuộc hội thoại đó và bắn thông báo khẩn qua Telegram Bot.

---

### Story 24.1: Multi-Channel Drip Outreach Campaign Engine (Sequence Backend
- **User Value:** Sales teams and researchers can define automated multi-step outreach Sequences (Email in MVP; Zalo ZNS and Telegram reserved behind feature gates) with conditional delays, quiet-hour compliance, and real-time opt-out/reply handling.
- **Acceptance Criteria:**
  - **Given** an active lead list in Nowing Workspace,  
    **When** a user creates a new Sequence,  
    **Then** the UI provides a visual cadence editor to configure `send_email`, `wait`, and `condition` steps; the `email` channel is active and `zalo`/`telegram` are deferred with feature-gate messaging.
  - **Given** a scheduled step due outside 08:00 – 21:30 (Asia/Ho_Chi_Minh),  
    **When** `SequencerService.calculate_step_eta()` evaluates the step,  
    **Then** it defers execution to `08:05 + uniform(0, 1800)` seconds next morning.
  - **Given** an active enrollment and an inbound opt-out keyword (`STOP`, `HUY`, `NGUNG`, `UNSUBSCRIBE`) or reply,  
    **When** the inbound event arrives,  
    **Then** `SequencerService.handle_inbound_interruption()` acquires a Redis lock, performs an OCC version update, writes a `WorkspaceDncRecord` if opt-out, and halts future steps.
  - **Given** an existing sequence,  
    **When** the analytics view loads,  
    **Then** the backend returns `SequenceAnalyticsResponse` with `total_enrolled`, `active_scheduled`, `delivered_count`, `responded_count`, `unsubscribed_count`, `failed_count`, `total_cost_micros`.

---

### Story 24.2: Waterfall Phone & B2B Tax Code (MST) Corporate Verification Engine
- **User Value:** Automatically enrich scraped leads with verified phone numbers, Zalo registration status, and corporate legal entity details (Tax Code / MST, charter capital, legal representative, operating status) to maximize lead quality.
- **Acceptance Criteria:**
  - **Given** raw lead records with business names or addresses,  
    **When** enrichment is triggered,  
    **Then** `CorporateVerificationService` queries official business registries / masothue API with proxy rotation and Redis caching (TTL 7d), attaching MST, founding date, legal rep, and active status.
  - **Given** phone numbers discovered (including legacy 11-digit numbers converted to 2018 10-digit prefixes),  
    **When** the 3-tier Waterfall executes (Listing Phone ➔ Zalo UID Check ➔ Masothue Rep Phone),  
    **Then** it verifies carrier format, eliminates invalid/disposable numbers, and cross-checks with `workspace_dnc_records` and `global_dnc_records` (Fail-closed).
  - **Given** enriched data,  
    **When** saved,  
    **Then** Zero-cache updates the Table Matrix with verified badges (Green Check for MST & Zalo active).

---

### Story 24.3: Multi-Seat Team CRM Pipeline & Shared Workspace Credit Pooling
- **User Value:** Enable agencies and sales teams to collaborate in real-time on a shared Kanban pipeline, assign leads via Round-robin, track conversation history, and share a central workspace credit wallet with granular per-member caps.
- **Acceptance Criteria:**
  - **Given** `/dashboard/[workspace_id]/leads/pipeline`,  
    **When** loaded,  
    **Then** it renders a reactive Kanban board with stages: `New Lead`, `Contacted`, `Qualified`, `Won`, `Lost`, with drag-and-drop column movement synced via Zero-cache and protected by Optimistic Concurrency Control (`version` column).
  - **Given** new batch of leads imported from scrapers or chat,  
    **When** auto-assignment is enabled,  
    **Then** `LeadAssignmentService` distributes leads evenly across active team members (`is_accepting_leads=True` and `current_leads < capacity`) using Round-Robin logic.
  - **Given** workspace billing,  
    **When** team members initiate scraping or AI enrichment,  
    **Then** costs debit from `workspaces.credit_micros_balance` with Two-Phase Reservation and atomic check against `workspace_memberships.monthly_spend_cap_micros`.

---

### Story 24.4: Nowing Lead Clipper
- **User Value:** Sales reps and sourcers browsing Facebook Groups, LinkedIn, Batdongsan.com.vn, or TopCV can capture leads, posts, and contact information directly into their Nowing Workspace table with 1 click.
- **Acceptance Criteria:**
  - **Given** the Nowing Chrome Extension (Manifest V3) installed and authenticated with `leads:clipper:write` scoped PAT,  
    **When** browsing a supported platform (Facebook Group post, Batdongsan listing, TopCV candidate/company),  
    **Then** Content Script injects a non-intrusive floating `⚡ Clip to Nowing` button and sends parsed DOM to Background Service Worker.
  - **Given** the user clicks `Clip to Nowing`,  
    **When** Background Service Worker dispatches REST payload to `POST /api/v1/workspaces/{id}/leads/clip`,  
    **Then** backend enforces deduplication hash `SHA256(workspace_id + source_url + phone)`, streams the new row into the active Nowing table within 500ms, and queues offline if disconnected.

---

### Story 24.5: Vertical Playbook Marketplace & Community Workflow Templates
- **User Value:** Users can browse, install, and execute pre-built 1-click workflows tailored to specific industries (Real Estate Brokerage, IT Headhunting, B2B SaaS Sales, E-Commerce Price Monitoring).
- **Acceptance Criteria:**
  - **Given** `/dashboard/[workspace_id]/playbooks/marketplace`,  
    **When** viewed,  
    **Then** it displays categorized cards (Bất Động Sản, Tuyển Dụng Nhân Sự, B2B Sales, E-Commerce) with verified tags, run counts, estimated credit cost preview, and `max_leads_per_run <= 200` safety caps.
  - **Given** a user selects a playbook (e.g. *"Săn nhà phố ngộp giá & tự động gửi Zalo môi giới"*),  
    **When** clicking `Install & Run`,  
    **Then** it generates a schema-driven input modal from `inputs_schema`, collects parameters (Khu vực, Ngân sách), and initiates the multi-step orchestrator pipeline.

---

### Story 24.6: Two-Way AI Outreach Auto-Reply Agent
- **User Value:** Automated AI Agent that listens to incoming prospect replies on Zalo OA and Telegram, intelligently answers inquiries based on the workspace's uploaded documents/FAQ, and escalates hot leads to human sales reps.
- **Acceptance Criteria:**
  - **Given** an incoming message from an outreach prospect via Zalo OA or Telegram Bot,  
    **When** received,  
    **Then** Webhook returns `HTTP 200 OK` in < 100ms, aggregates rapid-fire messages via Redis Debounce Buffer (3s window), and triggers asynchronous RAG grounding with Cosine Similarity `>= 0.75` and `temperature = 0.0`.
  - **Given** prospect intent indicating strong buying signal (e.g. *"Báo giá cho tôi"*, *"Hẹn xem nhà"*) or asking ungrounded pricing terms,  

---

### Story 24.7: Multi-Channel Drip Outreach Campaign Engine
- **User Value:** Sales teams and researchers can define automated multi-step outreach cadences across Zalo ZNS, Telegram Bot, and Email with AI-personalized copy, conditional delays (e.g. "Wait 2 days for reply"), and automated status transitions.
- **Acceptance Criteria:**
  - **Given** an active lead list in Nowing Workspace,  
    **When** a user creates a new Drip Campaign,  
    **Then** the UI provides a visual cadence editor to configure Step 1 (Approved Zalo ZNS Template / Telegram Bot), Step 2 (Conditional Wait 48h if no reply), and Step 3 (Follow-up Email or Sale task creation).
  - **Given** campaign execution within 08:00 – 21:30 (Asia/Ho_Chi_Minh),  
    **When** dispatching each step,  
    **Then** `DripCampaignSchedulerService` dynamically maps pre-approved template variables, defers execution to 08:05 next morning if scheduled during quiet hours, and attempts fallback channels on permanent delivery errors.
  - **Given** a prospect responding to any step or sending an opt-out keyword (`STOP`, `HUY`, `NGUNG`, `UNSUBSCRIBE`),  
    **When** the inbound webhook event arrives,  
    **Then** Redis distributed lock `campaign:lock:enrollment:{id}` and `SELECT FOR UPDATE` prevent race conditions, transition the campaign state to `responded` / `unsubscribed`, and halt further automated follow-up steps.

---

## Epic 25: Platform Administration & Multi-Tenant Operations
*Governed by Strategic Architecture & Operations Plan: 2026-08-16 by Winston (Arch), John (PM), Sally (UX), Murat (QA)*

### Architectural Invariants (INV-25.1 – INV-25.8)
- **INV-25.1 (Scoped Short-Lived Impersonation JWT & Privilege Stripping):** Phiên làm việc Impersonation ("Login as User") BẮT BUỘC sinh `impersonation_token` riêng biệt có TTL tối đa 15 phút, chứa claims `impersonated_by: <admin_uuid>`, `target_user: <user_uuid>`, `is_impersonation: true`. Backend Middleware BẮT BUỘC tước bỏ cờ `is_superuser` trong session này và chặn đứng (HTTP 403) mọi API thay đổi mật khẩu, đổi email, xóa tài khoản, xem/sửa API keys, hoặc nested impersonation.
- **INV-25.2 (Dual-Principal Audit Integrity - PDPD Decree 13):** Mọi request thực hiện trong phiên Impersonation hoặc thao tác của Admin trên dữ liệu người dùng BẮT BUỘC ghi log append-only vào `audit_events` với đầy đủ: `actor_id` (Admin thật), `subject_id` (User bị mạo danh), `impersonation_session_id`, `action`, `endpoint`, `origin_ip`, `user_agent`.
- **INV-25.3 (2-Tier Lock & Double-Entry Ledger for Credit Adjustments):** Mọi thao tác cộng/trừ credit thủ công BẮT BUỘC yêu cầu `Idempotency-Key` trên header, sử dụng Redis Redlock (`lock:workspace_wallet:{id}`) kết hợp Postgres `SELECT FOR UPDATE` trên bảng `workspace_wallets`, ghi nhận vào `credit_transactions` append-only kèm trường `reason` bắt buộc và `ticket_reference`.
- **INV-25.4 (Affiliate Anti-Fraud Graph Detection & Napas Name Matching):** Duyệt yêu cầu rút tiền hoa hồng 15% BẮT BUỘC chạy qua Anti-Fraud Engine (quét trùng Device Fingerprint, dải IP, phát hiện Self-referral rings qua Recursive CTE) và xác thực 100% khớp tên chủ tài khoản thụ hưởng từ cổng Napas 24/7 trước khi cho phép 1-Click Payout.
- **INV-25.5 (Realtime Telemetry & Gross Margin Monitoring):** Thu thập số lượng token và chi phí API thực tế (OpenAI, Anthropic, Google, DeepSeek) đối soát với doanh thu nạp tiền thời gian thực (`gross_margin = (revenue - cogs) / revenue`), phát hiện ngay lập tức các tài khoản lạm dụng hoặc tính năng bị âm lợi nhuận gộp.
- **INV-25.6 (Dynamic Scraper Rule Invalidation via Redis Pub/Sub):** Cập nhật CSS Selectors / Delays trực tiếp trên UI được lưu versioned trong Postgres `JSONB` và publish qua kênh Redis Pub/Sub `scraper_config_updated`. Celery workers tự động refresh local in-memory cache mà không cần restart pod; tự động fallback về version trước đó nếu error rate vượt ngưỡng 20%.
- **INV-25.7 (ReDoS Sandbox Hard Limit & Schema AST Validation):** Mọi Regex hoặc CSS Selector do admin cấu hình BẮT BUỘC chạy qua `cssselect.parse` và ReDoS Sandbox Benchmark với hard limit **50ms** (sử dụng engine `google-re2`). Vượt quá 50ms lập tức trả về `422 Unprocessable Entity`.
- **INV-25.8 (Fail-Closed Superadmin Guard & PAT Rejection):** 100% các endpoint `/admin/*` BẮT BUỘC có guard `require_superuser` (kiểm tra `User.is_superuser == True`). Toàn bộ Personal Access Tokens (PAT) bị từ chối tuyệt đối (Fail-Closed) ở tầng `require_session_context`.

---

### Story 25.1: Multi-Tenant User & Workspace Hub + Scoped Impersonation
- **User Value:** Superadmin can search, view 360° user/workspace activity, suspend/ban fraudulent accounts, and securely impersonate users in 1-click to triage customer support issues without credential sharing.
- **Acceptance Criteria:**
  - **Given** `/admin/users` and `/admin/workspaces`,  
    **When** loaded by a verified Superadmin interactive session,  
    **Then** it renders high-density data tables (36px row height, monospace IDs/emails) with full-text search, plan badge, credit balance, and action buttons (`Ban`, `Suspend`, `Impersonate`).
  - **Given** a customer support ticket,  
    **When** admin clicks `⚡ Impersonate User`,  
    **Then** backend issues a scoped short-lived JWT (TTL 15m), redirects to the user's workspace, renders a persistent 40px sticky amber hazard banner at `z-[9999]` with remaining time and `1-Click Exit (Esc)`, plus a 4px amber viewport border.
  - **Given** an active impersonation session,  
    **When** attempting to access `/admin/*` routes or modifying account security settings (change password, delete account),  
    **Then** backend privilege stripping middleware rejects with `HTTP 403 Forbidden` and logs the violation.

---

### Story 25.2: Manual Credit Adjustment & Refund Desk with Dual-Audit Ledger
- **User Value:** Superadmin can credit or debit tokens/credits to any workspace for customer support compensation, bank transfer top-ups, or partner promotions with strict operational guardrails and immutable audit logs.
- **Acceptance Criteria:**
  - **Given** `/admin/workspaces/{id}/credits`,  
    **When** submitting a manual credit adjustment form,  
    **Then** form enforces mandatory fields: `amount_credits`, `direction (CREDIT/DEBIT)`, `reason (min 10 chars)`, and `ticket_ref (Zendesk/Jira URL)`.
  - **Given** concurrent submission or rapid double-click on the adjustment button,  
    **When** processed by the backend,  
    **Then** Redis Redlock and Postgres `SELECT FOR UPDATE` on `workspace_wallets` ensure exactly one ledger row is inserted into `credit_transactions` and the wallet balance updates atomically.
  - **Given** non-manager support staff,  
    **When** attempting to grant credits exceeding their role limit (e.g. > $10/day),  
    **Then** backend blocks with `HTTP 403 QuotaExceeded` requiring Tier-2 Manager approval.

---

### Story 25.3: Affiliate Partner Payout Desk & Anti-Fraud Engine
- **User Value:** Superadmin can audit affiliate partner payout requests, view automated fraud risk scores (IP/Device clusters, self-referral rings), and execute 1-click 24/7 bank payouts via VietQR / Napas API.
- **Acceptance Criteria:**
  - **Given** `/admin/affiliates/payouts`,  
    **When** viewed,  
    **Then** it displays pending payout requests with Fraud Risk Score Pills (`🟢 Low (0-29)`, `🟡 Mid (30-69)`, `🔴 High (70-100)`), bank name match indicator (`100% Match` vs `Name Mismatch`), and tax deduction calculation (10% PIT for > 2M VND).
  - **Given** an affiliate detected with matching device fingerprint or IP subnet with their referred accounts,  
    **When** risk engine evaluates,  
    **Then** the record flags `🔴 High Risk: Self-Referral Ring Detected` and disables 1-click quick approval.
  - **Given** an approved valid payout request,  
    **When** admin clicks `⚡ Approve & Dispatch VietQR`,  
    **Then** backend executes idempotent Napas transfer, updates status to `completed`, stores cryptographic receipt, and sends confirmation email to partner.

---

### Story 25.4: Realtime LLM Token Cost, Proxy Health & Celery Queue Telemetry
- **User Value:** Superadmin can monitor real-time AI infrastructure costs, gross margins per model/workspace, proxy pool availability, and Celery worker queue health with emergency controls.
- **Acceptance Criteria:**
  - **Given** `/admin/telemetry`,  
    **When** loaded,  
    **Then** it displays real-time aggregate LLM cost graphs (OpenAI, Anthropic, Google, DeepSeek), token consumption by workspace, and live gross margin tracking.
  - **Given** the Proxy Pool monitor,  
    **When** displayed,  
    **Then** it lists active SOCKS5/HTTP proxies with latency (ms), bandwidth (GB), and success rate (%), providing 1-click `Rotate Dead Proxies`.
  - **Given** Celery Worker & Queue section,  
    **When** tasks stall in Dead Letter Queue (DLQ),  
    **Then** it shows workload bars and provides a safe 2-second long-press `Purge Dead Tasks` action with breakdown.

---

### Story 25.5: Dynamic Scraper Rule Engine & ReDoS Sandbox
- **User Value:** Superadmin can update CSS selectors, request delays, and retry policies for scrapers (Batdongsan, Chotot, TopCV, Muaban) live on the dashboard without redeploying backend code.
- **Acceptance Criteria:**
  - **Given** `/admin/scrapers/rules`,  
    **When** updating a platform's extraction schema or CSS selector,  
    **Then** backend validates syntax via `cssselect.parse` and runs a ReDoS Benchmark Sandbox (< 50ms limit with `google-re2`).
  - **Given** a valid rule update,  
    **When** saved to Postgres `JSONB`,  
    **Then** backend publishes a Redis Pub/Sub event `scraper_config_updated`, and active Celery workers refresh their local config cache in < 1s.
  - **Given** an emergency where a platform is blocking all IPs,  
    **When** admin toggles `Emergency Circuit Breaker: Trip`,  
    **Then** all workers immediately pause scraping on that target platform.

---

### Story 25.6: Security Audit Trail Logs & In-App Broadcast Announcements
- **User Value:** Full compliance audit logging for PDPD Decree 13, global DNC blacklist management, and 1-click in-app banner announcements for system maintenance or promotional campaigns.
- **Acceptance Criteria:**
  - **Given** `/admin/audit-logs`,  
    **When** queried,  
    **Then** it provides an immutable timeline of all admin and impersonation actions with dual-principal tracking (`actor_id`, `subject_id`, IP, timestamp, diff payload).
  - **Given** the Global DNC Blacklist manager,  
    **When** admin adds a VIP phone number, domain, or tax code,  
    **Then** the entry synchronizes immediately to the global blacklist cache, suppressing all outbound scraping and messaging system-wide.
  - **Given** `/admin/broadcasts`,  
    **When** admin creates an announcement banner (Maintenance / Promo),  
    **Then** the banner mounts on top of `/dashboard/*` for targeted or all workspaces via Zero-cache realtime push.

### Story 25.7: Third-Party Health & Operations Dashboard
- **User Value:** Platform superadmin can monitor the health of every third-party integration (LLM/embedding models, scrapers, proxies, connectors, messaging, payments, storage, infrastructure) from a unified dashboard with real-time status, drill-down, and alerting.
- **Acceptance Criteria:**
  - **Given** `/admin/telemetry` is loaded,
    **When** the dashboard renders,
    **Then** it shows tabbed sections: Infrastructure, LLM/AI, Scrapers, Connectors, Messaging, Payments, Storage, and a top Active Alerts banner.
  - **Given** a probe target (e.g. `azure/gpt-5.1`, `batdongsan.scrape`, `chainlens/research`, `telegram/bot`),
    **When** the scheduler runs,
    **Then** it records `latency_ms`, `status` (`healthy`/`degraded`/`unavailable`/`not_configured`/`disabled`), `error_rate_15m`, and `last_error`.
  - **Given** a critical service fails 2 consecutive probes,
    **When** the alert engine evaluates rules,
    **Then** it creates an `admin_health_alerts` row and dispatches via configured channels (in-app, email, Telegram, Slack).
  - **Given** the superadmin clicks a service card,
    **When** the drill-down opens,
    **Then** it displays a 24h latency/success-rate chart and recent error logs.
- **Consequences:**
  - New `app/services/health/` module with `ThirdPartyHealthService`, `HealthProbeScheduler`, `HealthProbeRegistry`, `HealthResultStore`, `AdminHealthAlertEngine`.
  - New or extended admin routes (`admin_telemetry_routes.py` or `admin_operations_routes.py`) and frontend tabbed `/admin/telemetry` page.
  - DB migrations for `admin_health_status`, `admin_health_history`, `admin_health_alert_rules`, `admin_health_alerts`.
  - Reuses `CapabilityRegistry` to discover probe targets; reuses Generic Alert Engine (`app/alerts/`) for rule scheduling and notification.
  - Reuses `model_connection_service` for model/connection verification, `admin_telemetry_service` for proxy/celery, `hybrid_llm_router._vllm_health()` for vLLM.
- **Dependencies:** Story 25.4 (Realtime Telemetry), Story 6.8 (Generic Alert Engine), Story 8.11 (Global Model Config), Story 26.3 (Hybrid LLM Router — optional for vLLM health).

---

## Epic 26: Autonomous Lead Missions & Deep Sales Research
*Governed by Architecture Spine: `architecture-unified-nowing-chainlens-dsh-2026-08-17/ARCHITECTURE-SPINE.md` (AD-101 to AD-110) & BMAD Full-Spectrum Panel (Winston, John, Mary, Amelia, Murat, Sally, DevOps)*

> **UX Refinement (2026-08-20):** Epic 26 bổ sung story cải tiến UX cho `MissionControlWidget` (Glass Box) và `PhoneUnlockPill` / `SmartUnlockPopover` (Two-Tier Phone Unlock) dựa trên `ux-spec-epic26-mission-control-phone-unlock-2026-08-20.md` (UX-DR1–UX-DR12). Mục tiêu: mission minh bạch chi phí, tránh mất tiền oan, đảm bảo accessibility và analytics đầy đủ.
>
> **Stories 26.25–26.29 (Customer Location Profile & Pre-Flight Lead Plan):** được remap từ Epic 21.25–21.29 sau merge 2026-08-29. Các story này thuộc E26 vì liên quan Autonomous Lead Missions / Pre-Flight Plan / DSH Location Profile.

### Architectural Invariants (AD-101 – AD-110)
- **AD-101 (Stateless ChainLens & Unified pgvector Ingestion):** ChainLens chỉ đóng vai trò Crawler/Parser không lưu trạng thái. Chunks được đẩy về `POST /v1/chainlens/ingest` để Nowing tự tạo embeddings và lưu vào PostgreSQL 16 `chunks` (HNSW).
- **AD-102 (Decoupled Sidecar Worker & FastMCP Gateway):** Tác vụ chạy nền 1–8h nằm tại `dsh-worker`, giao tiếp qua Redis Streams (`nowing:dsh:tasks`), sử dụng `XAUTOCLAIM` và DLQ (`nowing:dsh:dlq`).
- **AD-103 (Hybrid LLM Inference Router with Circuit Breaker):** Local vLLM (`DeepSeek-R1-Distill-14B AWQ`, COGS $0) làm tầng 1, failover sang DeepSeek Cloud API khi quá tải queue > 8s, tự động strip `<think>` tags hoặc dùng Guided JSON.
- **AD-104 (Zero-Cache CDC Reactivity):** Toàn bộ cập nhật Lead Matrix và Mission State kích hoạt qua PostgreSQL Logical WAL Replication (`zero_publication`), loại trừ bảng `chunks` nặng.
- **AD-105 (PII Vault & Decree 13 Compliance):** Số điện thoại lưu trữ mã hóa AES-256-GCM, khử trùng lặp qua HMAC-SHA256, hiển thị Masked (`0908 *** 456`), ToS định vị Nowing là Data Processor.
- **AD-106 (Harness Hierarchical Delegation & Specialist Team Pattern):** Mission Supervisor phân việc cho Expert Pool (Research, Scraper, Valuation, PII Auditor) theo mô hình Producer-Reviewer.
- **AD-107 (Hermetic Testability & $0 API Cost Gate):** Toàn bộ CI/CD và evals (`nowing_evals`) chạy với Golden Streaming Cassettes (`.sse.jsonl`) và Fake FastMCP in-memory transport. F1 Phone $\ge 98.0\%$, Hallucination $\le 0.1\%$, MST Modulo 11 $\ge 99.5\%$.
- **AD-108 (Container Lifecycle, Zombie Guard & WAL Protection):** Dockerfiles bắt buộc có `tini` PID 1 và timeout context 60s. PostgreSQL cấu hình `max_slot_wal_keep_size = 4096MB`.
- **AD-109 (FastMCP Batch Ingestion & Concurrency Deadlock Prevention):** Gateway hỗ trợ `batch_ingest_leads` (50–100 items). Mọi bulk upsert SQL bắt buộc sắp xếp `ORDER BY value_hmac ASC`.
- **AD-110 (PII Opt-Out Blacklist, Anti-Fraud Refund & Two-Tier Unlock UX):** Bảng `pii_blacklists` (HMAC hash) xử lý quyền được quên; trần Auto-Refund tối đa 15% tổng lead/tháng; giao diện hỗ trợ Two-Tier Fast Unlock.

---

### Story 26.1: FastMCP Ingest Gateway, Batch Ingestion & Stateless ChainLens Pipeline
- **User Value:** Nowing backend exposes high-throughput, deadlock-free FastMCP batch ingestion endpoints and an idempotent callback receiver for stateless ChainLens crawls to index chunks directly into Nowing PostgreSQL 16 pgvector.
- **Acceptance Criteria:**
  - **Given** `POST /mcp/v1/tools/batch_ingest_leads`,  
    **When** called by `dsh-worker` with a batch of up to 100 leads,  
    **Then** backend deterministically sorts items by `value_hmac ASC`, executes atomic bulk upsert into `leads` and `verified_contacts` (AES-256-GCM encrypted), and triggers `zero_publication` in < 200ms total.
  - **Given** `POST /v1/chainlens/ingest`,  
    **When** ChainLens streams completed crawl chunks with `UUIDv5` chunk IDs,  
    **Then** backend embeds text via `text-embedding-3-small` / local BGE, inserts into `chunks` with `ON CONFLICT (id) DO NOTHING`, and updates `chainlens_ingest_jobs` status.
  - **Given** a lead matching an existing HMAC hash in `pii_blacklists`,  
    **When** ingestion processes the record,  
    **Then** the contact details are suppressed with `is_blacklisted=True` and no credit unlock is allowed.

---

### Story 26.2: dsh-worker Sidecar Container, Redis Streams & Task Resumption
- **User Value:** Autonomous long-running missions (1–8h) execute reliably in an isolated sidecar container without blocking FastAPI/Celery, with automatic task recovery from crashes via Redis `XAUTOCLAIM`.
- **Acceptance Criteria:**
  - **Given** `nowing-dsh-worker` container running with `tini` as PID 1,  
    **When** a mission is dispatched to `nowing:dsh:tasks`,  
    **Then** the worker consumes via `XREADGROUP`, manages hierarchical sub-task state, and acknowledges completion with `XACK`.
  - **Given** an unexpected worker crash mid-mission,  
    **When** a new worker instance starts,  
    **Then** `XAUTOCLAIM` retrieves pending tasks from PEL (min-idle-time > 60s), resumes execution from the latest checkpoint state, or routes to `nowing:dsh:dlq` after 3 failed attempts.

---

### Story 26.3: Multi-Tier Hybrid LLM Router
- **User Value:** AI reasoning and extraction costs are minimized by prioritizing Google Gemini Flash (Free Tier, $0 COGS) and Local vLLM Qwen 3.8-27B ($0 COGS), bursting to DeepSeek-V4-Flash and DeepSeek-V4-Pro-0813 for deep reasoning with 100% Pydantic JSON schema compliance.
- **Acceptance Criteria:**
  - **Given** `HybridLLMRouter` receiving text extraction and tool dispatch tasks,  
    **When** within Google Gemini Flash Free Tier rate limits (15 RPM / 1M TPM),  
    **Then** requests route to Gemini Flash with structured output at **$0.00 Token COGS** in < 600ms TTFT.
  - **Given** offline local GPU environments,  
    **When** local vLLM (`Qwen 3.8-27B AWQ`) is active,  
    **Then** requests route to local vLLM with Outlines/Guided JSON decoding at **$0.00 Token COGS**.
  - **Given** complex multi-step valuation, distress deal inference, and reverse ICP scoring,  
    **When** deep reasoning is requested,  
    **Then** requests route to `DeepSeek-V4-Pro-0813` (with Thinking: High) at $0.435 In / $0.87 Out, or burst to `DeepSeek-V4-Flash` ($0.14/$0.28) upon rate limits.


---

### Story 26.4: PII Vault AES-256 Encryption, HMAC Deduplication & Decree 13 Opt-Out
- **User Value:** Full compliance with Decree 13/2023/ND-CP with encrypted phone/email storage, blind HMAC deduplication, and automated opt-out suppression.
- **Acceptance Criteria:**
  - **Given** a new lead contact,  
    **When** saved in `verified_contacts`,  
    **Then** `phone_encrypted` and `email_encrypted` are secured via AES-256-GCM, and `value_hmac` is computed using server-side HMAC-SHA256 secret.
  - **Given** a data subject submitting a Right-to-be-Forgotten request,  
    **When** admin adds their phone HMAC to `pii_blacklists`,  
    **Then** all existing records are purged or anonymized, and future scrapers automatically drop matches.

---

### Story 26.5: Split Canvas Glass Box Mission Control, Two-Tier Phone Unlock & Shimmer Influx
- **User Value:** Users can track live autonomous AI reasoning with a 4-stage stepper without feeling UI freeze, and unlock phone numbers smoothly with a 1-Click Fast Unlock session toggle.
- **Acceptance Criteria:**
  - **Given** an active mission in Split Canvas,  
    **When** viewed in the frontend,  
    **Then** the Glass Box Mission Control Widget displays a 4-stage progressive stepper (Crawl -> Reasoning -> Extraction -> Ingest) with live token velocity and collapsible CoT stream drawer.
  - **Given** masked phone pills (`0908 *** 456`),  
    **When** clicked for the first time,  
    **Then** a Smart Confirmation Popover renders with a session toggle `[x] 1-Click Fast Unlock`. Subsequent clicks unmask numbers immediately with a 150ms Number Flip animation and a 5s Undo Toast.

---

### Story 26.6: Telegram Interactive Checkpoint Bot & 1-Click Auto-Refund Dialog
- **User Value:** Mobile sales reps receive 3-second glanceable lead cards on Telegram, make inline decisions with `editMessageText`, and trigger automated 24h refunds for invalid numbers with a 15% safety cap.
- **Acceptance Criteria:**
  - **Given** a high-fit lead detected during a mission,  
    **When** Telegram Bot notifies the user,  
    **Then** it renders a structured card with Inline Buttons (`[🔓 Mở khóa SĐT]`, `[🌐 Xem Dossier]`, `[❌ Bỏ qua]`).
  - **Given** the user clicks `[🔓 Mở khóa SĐT]`,  
    **When** processed,  
    **Then** the bot edits the existing message inline with unmasked SĐT and direct action buttons (`[📲 Gọi điện]`, `[💬 Zalo]`, `[🛡️ Báo số sai / Hoàn tiền]`).
  - **Given** a user reporting an invalid number within 24h,  
    **When** the workspace has <= 15% refund rate,  
    **Then** the system verifies via Zalo/HLR check and refunds 100% credits instantly.

---

### Story 26.7: Hermetic Quality Gates, Benchmark Suite & Anti-Zombie Chaos Testing
- **User Value:** Automated CI/CD pipelines run at $0 API cost while enforcing strict data extraction accuracy and 0-zombie process guarantees.
- **Acceptance Criteria:**
  - **Given** `nowing_evals` executing the regression benchmark,  
    **When** run with `--mode=replay`,  
    **Then** all tests pass with $0 external token cost, enforcing F1 Phone $\ge 98.0\%$, Hallucination $\le 0.1\%$, and MST Modulo 11 $\ge 99.5\%$.
  - **Given** a 72-hour continuous scraping stress test on Dokploy,  
    **When** monitored via `ps aux`,  
    **Then** the container maintains exactly 0 defunct/zombie Chromium processes due to `tini` PID 1 and 60s hard context timeouts.

---

### Story 26.10: Mission Control Glass Box UX Refinement
- **User Value:** Sales managers and SDRs can track the AI mission progress, understand costs, and download deliverables without confusion.
- **Acceptance Criteria:**
  - **Given** an active DSH mission,  
    **When** the Mission Control widget renders,  
    **Then** the title is `Trợ lý tìm lead` (not `DSH Mission Control`), the active mission query is shown as a subtitle, and the phase badge uses Vietnamese user-friendly labels (`Đang chạy`, `Hoàn thành`, `Lỗi`, `Đang trích xuất`).
  - **Given** a mission with `status === 'running'`,  
    **When** the progress bar is displayed,  
    **Then** it has a running animation (`animate-stripes` or `animate-pulse`) and shows the percentage label.
  - **Given** token velocity data is available,  
    **When** the token velocity panel renders,  
    **Then** it displays cost in both credits and dollar equivalent (e.g. `1.2 credits ≈ $0.0012`), and if budget data exists it shows a budget progress bar (`Đã dùng X% ngân sách tháng`) and estimated remaining credits.
  - **Given** the mission has completed and produced deliverables,  
    **When** the deliverables section renders,  
    **Then** each deliverable appears as a card with a file-type icon (`FileSpreadsheet`, `FileText`, `FileImage`), metadata (`sources · aspects · size`), an amber `Chứa PII` badge when `include_pii === true`, and a primary `Tải xuống` button.
  - **Given** a deliverable card with a valid download URL,  
    **When** the user clicks `Tải xuống`,  
    **Then** the browser downloads the file and a Sonner toast `Đã tải xuống {filename} ({size})` appears; on failure an error toast with retry guidance appears.
  - **Given** the mission has reasoning (CoT) subtasks,  
    **When** the widget loads,  
    **Then** the current subtask is expanded by default, past subtasks are collapsed, and each card shows title, status badge, tokens used, cost, and reasoning content (line-clamp-3 with expand).
  - **Given** the user tries to continue a research thread that does not exist,  
    **When** the system receives a 404,  
    **Then** it shows a clear `Research thread not found` error and does **not** create a thread implicitly.
- **UX-DRs covered:** UX-DR1, UX-DR2, UX-DR3, UX-DR4, UX-DR5, UX-DR11 (404), UX-DR12 (analytics).
- **FRs/NFRs covered:** FR-86, FR-85, FR-37, NFR-1, NFR-5.

---

### Story 26.11: Two-Tier Phone Unlock UX Refinement
- **User Value:** Sales reps can unlock phone numbers with transparent cost, optional fast unlock, and a reliable undo option without accidental credit spend.
- **Acceptance Criteria:**
  - **Given** a masked phone pill,  
    **When** I click it for the first time,  
    **Then** a `SmartUnlockPopover` opens showing the masked preview and cost in both credits and dollar equivalent (e.g. `1.5 credits ≈ $0.0015`).
  - **Given** the unlock popover is open,  
    **When** I look at the `1-Click Fast Unlock` option,  
    **Then** it defaults to **unchecked**, clearly states a `15 phút` TTL, and shows helper text `Bỏ qua hộp thoại này trong 15 phút tới.`
  - **Given** I have enabled `1-Click Fast Unlock`,  
    **When** I click another masked phone pill within 15 minutes,  
    **Then** the pill unlocks immediately with a brief inline spinner, no popover appears, and the 15-minute TTL resets.
  - **Given** a fast unlock session is active,  
    **When** 15 minutes pass with no interaction, or I leave the leads view, or I log out,  
    **Then** the session expires and the next click reopens the confirmation popover.
  - **Given** I confirm a single phone unlock,  
    **When** the API succeeds,  
    **Then** the pill flips (150ms `rotateX` animation) to display the real number and a Sonner toast `Đã mở khóa SĐT -1.5 credits` appears with a `Hoàn tác` action that lasts **30 seconds**.
  - **Given** I confirm via fast unlock,  
    **When** the API succeeds,  
    **Then** the toast shows the same undo action but it lasts **10 seconds**.
  - **Given** the undo toast is visible,  
    **When** I click `Hoàn tác`,  
    **Then** the system calls `relockContact`, the pill flips back to the masked state, and a toast `Đã hoàn tác mở khóa +1.5 credits` appears.
  - **Given** a phone pill is already unlocked,  
    **When** I click it,  
    **Then** it copies the normalized phone number to the clipboard and briefly shows a `✓` copied state.
  - **Given** a phone pill is disabled (DNC, invalid, or missing `contact_id`),  
    **When** I hover or focus it,  
    **Then** it shows a `Ban` icon and a tooltip explaining why it cannot be unlocked, and the click is blocked.
  - **Given** I try to unlock with insufficient credits (402),  
    **When** the backend returns the error,  
    **Then** the popover content is replaced with `Không đủ credits. Nạp thêm để tiếp tục.` and a clear top-up link/button.
  - **Given** I try to unlock a phone blocked by DNC (403),  
    **When** the backend returns the error,  
    **Then** the popover shows `Số điện thoại bị chặn bởi DNC. Không thể mở khóa.` and disables the unlock action.
  - **Given** I select multiple leads and trigger bulk unlock,  
    **When** the bulk unlock popover opens,  
    **Then** it always shows, displays the total cost (`{count × 1.5} credits ≈ ${dollars}`), disables the fast unlock toggle, and has a single `Mở khóa SĐT hàng loạt` action.
  - **Given** the phone unlock flow is used with a screen reader or keyboard,  
    **When** navigating the popover or pill,  
    **Then** locked pills have `aria-label` stating the cost, unlocked pills state the phone and copy action, the popover is a focus trap with `Enter/Space/Tab/Esc` support, and color contrast meets ≥ 4.5:1.
  - **Given** the user has set `prefers-reduced-motion`,  
    **When** the pill flips or the popover appears,  
    **Then** animations are disabled or reduced.
  - **Given** an unlock or download event occurs,  
    **When** telemetry is enabled,  
    **Then** the frontend emits the analytics events defined in UX-DR12 (`phone_unlock.popover.open`, `phone_unlock.confirm`, `phone_unlock.fast.unlock`, `phone_unlock.undo`, `phone_unlock.error`).
- **UX-DRs covered:** UX-DR6, UX-DR7, UX-DR8, UX-DR9, UX-DR10, UX-DR11 (402/403), UX-DR12 (analytics).
- **FRs/NFRs covered:** FR-65, FR-86, NFR-2, NFR-5.

## Ghi chú
- **Mồ côi/defer có chủ đích:** OQ-1 (MCP marketplace), OQ-2 (agent-tool default enable/disable) → backlog.
- **RS-9** ("project memory" của team = `ResearchThread`?) → resolve trong scope 3.9/3.7.
- Story `[DONE]` không liệt kê AC (đã implement); chỉ story `[GAP]`/`(mới)` có AC để dev thực thi.
- **Epic 13 (DROPPED 2026-08-08):** Canonical entity storage / multi-domain indexing moved to `chainlens-research`. Nowing scrapers feed `chainlens-research` via `POST /v1/ingest/scraper` (Epic 20).
- **Epic 18 (2026-08-08 correct-course):** Public agent-chat API, Agent Registry, vertical `client_id` tenancy, cost attribution and rate limiting live in **Epic 18**. Governed by AD-29/AD-30/AD-31. Entry criteria: AD-29–31 accepted; PAT/RLS threat model reviewed.
- **Epic 22 (2026-08-15):** Telegram Scraper & Channel Ingestion Engine (Web Preview + MTProto StringSession Pool + Alert Engine + AI Agent Tools). Governed by Architecture Spine `architecture-telegram-scraper-2026-08-15`.
- **Epic 25 (2026-08-16):** Superadmin & Platform Operations Control Plane. Governed by BMAD Roundtable Architecture.
- **Epic 26 (2026-08-17):** Autonomous Deep Lead Missions & Unified ChainLens/DSH Infrastructure. Governed by Architecture Spine `architecture-unified-nowing-chainlens-dsh-2026-08-17/ARCHITECTURE-SPINE.md` (AD-101 to AD-110).
- **Epic structure:** Epics 12–17 may have Original + Extended sections. Sprint-status tracks all stories under one epic key.
- **Vision notes:** FR-53/FR-55 covered by existing scrapers; FR-54 deferred (ChainLens). Epics 14–17 are Phase 2 priority unless already in flight.

---

## Cross-Cutting Dependency Mapping

The following stories rely on shared building blocks introduced in **Epic 20** and on the **Story 6.8 Generic Alert Engine**. They must not be scheduled before their prerequisite is complete.

| Story | Prerequisite | Why |
|---|---|---|
| 12.4 Vietnam Job Aggregator | Story 20.1 (`NowingIngestService`) | sends normalized job listings to `chainlens-research` |
| 14.1 RSS Feed Integration | Story 20.1 (`NowingIngestService`) | sends RSS articles to `chainlens-research` |
| 15.1 CafeF Financial Data Integration | Story 20.1 (`NowingIngestService`) | sends CafeF financial chunks to `chainlens-research` |
| 15.2 Vietstock Deep Financials | Story 20.1 (`NowingIngestService`) | sends Vietstock chunks to `chainlens-research` |
| 16.1 masothue.com Company Data | Story 20.1 (`NowingIngestService`) | sends company chunks to `chainlens-research` |
| 16.2 Official Business Registry | Story 20.1 (`NowingIngestService`) | sends registry chunks to `chainlens-research` |
| 17.1 Lazada Product Data | Story 20.1 (`NowingIngestService`) | sends Lazada product chunks to `chainlens-research` |
| 17.2 Shopee Product Data | Story 20.1 (`NowingIngestService`), Story 6.8 | sends Shopee product chunks + alert template |
| 6.11 Vertical Alert Rule Templates | Story 6.8 (Generic Alert Engine) | Consolidated alert templates for news, stock, company, price-drop, competitor |
| 6.12 Narrative Report Engine for Indexed Data | Story 6.8 (Generic Alert Engine) | Consolidated news digest, financial trend, company timeline |
| 12.6 Saved Searches | Story 6.8 (Generic Alert Engine) | saved-search `AlertRule` template |
| 12.9 Job Market Alerts | Story 6.8 (Generic Alert Engine), Story 12.6 | job-market `AlertRule` template on top of saved searches |
| 22.3 Telegram Alert & Agent Tools | Story 6.8 (Generic Alert Engine), Story 22.1, Story 22.2 | Realtime message matching triggers `AlertRule` & AI Agent tools |
| 9.5 Metered Deep-Research Endpoint (Self-Host) | Story 9.6 (Memory Provenance & Re-Validation) | 9.5 deferred; requires 9.6 provenance recipe + SCP approval before dev |
| 24.1 Drip Outreach Campaign Engine | Story 23.2 (Zalo Webhook/ZNS), Story 6.8 (Scheduler) | Scheduled cadence execution + ZNS template dispatch |
| 24.2 Waterfall Phone & MST Verification | Story 20.1 (`NowingIngestService`), Story 21.3 (Enriched Contact) | Multi-tier phone & corporate tax registry enrichment |
| 24.3 Multi-Seat Team CRM Pipeline | Story 23.4 (RLS & Partitioning), Story 8.12 (Workspace Limits) | Multi-seat tenant isolation & shared credit quota locks |
| 24.4 Nowing Lead Clipper Extension | Story 21.15 (Universal Lead Orchestrator) | Direct REST payload ingest to workspace leads table |
| 24.5 Vertical Playbook Marketplace | Story 6.6, Story 6.7 (Playbook Reuse & Schema UI) | Schema-driven dynamic modal input & pipeline orchestration |
| 24.6 Two-Way AI Outreach Auto-Reply | Epic 11 (Telegram Bot), Story 23.2 (Zalo Webhook) | Inbound message webhook processing & RAG-grounded auto-reply |
| 25.1 User/Workspace Hub & Impersonation | Story 8.11 (Global Models), Story 8.12 (Workspace Limits) | Multi-tenant user directory & scoped JWT session switching |
| 25.2 Manual Credit Adjustment Desk | Story 21.18 (Credit Wallet Ledger) | 2-tier lock atomic credit topup & audit ledger |
| 25.3 Affiliate Payout Approval Desk | Story 23.3 (Automated VietQR Payouts), Story 21.18 (Partners) | Anti-fraud graph scoring & 1-click Napas 24/7 bank transfer |
| 25.4 Cost & Queue Telemetry | Story 23.1 (Celery Scraper Pool), Story 8.11 (Pricing Registration) | Realtime aggregate token COGS & worker DLQ purge |
| 25.5 Dynamic Scraper Rule Engine | Story 23.1 (Scraper Worker Pool), Story 22.1 | Redis Pub/Sub live selector invalidation without restart |
| 25.6 Security Audit Logs & Broadcasts | Story 21.14 (DNC Registry), Story 23.4 (RLS Isolation) | Decree 13 PDPD immutable audit trail & in-app banner push |
| 26.1 FastMCP & Stateless Ingestion | Story 20.1 (`NowingIngestService`), AD-101, AD-109 | FastMCP batch lead ingestion & idempotent ChainLens callback |
| 26.2 dsh-worker Sidecar & Stream | Story 26.1, AD-102, AD-108 | Redis Streams autonomous worker loop with `XAUTOCLAIM` |
| 26.3 Hybrid LLM Router | Story 26.2, AD-103 | vLLM 14B AWQ local inference & Cloud fallback circuit breaker |
| 26.4 PII Vault & Opt-Out Blacklist | Story 26.1, AD-105, AD-110 | AES-256 encryption, HMAC blind index, Decree 13 compliance |
| 26.5 Glass Box Mission Control | Story 26.2, Story 26.4, AD-104, AD-110 | Split Canvas 4-stage stepper & Two-Tier Phone Unlock UX |
| 26.6 Telegram Checkpoint & Auto-Refund | Story 26.2, Story 26.4, Epic 11, AD-110 | Mobile glanceable card, `editMessageText` & 15% refund cap |
| 26.7 Hermetic Evals & Chaos Testing | Story 26.1 - 26.6, AD-107, AD-108 | $0 replay test suite, quality gates & 0-zombie verification |
| 26.9 Wide Research & Pro Excel | Epic 26, AD-112 | Client gọi Chainlens Wide Research + OpenPyXL Pro Formatter qua Daytona Sandbox |
| 24.8 Browser Operator & Takeover | Story 24.4, AD-111 | Capability `browser_operator.execute` qua Plasmo extension CDP bridge; authenticated tabs; `web_crawler` subagent prompt; live takeover với `requires_human`/`challenge` |
| 6.10 Mail Gateway & Scheduled 2.0 | Epic 6, Story 6.8, AD-115 | Webhook task@nowing.ai + Celery Beat Delta Analysis reporting |
| 3.18 Projects Workspace & Skills Hub | Epic 3, AD-1 | Projects Master Instructions context auto-inject + .skill.md modular hub |
| 27.1 Web App Builder & Design View | AD-113, AD-114 | Next.js generator + 1-click *.apps.nowing.net deploy + Mark Tool AST mutator |
| 27.2a Manus Slides Presentation Studio (Chat) | AD-112, AD-114 | PPTX/Marp chat-first generation, artifact panel, tool binding |
| 27.2b Speaker Diarization Meeting Minutes (Chat) | AD-112 | Chat-first audio diarization, action items, artifact panel |

> **Merge decision (2026-08-20):**
> - 14.3, 15.3, 16.3, 17.3, 17.4 merged into **Story 6.11 — Vertical Alert Rule Templates**.
> - 14.4, 15.4, 16.4 merged into **Story 6.12 — Narrative Report Engine for Indexed Data**.
> - Các section cũ giữ lại dưới dạng `[MERGED INTO ...]` để traceability.
> - 17.5 should reuse `ecommerce_products` + `ecommerce_price_history` tables and price-drop alert patterns built for Shopee (AD-EC-1..6).
> - 27.2 split into **27.2a PPTX/Marp chat-first presentation studio** and **27.2b speaker-diarization meeting minutes** (2026-08-24), both applying 27.1a chat-mode/tool-binding/artifact pattern.

---

### Story 26.9a: Wide Research Crawl Subgraph
**Scope:** Tách phần "Wide Research" ra khỏi client độc lập, biến thành **LangGraph `crawl` subgraph** trong DSH mission (bổ sung cho `LangGraphMissionExecutor` của Story 26.8). Subgraph gọi `chainlens.research` với **`output=table` + `outputSchema`** (Direction A — sử dụng contract ChainLens đã có, không chờ `output=wide_research` query param), parse `ResearchOutput.structured_output` / `answer`, ghi `cost_micros` vào `checkpoint.cost_micros`, và lưu ma trận `sources` / `wide_research_matrix` vào `dsh_missions.checkpoint` JSONB để resumption. **Tận dụng code đã có:** `ChainLensServiceAuth` (`app/services/chainlens/auth.py`), `ResearchInput`/`ResearchOutput` (`app/capabilities/chainlens/research/schemas.py`), ChainLens research executor (`app/capabilities/chainlens/research/executor.py`), `DshRestClient` (`app/tasks/dsh_worker.py`), DSH mission routes (`app/routes/dsh_routes.py`), `LangGraphMissionExecutor` (`app/tasks/dsh_worker_langgraph.py`). **Code mới:** `app/tasks/dsh_worker_crawl_subgraph.py`, unit tests cassettes. Story 26.9a xong mới unblock 26.9b. Governed by `AD-102`, `AD-106`, `AD-107`, `AD-108`, `AD-112`.

### Story 26.9b: Pro Excel Formatter in Daytona Sandbox
**Scope:** Nhận `checkpoint.wide_research_matrix` từ 26.9a, chạy Pro Excel Template Script trong **Daytona sandbox đã có sẵn** để xuất `.xlsx` đa tab. **Tận dụng code đã có:** Daytona sandbox lifecycle (`middleware/filesystem/sandbox.py`), `sandbox_routes.py`, pre-installed `pandas`/`numpy`/`openpyxl` (`execute_code/description.py`). **Code mới:** template `scripts/sandbox_pro_excel_template.py` và node `deliver` trong LangGraph (hoặc mở rộng `ingestion`). Governed by `AD-112`.

### Story 26.9c: Native `wide_research` Matrix Upgrade

As a DSH Mission researcher,
I want the LangGraph `crawl` subgraph to use ChainLens's native `output=wide_research` engine,
so that multi-entity competitive research matrices (up to 50 entities) are generated with native matrix citations rather than the fallback `output=table` workaround.

**Acceptance Criteria:**
1. **Given** a DSH mission with research targets (10–50 entities), **When** the LangGraph crawl subgraph executes, **Then** it calls ChainLens `POST /api/v1/search` with `output: 'wide_research'`, `stream: true`, and `numEntities: N`.
2. **Given** ChainLens streams `entity_result` events containing `entityName`, `attributes`, and `citations`, **When** the stream completes, **Then** `dsh_worker_crawl_subgraph.py` aggregates all entities into `checkpoint.wide_research_matrix`.
3. **Given** `checkpoint.wide_research_matrix` exists, **When** mission resumes from checkpoint, **Then** the crawl node skips re-invoking ChainLens and transitions directly to reasoning.
4. **Given** `entity_result` events stream in over 45–120s (AD-108), **When** each entity completes, **Then** it is persisted incrementally to `checkpoint.wide_research_matrix` so a worker restart never loses completed entities; UI shows live progress "Đã phân tích N/M thực thể…".

**Dev notes (Amelia 2026-09-20):** `dsh_worker_crawl_subgraph.py` already forwards `output`/`outputSchema`; change to `output="wide_research"` + `numEntities`, handle SSE `entity_result` events, persist each entity incrementally to `checkpoint.wide_research_matrix` (AD-108). `ResearchInput.output` Literal (`schemas.py:116`) may need `"wide_research"` added.

_Governed by `AD-102`, `AD-106`, `AD-108`, `AD-112`._


---

### Story 24.8: Browser Operator CDP Tool for DSH Crawl + Human Live Takeover
**Scope:** 24.8 cung cấp một **capability `browser_operator.execute`** để agent điều khiển trình duyệt Chrome của user qua CDP thông qua Plasmo extension. Chi tiết:
- (a) `app/capabilities/browser_operator/` (`definition.py`, `schemas.py`, `executor.py`) đăng ký CDP tool với các action `navigate`, `click`, `fill`, `scroll`, `extract`, `take_screenshot`, `detect_challenge`.
- (b) `app/agents/chat/multi_agent_chat/subagents/builtins/web_crawler/system_prompt.md` hướng dẫn subagent gọi `browser_operator.execute` khi user yêu cầu điều khiển trình duyệt (`mở trang`, `click`, `scroll`, `screenshot`, etc.).
- (c) `GET /api/v1/dsh/cdp/stream` (SSE) và `POST /api/v1/dsh/cdp/result` (REST) kết nối backend với extension; kết quả chứa `requires_human`/`challenge` khi gặp CAPTCHA/2FA.
- (d) Chrome extension `background/cdp-bridge.ts` dùng `fetch` SSE reader, `chrome.debugger`, tìm/focus tab theo hostname, tạo tab mới nếu cần, tự động detect challenge signature, retry khi gửi kết quả.
- (e) UI Human Live Takeover trong `popup.tsx` cho phép user tạm dừng/resume khi gặp challenge (hiện tại lưu `activeMissionId` để popup render nút "Release Control"; dashboard popover vẫn là công việc mở rộng).
- (f) `app/tasks/dsh_worker_browser_operator.py` / `dsh_worker_langgraph.py` giữ nguyên làm DSH subgraph wrapper gọi capability.

**Tận dụng code đã có:** Plasmo framework (`@plasmohq/storage`, popup routing, `background/index.ts`), capability/tool registry (`app.capabilities`), Redis pubsub, `LangGraphMissionExecutor`. **Code mới:** `app/capabilities/browser_operator/`, SSE endpoint `cdp_stream`, REST endpoint `cdp_result`, challenge detection trong extension. WebSocket điều khiển thủ công bị loại bỏ. Có thể tách thành 24.8a (CDP capability + prompt-in-UI) và 24.8b (full mission pause/resume + dashboard takeover). Governed by `AD-111`.

---

### Story 6.10: Inbound Mail Gateway (`task@nowing.ai`) & Stateful Scheduled Tasks 2.0
**Scope:** Thêm email adapter vào gateway framework và nâng cấp Celery scheduler thêm delta analysis. Với `LangGraphMissionExecutor` (26.8) đã có checkpoint/resumption qua `dsh_missions.checkpoint`, phần **Stateful Scheduled Tasks 2.0** nên được triển khai như một **DSH mission template** (`schedule_type=recurring_report`) thay vì snapshot storage + scheduler riêng. **Tận dụng code đã có:** Gateway webhook framework (`gateway_webhook_routes.py`), Celery Beat scheduler (`celery_app.py`), `LangGraphMissionExecutor` (`app/tasks/dsh_worker_langgraph.py`), `dsh_missions.checkpoint` JSONB. **Code mới:** (a) `app/gateway/email/adapter.py` tiếp nhận webhook SendGrid/Mailgun, parse attachment, enqueue DSH mission, reply SMTP, (b) `app/tasks/dsh_worker_scheduled_mission.py` enqueue recurring missions từ Celery Beat, (c) `ingestion` node viết snapshot vào checkpoint. Snapshot storage table riêng bị loại bỏ. Có thể tách thành 6.10a (Mail Gateway) và 6.10b (Scheduled DSH Mission). Governed by `AD-115`.

---


### Story 6.11: Vertical Alert Rule Templates
**Scope:** Đăng ký sẵn các `AlertRule` template cho news (`new_items`), stock (`price_change`/`threshold_cross`), company (`threshold_cross`), e-commerce price-drop (`price_change`) và competitor tracking (`new_items`/`price_change`) trên nền **Generic Alert Engine** (Story 6.8). Mỗi template điền sẵn `capability_id`, `query`, `schedule`, `diff_strategy` và `notification_channels` để user bật cảnh báo trong một click mà không cần viết automation. Tận dụng `app/alerts/`, bảng `AlertRule`/`AlertSnapshot`/`AlertSubscription`, và các scraper/capability hiện có (`news.rss`, `cafef.scrape`, `vietstock.scrape`, `masothue.scrape`, `shopee.scrape`, `lazada.scrape` khi có). **Không xây scheduler hay notification path mới.** Với `LangGraphMissionExecutor` (26.8), `notification_channels` có thể thêm `dsh_mission` để alert trigger một DSH mission (ví dụ: tự động research khi có competitor news).

**Acceptance Criteria:**
- **Given** Generic Alert Engine đã có, **When** user bật template "News Alerts & Topic Monitoring", **Then** tạo `AlertRule` với `capability_id='news.rss'`, `diff_strategy='new_items'`, lịch daily mặc định.
- **Given** template "Stock Price Alerts", **When** bật, **Then** tạo `AlertRule` với `capability_id='vietstock.scrape'`/`cafef.scrape`, `diff_strategy='price_change'` hoặc `threshold_cross`.
- **Given** template "Company Alerts", **When** bật, **Then** tạo `AlertRule` với `capability_id='masothue.scrape'`, `diff_strategy='threshold_cross'` theo dõi thay đổi trạng thái/ngành/người đại diện.
- **Given** template "Price Drop Alerts", **When** bật, **Then** tạo `AlertRule` với `capability_id='shopee.scrape'`/`lazada.scrape`, `diff_strategy='price_change'`.
- **Given** template "Competitor Tracking", **When** bật, **Then** tạo `AlertRule` theo dõi `new_items` (biến thể mới, tồn kho) và `price_change` trên sản phẩm đối thủ.
- **Given** template cần capability chưa có (ví dụ `lazada.scrape`), **When** user bật, **Then** UI hiển thị `not_available` và không tạo rule lỗi.
- **Given** alert từ template kích hoạt, **When** user xem notification, **Then** có deep-link đến kết quả đã index trên `chainlens-research` và hiển thị old-vs-new / lý do trigger.

**Gộp từ:** Story 14.3, 15.3, 16.3, 17.3, 17.4.
**Governed by:** AD-33, AD-34, AD-35.

---

### Story 6.12: Narrative Report Engine for Indexed Data
**Scope:** Re-scope thành **DSH mission deliverable** / `ingestion` node extension: truy vấn `chainlens-research` lấy dữ liệu đã index theo topic/công ty/sản phẩm, rồi prompt LLM tổng hợp thành narrative (digest, trend, timeline) và ghi vào `checkpoint.deliverables`. Tận dụng `generate_report` deliverable tool, `chainlens.research` capability, `LangGraphMissionExecutor` (26.8), và Generic Alert Engine scheduler để trigger DSH mission. Output: news digest, financial trend detection, company timeline. **Không viết scheduler hay synthesis code riêng cho từng vertical.** Sau 26.8, report engine nên chạy như một mission type `narrative_report` với `crawl` → `reasoning` → `extraction` → `ingestion` nodes.

**Acceptance Criteria:**
- **Given** các topic đang theo dõi, **When** schedule "News Digest" chạy, **Then** engine query `chainlens-research` cho mỗi topic, lấy articles đã index, prompt LLM sinh summary có cấu trúc kèm `sourceId` citations.
- **Given** công ty/cổ phiếu theo dõi, **When** schedule "Financial Trend" chạy, **Then** engine query historical financial `Chunk[]`, mô tả trend (revenue growth, margin change) với supporting data points và citations.
- **Given** một công ty, **When** request "Company Timeline", **Then** engine gọi `chainlens-research` timeline API (hoặc search với timeline filters) và render events theo trình tự thời gian với source badges.
- **Given** LLM synthesis fail hoặc dataset rỗng, **When** engine chạy, **Then** trả `degraded=true` với `degradation_reasons` và retry action.
- **Given** report được tạo, **When** user click citation, **Then** source mở trong chat với provenance drawer.

**Gộp từ:** Story 14.4, 15.4, 16.4.
**Governed by:** AD-34, AD-35.

---

### Story 3.18: Projects Persistent Workspace & Modular Skills Hub
**Scope:** Thêm layer Project vào workspace hiện có và xây concept Skills Hub mới. **Tận dụng code đã có:** Workspace CRUD + RBAC (`workspaces_routes.py` — 619 dòng, roles, limits, MCP tool toggles), Prompt CRUD (`prompts_routes.py` — name, mode, content), Documents management (`documents_routes.py` — File/Note/Extension types), `LangGraphMissionExecutor` (`app/tasks/dsh_worker_langgraph.py`). **Code mới (gần toàn bộ):** (a) entity `Project` (DB migration + API) chứa Master Instructions + pinned documents, (b) auto-inject project context vào system prompt trước mỗi chat turn (middleware hook trong `new_chat_routes.py`), (c) document pinning field + API, (d) `.skill.md` parser và Modular Skills registry. **Kiến trúc mới:** Skills Hub có thể đăng ký skill như một **LangGraph subgraph** hoặc **DSH mission template**, cho phép agent sử dụng DSH mission làm một skill có thể gọi (ví dụ: "Research competitor X").

---

## Epic 27: Full-Stack Web App Builder, Instant Hosting & Creative Studio
**Epic goal:** Cung cấp trọn bộ công cụ sáng tạo và sản xuất phần mềm tự hành gồm Web Builder deploy `*.apps.nowing.net`, công cụ chỉnh sửa trực quan Design View (Mark Tool), studio soạn thảo slide thuyết trình PPTX/Marp, và pipeline bóc tách ghi âm cuộc họp thành Action Items.
**FRs:** FR-93 (Web App Builder & Instant Hosting), FR-94 (Design View Mark Tool & Presentation Studio).
**ADs:** AD-113, AD-114.

**Stories:**

### Story 27.1: Full-Stack Web App Builder, 1-Click Hosting & Design View Mark Tool

### Story 27.1a: Web Builder Chat Mode MVP for Sales & Marketing

### Story 27.1b: Web App Build & Preview Runner

### Story 27.1c: Web App Container Deploy & Custom CNAME

### Story 27.1d: Web App Mark Tool & JSX AST Mutator

### Story 27.2a: Manus Slides Presentation Studio from Chat

### Story 27.2b: Speaker Diarization Meeting Minutes from Chat



**Acceptance Criteria (đã phê duyệt 2026-08-20):**

**27.1 — Web App Builder:**
- **Given** người dùng mô tả web app bằng ngôn ngữ tự nhiên, **When** builder sinh code, **Then** một dự án Next.js + Tailwind được ghi vào `/workspace/web-app` và trả về preview URL.
- **Given** người dùng bấm `Publish`, **When** app vượt qua validation, **Then** nó được deploy lên `https://[app].apps.nowing.net` với chứng chỉ SSL hợp lệ.
- **Given** Mark Tool đang hoạt động, **When** người dùng bấm một phần tử trên trang, **Then** công cụ bắt bounding box selector và cập nhật JSX AST.

**27.2 — Slides & Meeting Minutes:**
- **Given** một prompt trình bày, **When** người dùng yêu cầu xuất PPTX, **Then** một file `.pptx` 16:9 được sinh ra với speaker notes và biểu đồ.
- **Given** một bản ghi cuộc họp, **When** người dùng yêu cầu diarization, **Then** output chứa action items theo từng người nói và tài liệu meeting minutes.
- **Given** STT service không nhận diện được giọng nói, **When** yêu cầu diarization, **Then** hệ thống trả về kết quả rỗng mà không crash pipeline.


> **Prerequisite definitions:**
> - **Story 20.1** = `NowingIngestService.to_chunks()` + `POST /v1/ingest/scraper` contract.
> - **Story 20.2** = gap-fill caller + cost allocation (Nowing side).
> - **Story 20.3** = `NowingPrivateProvider` for `POST /v1/private-data/search`.
> - **Story 20.4** = `ChainLensServiceAuth` + cost ledger sync.
> - **Story 6.8** = Generic Alert Engine in Epic 6 Automation infrastructure (scheduler + `RunService` + notification dispatch).

---

## Epic 28: Self-Host Trust, Data Portability & Cloud GA Legal Readiness

**Epic goal:** Người dùng self-host và cloud có thể tin tưởng Nowing với research memory dài hạn: dữ liệu có thể xuất, được mã hóa, quản lý bởi policy rõ ràng, và self-host chạy trong <10 phút.

**FRs:** FR-95 (Data export & portability), FR-96 (Encryption-at-rest & key management cho cloud), FR-97 (ToS/legal review + retention policy cho scrape data), FR-98 (Self-host OSS onboarding <10 min).

**ARs:** AR-11 (data export/portability), AR-12 (encryption-at-rest + key management), AR-13 (ToS/legal review + right-to-delete), AR-14 (self-host onboarding <10 phút).

**UX-DRs:** UX-DR-PRFAQ-2 (self-host onboarding flow).

**NFRs / NFR signals:** NFR-2 (Security), NFR-3 (Observability), RS-11 (legal/ToS + retention policy), RS-12 (encryption-at-rest), RS-13 (self-host onboarding / aha recall).

**Architectural invariants (INV-28.1 – INV-28.4):**
- **INV-28.1 (Cloud key hierarchy):** Cloud hỗ trợ managed key mặc định và BYOK (customer-managed key) tùy chọn; v1 encrypt `content`, PII trong `source_input`, và metadata `MemoryVersion`/`MemoryRelation` trước khi ghi disk; **defer** encrypt `embedding` cho đến khi có benchmark searchable encryption, vì `embedding` dùng HNSW/GIN search.
- **INV-28.2 (Right-to-delete without cascade):** Retention policy cho phép user xóa 1 memory cụ thể + versions + relations mà không xóa workspace hoặc research thread; mọi xóa phải có dry-run và ghi `audit_events`.
- **INV-28.3 (Self-host billing off by default):** Self-host install không yêu cầu Nowing Cloud API key để chạy core; deep-research engine gọi qua Cloud API key tùy chọn, local model có thể thay thế embedding/LLM.
- **INV-28.4 (Portability format stable):** Data export dùng OKF (đã có) làm canonical bundle; JSON/CSV là derived view; import-OKF là fast-follow để giảm lock-in fear.

**Dependencies:** Epic 1 (auth/RBAC), Epic 3 (memory schema/provenance), Epic 8 (billing/cost/wallet), Epic 9 (self-host research path qua Nowing Cloud API). Không phụ thuộc Epic 4/7.

**Architecture Decisions:**
- `AD-28.1` — Encryption-at-Rest Strategy for Nowing Memory.
- `AD-28.2` — Data Export / OKF Bundle.
- `AD-28.3` — Retention & Right-to-Delete.
- `AD-28.4` — Self-Host OSS Onboarding.
- `AD-46` — Recall Precision / Noise Threshold Ratification (Story 3.18).

**Stories:**

### Story 28.1: Workspace Memory & Research Data Export

As a workspace owner,
I want to export all workspace memory, research threads, and citations in JSON or CSV on top of OKF,
So that I can back up, migrate, or leave the platform without lock-in.

**Acceptance Criteria:**

**Given** a workspace with memories, research threads, and citations, **When** an owner requests a portable export, **Then** the backend produces a ZIP containing JSON/CSV files plus the canonical OKF bundle, and the export is scoped strictly to that workspace.

**Given** a workspace with no memories or documents, **When** an export is requested, **Then** it returns an empty but valid bundle with `item_count=0` instead of a 500 error.

**Given** the export contains memory with `source_run_id` or `source_uuid`, **When** the CSV is opened, **Then** provenance fields are preserved as stable identifiers so citations can be re-linked after import.

**Given** a large workspace with >10,000 memories, **When** the export runs, **Then** it streams in batches, enforces a file size limit per part, and does not OOM the worker.

**Given** a memory has a corrupted embedding or missing `content`, **When** the export reaches that row, **Then** it logs a `export_row_skipped` warning and continues, producing a valid bundle.

**And** the export redacts API keys, OAuth tokens, and embeddings if the user selects a human-readable format (CSV/JSON without vectors).

_FR-95 · AR-11 · RS-8 · INV-28.4 · AD-28.2._

### Story 28.2: Encryption-at-Rest for Cloud Memory

As a cloud workspace user,
I want memory content, PII source input, and metadata encrypted at rest with a managed or customer-managed key,
So that my long-term research data is protected if the underlying storage is compromised.

**Acceptance Criteria:**

**Given** cloud deployment with `NOWING_ENCRYPTION_KEY_PROVIDER=managed|byok`, **When** a memory row is inserted or updated, **Then** `content`, sensitive `source_input`, `MemoryVersion.content`, and `MemoryRelation` soft-delete metadata are encrypted before being written to disk, not just protected by TLS.

**Given** `embedding` encryption is not enabled (v1), **When** a vector search runs, **Then** it uses the existing HNSW index on plaintext `embedding` with no additional latency, satisfying the performance gate.

**Given** the same cloud deployment, **When** a memory is read, **Then** the backend decrypts it transparently and returns plaintext to authorized callers; unauthorized tenants never see plaintext or raw ciphertext.

**Given** a feature flag `MEMORY_ENCRYPTION_V1` is OFF, **When** a memory is written, **Then** it is written as before, allowing staged rollout and rollback.

**Given** a BYOK key is rotated, **When** the rotation job runs, **Then** old ciphertext is re-encrypted with the new key without downtime, without exposing plaintext in logs, and row-level `key_id` metadata is updated.

**Given** a self-host deployment with `NOWING_ENCRYPTION_KEY_PROVIDER=none` (default), **When** memory is written, **Then** it remains plaintext unless the admin explicitly configures a local key, preserving OSS simplicity.

**And** encryption metadata (`key_id`, `algorithm`, `iv`) is stored per row so a single compromised key does not force a full database restore.

_FR-96 · AR-12 · RS-12 · NFR-2 · INV-28.1 · AD-28.1._

### Story 28.3: ToS / Legal Review & Retention Policy for Long-Term Scrape Data

As a data protection officer / cloud user,
I want Nowing to have a documented ToS/legal review and a retention / right-to-delete policy for data kept in long-term memory,
So that the cloud GA is legally safe and users can remove infringing or outdated content.

**Acceptance Criteria:**

**Given** a list of scrape sources used by Nowing (Reddit, YouTube, TikTok, Amazon, Google Maps, etc.), **When** legal review is performed, **Then** a `_bmad-output/planning-artifacts/legal/tos-review-2026-08-21.md` document records: (a) which sources permit long-term storage, (b) which require attribution, (c) which prohibit reproduction, (d) recommended retention windows per source type, and (e) a **source risk tier** (low/medium/high) for cloud enablement decisions.

**Given** a high-risk source (e.g. TikTok with restrictive ToS), **When** cloud workspace owner browses settings, **Then** that source is disabled by default with an explicit legal warning and does not appear in auto-extract unless owner opts in.

**Given** the ToS review is approved, **When** an admin initiates a bulk deletion by `source_type` + `source_id`, **Then** the system runs a dry-run that lists affected `Memory` rows and total bytes, and only purges after explicit confirmation, with all actions logged to `audit_events`.

**Given** a workspace owner requests right-to-delete for a specific memory, **When** the erasure is confirmed, **Then** the memory, its versions, its relations, and its embedding are purged within the SLA, and an audit log entry is written to `audit_events`.

**Given** a bulk deletion of >100,000 memories, **When** the job runs, **Then** it is chunked into batches with progress reporting and can be cancelled without corrupting the index.

**Given** self-host vs cloud deployment, **When** the policy is published, **Then** it clearly states that self-host users retain responsibility for source compliance, while cloud Nowing acts as a processor with documented retention windows.

**And** the policy is linked from the public docs, signup flow, and workspace settings before cloud GA.

_FR-97 · AR-13 · RS-11 · INV-28.2 · AD-28.3. Legal review approved 2026-08-21; see `legal/tos-review-2026-08-21.md`._

### Story 28.4: Self-Host OSS Onboarding in Under 10 Minutes

As a developer evaluating Nowing,
I want to self-host the open-core with `docker compose` and have a working workspace with local or remote LLM/embedding in under 10 minutes,
So that I can trust the product and try it without a cloud account.

**Acceptance Criteria:**

**Given** a fresh Linux, macOS, or Windows WSL2 machine with Docker installed, **When** the user runs `curl -fsSL .../install.sh | bash`, **Then** within 10 minutes Postgres, Redis, backend, frontend, and MCP server are healthy and the web UI is reachable at `http://localhost:3000`.

**Given** a host with existing Postgres/Redis on default ports, **When** the install script detects the conflict, **Then** it prompts for alternative ports and updates `.env` + `docker-compose` accordingly.

**Given** the install script runs, **When** the user has no OpenAI/Anthropic key, **Then** the script detects and offers a local embedding/LLM option (e.g. Ollama with `nomic-embed-text` + `llama3.1`) and sets `LOCAL_MODEL=true` so core memory features work offline.

**Given** a first-time user opens the web UI, **When** they create an account and ask the agent to remember a fact, **Then** `nowing_remember` writes to `Memory`, `nowing_recall` returns it, and the aha moment happens without cloud dependency.

**Given** the install environment has no internet, **When** the user pre-pulls the Ollama model image, **Then** the offline path still completes within 10 minutes after `install.sh` is available locally.

**Given** the user later wants cloud deep-research, **When** they add `NOWING_CLOUD_API_URL` + `NOWING_SELF_HOST_API_KEY`, **Then** self-host routes research through Nowing Cloud metered API and does not need an engine key.

**And** the README quick-start is rewritten to match the new install script and local-model path, and a CI smoke test runs the install on a fresh Ubuntu VM nightly.

_FR-98 · AR-14 · RS-13 · INV-28.3 · AD-28.4._

### Story 28.5: Workspace Memory Storage Cap & Retention Lifecycle

As a cloud workspace owner,
I want my workspace to enforce a memory count/storage cap and apply a retention lifecycle to old memories,
So that my workspace cannot grow unbounded, my costs are predictable, and I stay compliant with scraped-source ToS.

**Acceptance Criteria:**

**Given** a workspace is at or over its `max_memory_count` or `max_memory_bytes` limit, **When** any code path calls `MemoryRepository.create_memory`, **Then** the request is rejected with `403 limit_exceeded` before a new row is inserted.

**Given** a memory write matches an existing near-duplicate, **When** `MemoryRepository.create_memory` updates the existing row, **Then** the limit check does not reject the write because the count does not increase.

**Given** a workspace with no memory limit or a self-hosted deployment, **When** a memory is created, **Then** the write succeeds without a limit check.

**Given** the workspace owner configures `memory_retention_days`, `memory_auto_archive_enabled`, and `memory_retention_action` in settings, **When** the daily retention task runs, **Then** it archives (`Memory.archived_at = now()`) or hard-deletes old memories accordingly and excludes archived rows from all recall/search.

**And** `DELETE /workspaces/{id}/memories/{id}` hard-deletes a specific memory with audit; bulk deletion of >100,000 memories is chunked into 1,000-row batches with dry-run, progress reporting, and cancel-ability, with all actions logged to `audit_events`.

_Full implementation spec in `_bmad-output/implementation-artifacts/stories/28-5-workspace-memory-storage-cap-and-retention.md`._
_FR-97 (retention/right-to-delete) · NFR-1b/1c/1d (memory bound) · AD-18 · AR-13 · RS-11 · INV-28.2 · AD-DEFER-4 · AD-28.3._

### PRFAQ-Derived Requirements Coverage Map

| Requirement | Epic | Notes |
|---|---|---|
| **FR-95** Data export & portability | **Epic 28** | Export workspace memory/research threads/citations ra JSON/CSV trên OKF bundle (28.1). |
| **FR-96** Encryption-at-rest & key management (cloud) | **Epic 28** | Tiered encryption: content + PII/metadata v1, embedding v2 (28.2, AD-28.1). |
| **FR-97** ToS/legal review + retention policy | **Epic 28** | Review ToS nguồn scrape, source risk tier, right-to-delete workflow (28.3); cap/retention lifecycle implementation (28.5). |
| **FR-98** Self-host OSS onboarding <10 min | **Epic 28** | README + `docker compose` + local LLM/embedding config + install script (28.4). |
| **FR-99** Recall precision/noise gate | **Epic 3** | Chốt ngưỡng precision/noise trên `nowing_evals` trước khi scale (3.18). |
| **AR-11** Data export/portability | **Epic 28** | Same as FR-95. |
| **AR-12** Encryption-at-rest + key management | **Epic 28** | Same as FR-96. |
| **AR-13** ToS/legal review + right-to-delete | **Epic 28** | Same as FR-97. |
| **AR-14** Self-host onboarding <10 phút | **Epic 28** | Same as FR-98. |
| **AR-15** Refine recall precision gate | **Epic 3** | Same as FR-99. |
| **AR-17** SaaS admin operations console | **Epic 29** | Custom roles, subscription tier, bulk operations, health analytics, memory browser (29.1–29.6). |
| **AR-18** Auditability & traceability admin bulk op | **Epic 29** | Append-only `audit_events` cho mọi bulk op và tier change. |
| **UX-DR-PRFAQ-1** Memory browser / research timeline | **Epic 29** *(chính)* | UI cho analyst duyệt memory theo thread/source/confidence (29.5). |
| **UX-DR-PRFAQ-2** Self-host onboarding flow | **Epic 28** | Landing page + README hướng dẫn `docker compose` + MCP. |
| **UX-DR-PRFAQ-3** Memory correction / version history | **Epic 3** *(post-MVP)* | UI flag/update fact, xem version history & relations. |
| **UX-DR-PRFAQ-4** Cost control / auto-extract budget dashboard | **Epic 8** *(chính)* | Per-workspace budget toggle + cost/turn panel (8.14). |
| **UX-DR-PRFAQ-5** SaaS admin operations console | **Epic 29** | `/admin/saas` workspace directory, plan/tier, quota usage, health score, bulk action. |
| **UX-DR-PRFAQ-6** Analyst memory browser / research timeline | **Epic 29** | Filter memory theo thread/source/confidence/time, click-to-source, flag fact. |

---

## Epic 26 UX Refinement

| Requirement | Epic / Story | Notes |
|---|---|---|
| `UX-DR1` Mission Control header clarity | **Epic 26** (Story 26.10) | Title, query display, Vietnamese phase badges. |
| `UX-DR2` Running progress bar animation | **Epic 26** (Story 26.10) | `animate-stripes`/`animate-pulse`. |
| `UX-DR3` Cost transparency (credits + $, budget %) | **Epic 26** (Story 26.10) | Token velocity panel + budget progress. |
| `UX-DR4` Deliverable card + PII safety + toast | **Epic 26** (Story 26.10) | Download prominence and safety UX. |
| `UX-DR5` CoT progressive disclosure | **Epic 26** (Story 26.10) | Expand current subtask by default. |
| `UX-DR6` SmartUnlockPopover cost & anti-accidental | **Epic 26** (Story 26.10) | Cost display, fast unlock 15m, bulk confirm. |
| `UX-DR7` Fast unlock session safety | **Epic 26** (Story 26.10) | TTL 15m, expire on leave/logout, inline spinner. |
| `UX-DR8` PhoneUnlockPill state distinction | **Epic 26** (Story 26.10) | Locked/unlocked/disabled visual states + copy. |
| `UX-DR9` Undo / relock affordance | **Epic 26** (Story 26.10) | 30s single / 10s fast undo toast. |
| `UX-DR10` Accessibility | **Epic 26** (Story 26.10) | aria-label, focus trap, keyboard, contrast, motion. |
| `UX-DR11` Error states (402/403/404) | **Epic 26** (Story 26.10) | Insufficient credits, DNC, missing thread. |
| `UX-DR12` Analytics instrumentation | **Epic 26** (Story 26.10) | Mission control + phone unlock events. |
| `FR-86` Split-View Canvas & Workspace Modernization | **Epic 26** | UX refinement builds on done Story 26.5. |
| `FR-65` Enriched Contact Data | **Epic 26** | Phone unlock flow, cost display, DNC. |
| `NFR-1` Performance bounds | **Epic 26** | Progress animation, token velocity display. |
| `NFR-2` Security & Auth | **Epic 26** | DNC block, PII badge, disabled state. |
| `NFR-5` Multi-tenancy | **Epic 26** | Workspace-scoped mission data, fast unlock session. |


---

## Epic 29: SaaS Operations, Advanced Admin Governance & Analyst Workspace

**Epic goal:** Nowing nâng cấp từ single-tenant ops lên SaaS operations console: superadmin quản lý workspace/tenant, subscription tier/quota, bulk operations, audit; owner/admin/analyst có dashboard health/adoption và memory browser/research timeline.

**FRs:** FR-100 (Custom workspace roles & permissions builder), FR-101 (Workspace health & adoption analytics dashboard), FR-102 (Tenant subscription tier & quota management), FR-103 (Admin bulk operations console), FR-104 (Memory browser & research timeline for analyst).

**ARs:** AR-17 (SaaS admin operations console), AR-18 (Auditability & traceability admin bulk op).

**UX-DRs:** UX-DR-PRFAQ-5 (SaaS admin operations console), UX-DR-PRFAQ-6 (Analyst memory browser / research timeline).

**Dependencies:** Epic 1 (auth/RBAC), Epic 3 (memory schema/provenance/versioning), Epic 8 (billing/cost/wallet), Epic 25 (admin platform operations baseline), Epic 28 (retention/right-to-delete cho 29.6).

### Architectural Invariants (INV-29.1 – INV-29.4)

- **INV-29.1 (Custom Role Boundary):** Custom roles (`WorkspaceRole.is_system_role=False`) cannot grant permissions beyond the `Owner` system role ceiling. The maximum permission set for custom roles is defined as the union of all `WorkspaceRole.permissions` entries on the `Owner` system role. Custom roles cannot modify/delete system roles. `is_superuser` and platform-admin routes are not workspace-role-gated and are unreachable by custom roles (AD-9).
- **INV-29.2 (Bulk Operation Idempotency):** Mọi admin bulk op (xóa, cấp/quỷ quyền, gán tier) bắt buộc gửi kèm `Idempotency-Key` do client sinh ra; backend lưu kết quả trong `idempotency_keys` table (key, request_hash, response, expires_at) với TTL 24h; từ chối thực thi lại khi key đã tồn tại trừ khi request body khớp SHA-256 hash. Cleanup qua periodic task mỗi 6h.
- **INV-29.3 (Analyst Browser Isolation):** `MemoryBrowser` chỉ trả memory thuộc workspace mà user được gán qua `WorkspaceMembership`; query bắt buộc áp dụng `workspace_id` filter trong SQL WHERE clause (không chỉ RLS policy) + permission check (`memory_read` hoặc `analytics_read` trên `WorkspaceRole.permissions` của user) trước khi lọc theo source/confidence/time.
- **INV-29.4 (Subscription Tier Reversibility):** Thay đổi tier (upgrade/downgrade) được ghi nhận nhưng có hiệu lực tối đa 7 ngày sau (hoặc ngay nếu owner xác nhận qua `immediate=true`); downgrade gây ảnh hưởng hạ tầng (memory count > new `max_memory_count`, members > new `max_members`) được cảnh báo với checklist, rollback trong 7 ngày không mất dữ liệu nếu quota mới vẫn chứa được.

### Story 29.1: Custom Workspace Roles & Permissions Builder

As a workspace Owner,
I want to define custom roles (e.g. Analyst, Editor, Billing Viewer) with a fine-grained permissions matrix,
So that I can delegate access without granting full Owner or accidentally leaking sensitive operations.

**Acceptance Criteria:**

**Given** the Owner opens `/dashboard/[workspace_id]/settings/roles`, **When** they click "New Role", **Then** they can name the role, choose a base template (`Viewer`, `Editor`, `Analyst`, `Billing`, `Custom`), and toggle individual permissions from the allowed set on `WorkspaceRole.permissions` (ARRAY of enum strings). Permissions include `memory_read`, `memory_write`, `memory_delete`, `source_configure`, `tool_enable`, `billing_read`, `billing_manage`, `member_invite`, `member_remove`, `analytics_read`, `settings_read`, `settings_write`.

**Given** a permission toggle that conflicts with the base template (e.g. `member_remove` on an Analyst template), **When** the Owner enables it, **Then** the UI shows a warning ("This exceeds the recommended template") but allows save if the Owner confirms.

**Given** a custom role is saved, **When** the backend receives `POST /workspaces/{workspace_id}/roles`, **Then** it validates that `WorkspaceRole.is_system_role=False`, that the chosen name is unique per workspace, that no permission exceeds the Owner ceiling (INV-29.1, AD-9, AD-51), persists the role, and invalidates the workspace permission cache.

**Given** a user is assigned a custom role via `WorkspaceMembership.role_id`, **When** they call any API or load any UI, **Then** the permission resolver reads the single `WorkspaceRole` record assigned to that membership, resolves `permissions` as a set, and returns `403` for disallowed actions without leaking unauthorized resources.

**Given** migration 72 removed the `Admin` system role, **When** the role builder renders system roles, **Then** only `Owner`, `Editor`, `Viewer` are shown as system roles; `Admin` is a reserved name blocked at the DB unique constraint plus an API name-reservation check; any legacy `Admin` assignment in the UI is mapped to `Editor` + `billing_read` custom template.

**And** the role builder supports clone, archive, and `audit_events` per change (AR-18 applies to 29.1 role changes).

_FR-100 · AR-17 · AR-18 · UX-DR-PRFAQ-5 · NFR-2 · NFR-5 · INV-29.1 · AD-9 · AD-51._

### Story 29.2: Workspace Health & Adoption Analytics Dashboard

As a workspace Owner or delegated analyst,
I want a SaaS-style health dashboard showing adoption, memory growth, query volume, credit burn, and source coverage,
So that I can understand usage patterns, justify cost, and decide when to upgrade.

**Acceptance Criteria:**

**Given** the user opens `/dashboard/[workspace_id]/health`, **When** the page loads, **Then** it displays aggregate metrics: active members (daily/weekly), total memories, memory growth rate, `nowing_recall` / `nowing_remember` / `nowing_research` query volume, credits consumed, cost per turn, top sources, and source coverage gaps.

**Given** the dashboard has a time-range selector (7d/30d/90d/custom), **When** the user changes range, **Then** all charts and tables refresh in < 500ms from pre-aggregated table `workspace_health_daily` (materialized view or per-day roll-up table) keyed by `workspace_id` and `date`.

**Given** the user clicks a metric (e.g. "Top source: Reddit"), **When** the drill-down opens, **Then** it shows the underlying memory count, query count, and cost attribution for that source within the selected period, filtered by `workspace_id` in SQL WHERE and `memory_read` permission.

**Given** the workspace approaches its plan quota (memory count, credits, storage bytes) defined by `WorkspaceLimit` rows for the workspace's `plan_tier`, **When** the threshold exceeds 80%, **Then** the dashboard surfaces an upgrade CTA with the estimated tier needed, without blocking current usage.

**Given** the user has the `analytics_read` permission on their `WorkspaceRole`, **When** they access the dashboard, **Then** they see the full dashboard; members with `memory_read` but not `analytics_read` see a reduced public snapshot. (If Story 29.1 has not shipped, `Owner`/`Editor` can access the full dashboard and `analytics_read` falls back to `Owner` until 29.1 lands.)

**Given** the "source coverage gap" metric is computed, **When** the formula is applied, **Then** it counts `source_type` values that are (a) enabled in the workspace and (b) have zero `Memory` rows with `created_at` in the last 30 days, scoped to `workspace_id`.

**And** the dashboard is instrumented with analytics events and can be exported to CSV/JSON.

_FR-101 · AR-17 · UX-DR-PRFAQ-5 · NFR-1 · NFR-5 · INV-29.3._

### Story 29.3: Tenant Subscription Tier & Quota Management

As a platform superuser (`User.is_superuser=True` gated by `require_superuser()`),
I want to manage tenant workspaces by plan tier (Free / Team / Growth / Enterprise), trial status, quotas, and reversible upgrades/downgrades,
So that Nowing can operate as a multi-tenant SaaS with predictable unit economics.

**Acceptance Criteria:**

**Given** the Superadmin opens `/admin/saas/plans`, **When** the page loads, **Then** it lists all `WorkspaceLimit` plan definitions with limits: `max_members`, `max_memory_count`, `max_memory_bytes`, `max_monthly_credits`, `max_sources`, `support_level`, `price_micros`, `currency` (default `USD` for consistency with AD-8), and enabled/disabled flags. Plan definitions use `WorkspaceLimit` rows where `plan_tier` is set and `workspace_id IS NULL` (existing XOR constraint). Columns `max_monthly_credits`, `max_sources`, `support_level`, `price_micros`, `currency` are added by Story 29.3 if they do not already exist; per-workspace overrides continue to set `workspace_id` with `plan_tier IS NULL`.

**Given** a workspace is on the `Free` plan, **When** the Superadmin (or Owner via self-serve) upgrades to `Team`, **Then** the backend creates a `subscription_change` record (`id`, `workspace_id`, `from_plan`, `to_plan`, `effective_at`, `status`, `initiated_by`, `payment_method_id`, `immediate`, `reversible_until`), sets `effective_at` to now + 7 days by default (INV-29.4), and queues an email confirmation with quota delta and first charge.

**Given** the Owner requests an immediate downgrade from `Growth` to `Team`, **When** the current usage (memory count, members, credits) exceeds the new tier limits, **Then** the backend rejects with `409 Conflict` and a checklist of what must be reduced; the change can be scheduled 7 days out with a remediation email.

**Given** a subscription change is within the 7-day reversible window, **When** the Owner or Superadmin clicks "Undo tier change", **Then** the tier reverts, `Workspace.plan_tier` is restored, no data is lost, and the reversal is logged to `audit_events` with `diff_payload`.

**Given** the trial period ends, **When** the cron job runs, **Then** it converts the workspace to `Free` if no payment method exists, suspends new writes if over `Free` quota, and notifies the Owner with a grace period of 72 hours.

**Given** the Superadmin edits a plan definition, **When** the change affects active workspaces, **Then** it only applies to new workspaces or workspaces that explicitly re-select the plan; existing workspaces keep grandfathered limits with a visible "legacy plan" badge.

**And** quota enforcement hooks into memory creation, member invite, and source enable; proration credits are calculated daily against `User.credit_micros_balance` / `Workspace.credit_micros_balance` (AD-8).

_FR-102 · AR-17 · AR-18 · UX-DR-PRFAQ-5 · NFR-1 · NFR-5 · INV-29.2 · INV-29.4 · AD-8 · AD-53._

### Story 29.4: Admin Bulk Operations Console

As a platform superuser or delegated Workspace Owner,
I want a bulk operations console to query, dry-run, and execute actions across workspaces or members,
So that I can respond to abuse, compliance requests, and tenant-wide changes safely and auditably.

**Acceptance Criteria:**

**Given** the admin opens `/admin/saas/bulk-ops`, **When** they build a filter, **Then** the UI uses a structured filter builder (not free-form NLP) against an allow-list of fields and operators, and the backend returns a paginated preview with exact `COUNT(*)` from the target table. (Actions `assign_role` and `apply_tier` require Stories 29.1 and 29.3; remaining actions can ship independently.)

**Given** the admin selects an action from `BulkAction` enum (`archive_inactive_workspaces`, `rotate_api_keys`, `assign_role`, `delete_source_type_memories`, `apply_tier`, `revoke_membership`), **When** they click "Dry-run", **Then** the system simulates the action, lists affected subjects, estimates affected row count, and reports conflicts without mutating data.

**Given** the admin confirms a dry-run and provides an `Idempotency-Key` header, **When** the backend executes, **Then** it schedules an async `bulk_op_job` (fields: `id`, `actor_id`, `action`, `filter`, `status`, `affected_count`, `processed_count`, `error_count`, `started_at`, `finished_at`, `idempotency_key`), returns `202 Accepted` with `job_id`, and enforces INV-29.2 by rejecting duplicate keys unless request SHA-256 hash matches.

**Given** a bulk op is running, **When** the admin polls `GET /admin/saas/bulk-ops/{job_id}`, **Then** they see progress percent, processed count, failed rows, and a cancel button if the action is in the cancelable set.

**Given** any bulk op completes or fails, **When** the job finishes, **Then** it writes one `audit_events` row per affected subject (`actor_id`, `subject_type`, `subject_id`, `diff_payload`, `idempotency_key`) and a summary row; failed rows are written to `bulk_op_errors` (`job_id`, `subject_type`, `subject_id`, `error_message`, `retryable`) for retry.

**And** only Superadmin can execute cross-workspace actions; Workspace Owner can only execute within their own workspace and must hold `settings_write` + `member_remove`. `rotate_api_keys` is marked high-risk and requires explicit password / MFA confirmation.

_FR-103 · AR-17 · AR-18 · UX-DR-PRFAQ-5 · NFR-2 · NFR-5 · INV-29.1 · INV-29.2 · AD-9 · AD-54._

### Story 29.5: Memory Browser & Research Timeline for Analyst

As an Analyst in a workspace,
I want a memory browser that lists, filters, and explores research memories with source citation and version history,
So that I can verify facts, trace research lineage, and flag outdated or low-confidence claims.

**Acceptance Criteria:**

**Given** the Analyst opens `/dashboard/[workspace_id]/memory-browser`, **When** the page loads, **Then** it shows a paginated, sortable list of `Memory` rows scoped to the workspace, with default page size 50 and selector 25/50/100, and columns: content snippet, source type, source URL, confidence, created at, updated at, created by, version count, and flag status.

**Given** the Analyst uses the filter bar, **When** they select source type, confidence range, time range, creator, or search by keyword, **Then** the backend applies `workspace_id` filter in SQL WHERE (INV-29.3), plus indexes on `(workspace_id, source_type, confidence)`, `(workspace_id, created_at DESC)`, and `(workspace_id, user_id)` to return results in < 300ms for workspaces up to 100,000 memories.

**Given** the Analyst clicks a memory row, **When** the detail panel opens, **Then** it shows: full content, all source citations with click-to-source, version history (who changed what, when via `MemoryVersion`), linked research threads (via `Memory.research_thread_id` per AD-11), and a "Flag for review" action.

**Given** the Analyst flags a memory as outdated or incorrect, **When** they submit a note, **Then** the system creates a `memory_review_queue` entry (`id`, `memory_id`, `flag_reason`, `flagged_by`, `status`, `created_at`) with status `open`, notifies Owner/Editor, and does not auto-delete or auto-rewrite the memory. v1 phạm vi chỉ flag + notify, không có approval-edit workflow.

**Given** the Analyst has only `memory_read` permission, **When** they try to flag or edit, **Then** the UI hides the actions and the backend rejects with `403`; `memory_write` or `memory_delete` are required for destructive actions.

**Given** the Analyst toggles "Research timeline" view, **When** the view switches, **Then** memories are grouped by `ResearchThread` via `research_thread_id` (AD-11), ordered chronologically, with branch/merge markers when a memory appears in multiple `MemoryRelation` rows.

**And** the browser is reachable from the analyst workspace dashboard and is keyboard-navigable / screen-reader friendly.

_FR-104 · AR-17 · UX-DR-PRFAQ-1 · UX-DR-PRFAQ-6 · NFR-1 · NFR-2 · NFR-5 · INV-29.3 · AD-11 · AD-55._

### Story 29.6: Data Governance & Retention Policy Console

As a workspace Owner or platform superuser,
I want a governance console to define retention policy, source risk tiers, DNC list, and right-to-delete flows,
So that Nowing cloud stays compliant with scraped-source ToS and data-subject requests.

**Acceptance Criteria:**

**Given** the Owner opens `/dashboard/[workspace_id]/governance`, **When** the page loads, **Then** it shows the active retention policy (`memory_retention_days`, `memory_auto_archive_enabled`, `memory_retention_action`), source risk tier mapping, DNC list entries (workspace `WorkspaceDncRecord`), and a "Right-to-delete" request queue.

**Given** the Owner edits the retention policy, **When** they save, **Then** the backend validates the window against source risk tiers (shortest required window wins), schedules the lifecycle job, and logs the change to `audit_events`. Story 28.3 vẫn là nơi định nghĩa policy mặc định; Story 29.6 chỉ cung cấp UI console.

**Given** a source risk tier is changed from `low` to `high`, **When** the change is saved, **Then** the system pauses all active scrapes for that source type across the workspace and shows a warning requiring explicit opt-in before resuming.

**Given** the Owner receives a right-to-delete request, **When** they approve it, **Then** the system runs a dry-run listing affected `Memory` rows, versions, and relations, and only purges after explicit confirmation; bulk deletion > 100,000 rows is chunked into 1,000-row batches with progress and cancel-ability.

**Given** a DNC phone/email/tax code is added to workspace DNC (`WorkspaceDncRecord`), **When** the entry is saved, **Then** it propagates to the workspace blacklist within < 1s, suppresses future scraping/messaging for that value, and writes an `audit_events` entry.

**Given** the platform is configured to use a global DNC list (Epic 25.6, `global_dnc_records` or platform-level list), **When** a workspace entry conflicts with a global entry, **Then** the global entry wins and the workspace entry is marked `superseded_by_global`. (Deploy mode flag `GLOBAL_DNC_ENABLED` controls whether the global list is consulted.)

**Given** self-host vs cloud deployment, **When** the policy is published, **Then** it clearly states that self-host users retain responsibility for source compliance, while cloud Nowing acts as a processor with documented retention windows (tái khẳng định Story 28.3).

**And** archived rows (via `archived_at` per AD-28.3) are reversible (unarchive) within 7 days; right-to-delete after hard delete is not reversible. Bulk lifecycle actions are idempotent (INV-29.2) and auditable (AR-18).

_FR-97 · FR-104 · AR-13 · AR-17 · AR-18 · UX-DR-PRFAQ-5 · UX-DR-PRFAQ-6 · NFR-1 · NFR-2 · NFR-5 · INV-28.2 · INV-29.2 · AD-28.3._

### Epic 29 

| Requirement | Story | Notes |
|---|---|---|
| **FR-100** Custom workspace roles & permissions builder | **29.1** | Permission matrix, custom CRUD, Owner ceiling, `Admin` name reservation, `WorkspaceRole.is_system_role` guard (AD-9, AD-51). |
| **FR-101** Workspace health & adoption analytics dashboard | **29.2** | Health metrics, drill-down, quota CTA, export, `workspace_health_daily` pre-aggregation. |
| **FR-102** Tenant subscription tier & quota management | **29.3** | `WorkspaceLimit` plan directory, `subscription_change` table, trial, upgrade/downgrade, 7-day reversal, `price_micros` currency (AD-8, AD-53). |
| **FR-103** Admin bulk operations console | **29.4** | Structured filter builder, `BulkAction` enum, `bulk_op_job`/`bulk_op_errors`, `Idempotency-Key`, per-subject `audit_events` (AD-54). |
| **FR-104** Memory browser & research timeline for analyst | **29.5** | Paginated memory list, index-backed filters, `MemoryVersion`, `ResearchThread` grouping, `memory_review_queue`, default page size 50 (AD-11, AD-55). |
| **AR-17** SaaS admin operations console | **29.1–29.6** | Custom roles, health dashboard, tier, bulk ops, memory browser, governance. |
| **AR-18** Auditability & traceability admin bulk op | **29.1, 29.3–29.6** | `audit_events` cho custom role changes, tier change, bulk op, retention, DNC, right-to-delete. |
| **UX-DR-PRFAQ-5** SaaS admin operations console | **29.1–29.4, 29.6** | `/admin/saas` and `/dashboard/[workspace_id]` role/tier/quota/health/bulk/governance console. |
| **UX-DR-PRFAQ-6** Analyst memory browser / research timeline | **29.5** | UI filter memory theo thread/source/confidence/time, click-to-source, flag. |

**Story count:** 29.1–29.6 (6 stories) · **Status:** all `[backlog]` · **Dependencies:** Epic 1, Epic 3, Epic 8, Epic 25, Epic 28.


---

## Epic 30: Technical Debt

**Epic goal:** Track and retire deferred correctness, reliability, and test-coverage issues from code reviews and Winston backlog audits that do not map to a single feature epic.

### Story 30.2: Redis event bus subscribe failure state leak
*Status: done.* On subscribe timeout, remove the channel from the `subscribers` dict and add retry with exponential backoff so cross-replica delivery does not fail silently.

### Story 30.5: title_gen.py lacks timeout/retry on litellm.acompletion
*Status: done.* Add explicit `timeout` and `num_retries` to `title_gen.py` `litellm.acompletion()` calls so chat title generation cannot hang for 120s+ on slow models.

### Story 30.8: Epic 13 canonical entity cleanup
*Status: done.* Remove `app/canonical/`, `canonical_entities_routes.py`, models, tests, and migration `d33c362fa627` dropping canonical tables after verifying zero live callers.

### Story 30.9: Technical Debt Retirement & System Hardening
*Status: done.* Consolidation of micro-scope technical debt stories (30.1, 30.3, 30.4, 30.6, 30.7):
- **30.1**: Idempotency key & dedup lock for `POST /automations/{id}/run`.
- **30.3**: Storage quota reconciliation between `DocumentFile` and storage backend.
- **30.4**: Atomic `SELECT ... FOR UPDATE` merge for `PATCH /users/me/notification-preferences`.
- **30.6**: Explicit `num_retries=1` in `scripts/verify_chat_image_capability.py`.
- **30.7**: Comprehensive unit tests for `test_model()` in `model_connection_service.py`.

### Story 30.10: Frontend Navigation Performance & Layout Modernization
*Status: ready-for-dev.* Consolidates frontend technical debt and eliminates navigation delays and UI freezing when switching dashboard views:
- **Instant Navigation & Prefetch**: Refactor `Sidebar.tsx`, `SidebarButton.tsx`, `IconRail.tsx`, and `AllChatsSidebar.tsx` from raw `router.push()` buttons to polymorphic Next.js `<Link href="..." prefetch={true}>` with hover prefetch triggers and instant `:active` visual state.
- **Comprehensive Route Loading Boundaries**: Standardize `DashboardPageSkeleton.tsx` as a pure Server Component (CLS < 0.05). Provide universal root fallback `loading.tsx` in `app/dashboard/[workspace_id]/` and dedicated `loading.tsx` skeletons across all leaf routes (`health`, `usage`, `connectors`, `automations`, `artifacts`, `playbooks`, `chats`, `workspace-settings`, `user-settings`, `crm`, `leads`, `research`, `team`, `governance`) ensuring zero frozen UI transitions (< 50ms visual response).
- **Persistent Shell & Layout Stability**: Unify `MainContentPanel` and `WorkspacePanel` inside `LayoutShell.tsx` into a single persistent `<main id="main-workspace-root">` element to eliminate layout thrashing and unnecessary DOM unmount/remount cycles during view transitions.
- **Provider Decoupling & Bundle Optimization**: Decouple `Fumadocs RootProvider` from root layout to `/docs/layout.tsx`, deduplicate `useSession()` via shared atom/query, dynamic import heavy `recharts` components, and register explicit Radix UI packages in `optimizePackageImports` (`next.config.ts`).

## Epic 31: Web Builder Container Isolation, AST Security & Entitlements

*Status: backlog.* Provides enterprise multi-tenant container isolation on Dokploy, AST security policy, and plan-tier entitlements.

### Story 31.1: Dokploy Multi-Tenant Container Resource Constraints (Cgroup CPU/Memory) & Network Isolation
As a Platform Administrator,
I want deployed user web app containers to be constrained by Cgroup CPU and memory quotas and placed in isolated Docker networks,
So that no single user application can exhaust server resources or inspect other tenant containers on Dokploy.

**Acceptance Criteria:**
- **Given** a web app container deploy request on Dokploy, **When** the service starts the container, **Then** it specifies explicit `nano_cpus` and `memory_bytes` limits from workspace tier config.
- **And** the container is placed on an isolated bridge network with no ingress access to the internal Docker daemon or backend databases.

### Story 31.2: Strict CNAME DNS/Ingress Ownership Verification
As a Workspace Owner,
I want to attach custom CNAME domains to my published web apps,
So that my end-users see my branded domain with validated SSL certificates.

**Acceptance Criteria:**
- **Given** a user inputs a custom CNAME, **When** DNS verification runs, **Then** the backend checks TXT ownership token before configuring Traefik/Caddy routes.
- **And** requests to unverified domains are rejected with HTTP 400.

### Story 31.3: AST Static-Eval Policy for Dynamic JSX Expression Matching in Mark Tool
As a Frontend Developer using Web Builder,
I want the Mark Tool to match elements whose className uses dynamic template literals or utility expressions,
So that I can highlight and mutate components using modern CSS-in-JS or clsx patterns.

**Acceptance Criteria:**
- **Given** a JSX AST with dynamic class expressions, **When** the mark tool evaluates elements, **Then** it applies a safe static-eval policy to resolve static string concatenations.

### Story 31.4: Entitlement-driven Presentation Studio Format Selection from Chat Entry Points
As a Presentation Studio User,
I want my chat slash/chip commands to select PPTX or Marp format based on plan entitlements,
So that higher-tier workspaces get native PowerPoint export while free workspaces receive Markdown slides.

**Acceptance Criteria:**
- **Given** a user triggers presentation generation via chat mode, **When** the workspace plan is resolved, **Then** the input schema auto-selects PPTX or Marp according to the workspace tier entitlement.


## Epic 32: Browser Operator Runtime, Interactive Takeover & CDP Lifecycle

*Status: backlog.* Provides live human takeover, session token validation, and robust CDP lifecycle hooks for browser automation.

### Story 32.1: HumanLiveTakeoverPopover UI with Countdown Timer and Abort Scheduler
As an Analyst monitoring an automated browser crawl,
I want an interactive takeover popover with a 15-minute countdown timer,
So that I can intervene manually when a site presents complex interactive challenges.

**Acceptance Criteria:**
- **Given** an active browser operator session hits a manual roadblock, **When** takeover is requested, **Then** the UI shows a live 15:00 countdown timer.
- **And** if no human interaction occurs within 15 minutes, the session transitions to `aborted_timeout` and releases resources.

### Story 32.2: Chrome Extension chrome.debugger.onDetach Recovery & Reconnection
As a Browser Automation Engineer,
I want the extension controller to detect onDetach events cleanly,
So that user closure of DevTools does not orphan backend task threads or leak WebSocket handles.

**Acceptance Criteria:**
- **Given** a user manually closes DevTools or navigates away, **When** `chrome.debugger.onDetach` fires, **Then** the backend marks the active step cancelled and cleans up the CDP socket.

### Story 32.3: Cryptographic CDP Session Token Lifecycle & Audited Command Log
As a Security Auditor,
I want all browser operator CDP commands authenticated via cryptographic session tokens and persisted to an audit log,
So that automation runs can be traced for security compliance.

**Acceptance Criteria:**
- **Given** an incoming CDP command from an external agent, **When** verified against the session secret, **Then** the execution metadata is logged to `browser_operator_audit_events`.


## Epic 33: Enterprise Cryptographic PII Vault & Global Right-to-be-Forgotten

*Status: backlog.* Enterprise cryptographic key rotation, GDPR/Decree 13 superadmin purge, and transactional credit safety.

### Story 33.1: Automated Zero-Downtime SECRET_KEY Rotation with Dual-Key Fallback
As an Enterprise Security Officer,
I want to rotate the PII vault's `SECRET_KEY` without downtime,
So that compromised or aging encryption keys can be updated seamlessly.

**Acceptance Criteria:**
- **Given** a new primary encryption key, **When** reading existing `VerifiedContact` records, **Then** the vault falls back to the secondary key to decrypt and re-encrypts using the new primary key.

### Story 33.2: Superadmin Cross-Workspace Global Right-to-be-Forgotten (DNC) Purge Engine
As a Compliance Administrator,
I want a unified API to purge an individual's phone/email across all workspaces simultaneously,
So that Decree 13 and GDPR deletion requests are fully honored enterprise-wide.

**Acceptance Criteria:**
- **Given** a verified opt-out request, **When** executed by Superadmin, **Then** all `VerifiedContact`, `Lead`, and `SocialPost` records containing the phone/email hash across all workspaces are purged and refunded.

### Story 33.3: Two-Phase Transactional Credit Locking for Phone Waterfall Provider
As a Finance Manager,
I want credit reservation and deduction for phone waterfall resolution executed in a strict two-phase commit,
So that failed provider invocations or network interruptions never leak credits.

**Acceptance Criteria:**
- **Given** a phone waterfall lookup, **When** provider resolution fails, **Then** the locked balance is released atomically without calling Celery refund tasks.


## Epic 34: Bi-Directional CRM Synchronization & Unified Channel Operations

*Status: backlog.* Enterprise two-way CRM deal pipelines, Telegram Userbot web administration, and dedicated CRM frontend tabs.

### Story 34.1: Bi-Directional Deal Stage & Activity Synchronization for HubSpot/Salesforce
As a Sales Representative,
I want leads discovered in Nowing to sync bi-directionally with HubSpot and Salesforce deal pipelines,
So that stage updates in the external CRM reflect back into Nowing and vice versa.

**Acceptance Criteria:**
- **Given** a deal stage change in HubSpot/Salesforce, **When** webhook arrives, **Then** Nowing updates the corresponding `Lead.status` and logs an activity timeline entry.

### Story 34.2: Web Admin Management Endpoints for Telegram Userbots & Monitored Channels
As a Workspace Admin,
I want a web management console for Telegram userbot sessions, channel lists, and ingest filters,
So that I do not need terminal CLI commands to manage Telegram monitored channels.

**Acceptance Criteria:**
- **Given** the user navigates to `/dashboard/[workspace_id]/channels/telegram`, **When** requesting channel status, **Then** the frontend loads all active userbot sessions and allows toggling channel monitoring.

### Story 34.3: Dedicated CRM Deal Pipeline & Customer Activity Timeline UI Tabs
As a Sales Lead,
I want dedicated CRM Pipeline and Activity Timeline tabs in the web workspace,
So that I can manage sales pipelines directly within Nowing.

**Acceptance Criteria:**
- **Given** the workspace has CRM enabled, **When** navigating to the CRM section, **Then** a Kanban deal board and unified chronological interaction timeline are rendered.


## Epic 35: High-Scale Ingestion, Stream Resilience & Algorithmic Deduplication

*Status: backlog.* High-throughput stream recovery, sub-quadratic entity deduplication, and per-scraper ingest observability.

### Story 35.1: Redis Consumer Group Pending Message Auto-Claim (XAUTOCLAIM) & DLQ Replay
As a Data Infrastructure Engineer,
I want consumer groups on `stream:social:raw_posts` to automatically reclaim pending messages from dead worker processes,
So that worker crashes during high-volume ingress do not leave messages stuck in PEL.

**Acceptance Criteria:**
- **Given** messages stuck in PEL longer than `min_idle_time`, **When** the stream worker runs, **Then** `XAUTOCLAIM` reassigns them to active workers before reading new messages.

### Story 35.2: O(n log n) Spatial/Windowed Deduplication for Mass Entity Datasets
As a Data Pipeline Engineer,
I want cross-source deduplication of job and real estate postings to use windowed title/location sorting,
So that company groupings with thousands of items do not suffer O(n²) performance degradation.

**Acceptance Criteria:**
- **Given** a cluster of 5,000+ postings for a single enterprise, **When** deduplication runs, **Then** pairwise comparisons are bounded to sliding date/title windows in O(n log n) time.

### Story 35.3: Per-Platform Scraper Failure Metrics & SSE Streaming Idle Heartbeat Guards
As a System Reliability Engineer,
I want per-scraper ingest failure counters and SSE stream idle heartbeat guards,
So that scraper failures are surfaced immediately on Prometheus and idle client connections do not hang.

**Acceptance Criteria:**
- **Given** an ingest failure from any platform scraper, **When** error occurs, **Then** `record_scraper_ingest_failure(platform, reason)` increments.
- **And** long-running SSE connections emit keep-alive comments every 15 seconds.


## Epic 36: Medirus Unified Connection Contract (Nowing-side)

*Status: backlog.* Governed by `ARCHITECTURE-SPINE.md` (AD-1..10, AD-SOC-1..11) and `spec-medirus-connection/SPEC.md` (CAP-1..6). Cross-repo: các yêu cầu phía Medirus được đặc tả trong `_bmad-output/planning-artifacts/MEDIRUS-REQUIREMENTS-2026-09-13.md` (nằm ngoài phạm vi epic này).

> **Boundary:** Epic này chỉ chứa connection contract phía Nowing — MCP client, dispatch mapper, stream consumer, error mapping. Các story có trạng thái `blocked-by-external` (17.1 Lazada, 17.5 TikTok Shop và các `SocialMonitoredTarget` thuộc VN-domain) KHÔNG thuộc epic này; các story này sẽ được unblock khi Epic 36 và phần việc phía Medirus hoàn tất.

### Story Execution & Dependency Matrix

| Story | Scope | Dependencies / Blockers | Phase |
| --- | --- | --- | --- |
| 36.1 | `x_crawl_post` fallback + graceful unsupported | None (local) | Phase 1 — immediate |
| 36.2 | Loop-scoped MCP client cache | None (local) | Phase 1 — immediate |
| 36.3 | Centralized `XACT_*` error map | None (local) | Phase 1 — immediate |
| 36.4 | Single-writer stream cleanup | **Blocked by REQ-X2** (Medirus stream hook); feature flag | Phase 2 — external |
| 36.5 | Stream consumer schema contract + DLQ | Depends on 36.4 + REQ-X2 | Phase 2 — external |
| 36.6 | Canonical action matrix + legacy tool deprecation | **Blocked by REQ-X1 + REQ-X3**; feature flag | Phase 2 — external |

> **Deploy order (hard):** Phase-2 stories MUST NOT deploy before the matching Medirus REQ ships and `health_probe_medirus` verifies it. All Phase-2 dispatch paths sit behind feature flags (`MEDIRUS_USE_UNIFIED_DISPATCH`, `MEDIRUS_STREAM_SINGLE_WRITER_ENABLED`) for rollback without redeploy. Phase-1 stories are safe to ship independently.

### Story 36.1: Wire `x_crawl_post` Fallback & Graceful Unsupported Marking (P0 — unblock VN targets now)

As a Backend Engineer,
I want the Medirus adapter to fall back to `x_crawl_post` when `x_scrape` is unavailable and to mark unserveable targets unsupported,
So that VN-domain monitored targets return post-detail data instead of failing silently with XACT_404 (tool_not_found).

**Acceptance Criteria:**
- **Given** `fetch_posts_for_target` invokes a tool that fails with `XACT_404` (tool_not_found), **When** the adapter catches the error, **Then** it invokes `fallback_crawl_post(target)` and retries once via `x_crawl_post`.
- **And** the `x_crawl_post` fallback arguments MUST include `platform` (mapped from `target.platform`) and `url`.
- **And** when `target` has no valid `http(s)` `target_url`/`target_id`, **Then** `fallback_crawl_post` does not raise — the target is marked `unsupported` (`status='unsupported'`, `is_active=False`, committed) so the scheduler stops dispatching it.
- **And** when `x_crawl_post` also fails (timeout, `XACT_4001`, `XACT_5000`), the failure routes through the centralized error map (Story 36.3) — transient errors pause/retry, permanent errors mark `unsupported` after a retry threshold rather than on the first hiccup.

### Story 36.2: Loop-Scoped `MedirusMcpClient` Connection Cache

As a Backend Engineer,
I want the MCP client bound to the running asyncio loop with re-initialization on loop change and serialized calls,
So that consecutive Celery tasks on the same worker reuse a live session without crashing or leaking.

**Acceptance Criteria:**
- **Given** `run_async_celery_task` creates a `new_event_loop()` per task and closes it, **When** two ingest tasks run on the same worker, **Then** each gets a working `MedirusMcpClient` session.
- **And** the client keys its session cache by `asyncio.get_running_loop()` and calls `session.initialize()` whenever the current loop differs from the cached loop or is closed; failed initialize evicts the cache entry rather than leaving a half-initialized client.
- **And** the cache is a `weakref.WeakKeyDictionary` keyed on the loop so dead loops and their clients are garbage-collected — no unbounded retention across thousands of tasks.
- **And** `call_tool` is serialized through a lock so concurrent coroutines on one loop cannot interleave streamable-http frames.
- **And** `accountId` and `proxyUrl` are passed per call via request arguments for multi-tenancy and are never stored on the session.

### Story 36.3: Centralized `XACT_*` → Task-Behavior Error Map

As a Backend Engineer,
I want a single mapping from Medirus error codes to task behavior, with the adapter returning a behavior enum and the Celery layer executing it,
So that every caller handles rate-limit, hibernation, and fatal errors identically.

**Acceptance Criteria:**
- **Given** the adapter raises `MedirusMcpError` with a `code`, **When** the ingest task handles it, **Then** behavior is dispatched via one centralized map: `XACT_4291` → `retry(countdown=clamp(retry_after, 5..3600), max_retries=5)`; `ACCOUNT_HIBERNATION`/`PROXY_EXHAUSTED`/`XACT_5030` → pause target (set `last_scraped_at` into the future by `retry_after` or a default cooldown); `XACT_4010` → halt target; `XACT_5000` → retry up to 3 times then DLQ + halt; `XACT_4001` → log `suggestedAction` and pause.
- **And** the adapter returns a `TaskBehavior` enum + metadata (never calls `task.retry` itself) so non-Celery callers (API routes, CLI, health probes) are not coupled to Celery primitives.
- **And** an unmapped `code` or `code=None` falls through to a default `raise`/`pause` rather than a `KeyError`.
- **And** `XACT_5000` exhausting retries writes to `stream:social:failed` and halts the target rather than crash-looping every interval.

### Story 36.4: Single-Writer Stream — Stop Nowing Publishing to `stream:social:raw_posts`

As a Backend Engineer,
I want Nowing to consume `stream:social:raw_posts` only and never publish raw posts into it,
So that Medirus is the sole writer and the stream carries one canonical event schema.

**Acceptance Criteria:**
- **Given** `REDIS_STREAM_ENABLED` and the Medirus stream hook (REQ-X2) is live, **When** Nowing ingests, **Then** it consumes exclusively via a consumer group and never executes `XADD` against `stream:social:raw_posts`.
- **And** `adapter_v2.ingest_raw_post_to_stream` is removed from the external stream path; if Nowing needs an internal ingest channel it uses a distinct name (e.g. `stream:social:internal_raw_posts`).
- **And** the cutover is gated by feature flag `MEDIRUS_STREAM_SINGLE_WRITER_ENABLED`; while the flag is off the legacy dual-write path still runs so no data is lost during the transition.
- **And** the story MUST NOT deploy until REQ-X2 is deployed and `health_probe_medirus` confirms Medirus emits events for the target platforms — otherwise VN/non-social ingestion blacks out.

### Story 36.5: Stream Consumer Schema Contract & DLQ Routing

As a Data Pipeline Engineer,
I want the stream consumer to validate the thin-event schema and route violations to a dead-letter queue with an explicit reason,
So that malformed or context-less events never drop silently or wedge the pending-entries list.

**Acceptance Criteria:**
- **Given** an incoming thin event missing `workspace_id` or `content_snippet`, **When** the consumer parses the payload, **Then** it logs the schema-violation reason, routes the message to dead-letter queue `stream:social:failed`, and `XACK`s the original message so it does not sit in the PEL.
- **And** `SocialPostEvent` accepts `content_snippet` as an alias for `content` (`validation_alias=AliasChoices('content','content_snippet')`) so the field Medirus emits is not silently discarded.
- **And** an event with `schema_version` above the supported max routes to DLQ with `UNSUPPORTED_SCHEMA_VERSION`; a payload that fails JSON serialization on the DLQ path falls back to `repr()` and still `XACK`s.
- **And** a valid event produces a `social_post` with correct `workspace_id` and content for entity extraction (lead creation + `UNIQUE(workspace_id, platform, external_post_id)` dedup is owned by Epic 21/17 pipeline, out of scope here).
- **And** the consumer exposes a lag probe (`XINFO GROUPS` /`XPENDING`) on `stream:social:raw_posts`; when consumer lag crosses a threshold it logs/alerts so ingestion stoppage is not silent while the stream approaches `MAXLEN` truncation.

### Story 36.6: Canonical Action Matrix & Legacy Tool Deprecation

As a Backend Engineer,
I want target dispatch and validation driven by the Medirus canonical action catalog instead of a hard-coded `PLATFORM_TOOL_MAP`,
So that action-name or argument changes on Medirus never require editing Nowing code.

**Acceptance Criteria:**
- **Given** `x_actions_list` returns canonical `ActionDescriptor[]` for all platforms, **When** `UniversalScrapeTargetMapper` or a `SocialMonitoredTarget` resolves, **Then** the dispatch `action` and payload `args` are derived from the descriptor's canonical `action`/`requiredArgs` and dispatched via `x_scrape` — not from hard-coded tool/action mappings.
- **And** dispatch arguments are packaged as `x_scrape` nested form `{platform, action, args, context:{targetId, workspaceId}, accountId?, proxyUrl?}` — never flat top-level fields.
- **And** the catalog is cached with a TTL; on refresh failure or an empty/partial catalog it serves the stale cache or a validated static fallback matrix rather than failing all mappings.
- **And** `SocialMonitoredTarget` creation/update validates `platform`+`action` against the matrix (falling back to the static matrix when Medirus is down) and rejects unsupported combinations with a `422` error.
- **And** legacy per-platform tools migrate to `x_scrape` only behind feature flag `MEDIRUS_USE_UNIFIED_DISPATCH` and only for platforms whose descriptor + stream routing are confirmed live — so working Facebook/Twitter monitoring does not regress.

> **Cross-repo note:** `SocialMonitoredTarget.platform` values must equal Medirus canonical platform keys; the shared matrix (REQ-X4) is the single source both sides validate against.


## Epic 37: Nowing Revenue Engine — Unified Outbound Workstation

*Status: in-progress.* Governed by `sprint-change-proposal-2026-09-17-phase-next-ai-sdr-impact-gap-analysis.md`, Market Research Deep-Recon (`market-dinh-gia-dung-luong-thi-truong-b2b-outbo-2026-09-17`), and Architectural Review (AD-115 to AD-121).

> **Strategic Scope:** Tận dụng 100% nền tảng hạ tầng sẵn có (Epics 21, 22, 24, 26, 27, 34) để hoàn thiện 7 mắt xích cuối cùng (Last-Mile Gaps), biến Nowing thành cỗ máy tạo doanh thu tự hành (Autonomous Revenue Engine) chuẩn hóa cho thị trường B2B Việt Nam & Đông Nam Á.

### Architectural Invariants (AD-115 – AD-121)
- **AD-115 (Aho-Corasick Pre-Filtering & Signal Budget Cap):** Telegram purchase intent stream matching runs an in-memory compiled Aho-Corasick keyword trie ($O(n)$) before regex execution. Workspace background scans capped at 100 scans/day with automatic pause below 50 credits.
- **AD-116 (Deterministic Zero-Latency Honorific Engine):** Age and title hierarchy mapping runs on deterministic rules (0ms latency, $0 token cost) without LLM calls. Foreign names default to English business tone; unresolvable contacts safely fallback to `Quý anh/chị` or `Quý đối tác`.
- **AD-117 (Calendar Slot Soft-Lock & Strict Timezone Separation):** Meeting slots proposed by the auto-reply agent are soft-locked in Redis (`lock:calendar_slot:{user_id}:{slot}`) with a 15-minute TTL to prevent concurrent double-booking. Backend stores ISO 8601 UTC; localized ICT (UTC+7) formatting applied only in rendered templates.
- **AD-118 (Semantic Selector & Human-in-the-Loop Zalo Co-pilot):** Extension injects via semantic attributes (`div[contenteditable="true"]`, `div[role="textbox"]`), avoiding obfuscated CSS classes. Message insertion uses standard `InputEvent`/`insertText`; user clicks Send manually (Zero Ban Penalty).
- **AD-119 (Single Multi-Tenant SSR Pitch Engine — NO per-lead Dokploy containers):** Interactive mini-pitch portals are served via a unified Next.js SSR route (`/pitch/[workspace_slug]/[lead_id]`) reading metadata from Postgres/Redis with Cloudflare edge caching. Dokploy container-per-lead deployment is strictly prohibited.
- **AD-120 (Beacon Debounce & 30-Minute Alert Cooldown):** Pitch view beacon triggers Telegram bot push alerts at most once per 30 minutes per lead ID via Redis lock. Crawler user-agents and sessions $< 3$s are filtered as preview pings; subsequent interactions update CRM timeline silently.
- **AD-121 (Objective Technical Refund SLA & 15% Circuit Breaker):** Phone unlock auto-refunds are triggered strictly by telco/Zalo programmatic error codes (`ZALO_USER_NOT_FOUND`, `TELCO_NUMBER_UNALLOCATED`), not manual user claims. Kế thừa AD-110: auto-refund volume is capped at 15% of monthly unlocked leads.

---

### Story 37.1: Proactive Intent Signal Radar (Background Ingestion & Telegram Stream Matcher)

As a Growth / RevOps Engineer,
I want a background daemon and stream listener that proactively scans hiring spikes, newly registered tax codes, and Telegram buy-requests,
So that buying-intent leads are captured into the workspace matrix without requiring manual query triggers.

**Acceptance Criteria:**
- **Given** `SignalDetectionService` (`app/lead_intelligence/signals/service.py`), **When** Celery Beat task `scan_high_intent_companies_periodic` executes every 6 hours, **Then** it scans hiring surges ($\ge 3$ new job postings in 7 days across TopCV/VietnamWorks) and newly incorporated tax codes from `masothue.com`/`dangkykinhdoanh.gov.vn`, persisting `SignalEvent` records with `intent_score >= 0.75`.
- **Given** Redis stream `stream:telegram:raw_events` (Epic 22), **When** incoming messages pass the Aho-Corasick pre-filter and match purchase intent patterns ("cần tìm nhà cung cấp", "báo giá", "tìm agency", "thuê ngoài"), **Then** the listener extracts contact details and creates an enriched `Lead` assigned round-robin to active workspace sales reps via `LeadAssignmentService`.
- **Given** a Telegram intent message containing NO extractable phone or email, **When** processed, **Then** the system creates an Unqualified Signal Lead with `status='pending_enrichment'` and does NOT deduct workspace credits.
- **And** background scanning enforces AD-115 budget caps: maximum 100 scans per workspace per day, pausing automatically if credit balance falls below 50 credits.

### Story 37.2: Vietnam Cultural Honorific & Relationship Tone Engine

As a B2B Sales Representative,
I want the sequencer and auto-reply agent to dynamically select native Vietnamese honorific pronouns (Anh/Chị/Em/Quý đối tác) based on prospect seniority and estimated age,
So that cold outreach and automated replies sound respectful, professional, and indistinguishable from an experienced local sales rep.

**Acceptance Criteria:**
- **Given** an enriched prospect profile with title, birth year (from CCCD/MST), or education graduation year, **When** `VietnamHonorificResolver` evaluates the contact using AD-116 deterministic rules, **Then** it calculates age differential relative to the sender and resolves the address tuple (`Anh - Em`, `Chị - Em`, `Quý đối tác - Chúng tôi`).
- **And** the resolved honorific tuple is injected into the LLM context of `app/services/sequencer/services/executor.py` and `app/services/sequencer/inbound.py` under the `{salutation}` token.
- **And** if the prospect is identified as a foreign national or international domain, the engine defaults to standard English business honorifics (`Dear Mr./Ms. [Lastname]`).
- **And** if age or gender is ambiguous, the engine safely defaults to neutral professional business phrasing (`Quý anh/chị` or `Quý đối tác`).
- **And** outbound sequence execution is curfews-enforced: message dispatch strictly halts between 21:00 and 08:00 ICT in compliance with Decree 91/2020/NĐ-CP.

### Story 37.3: Smart Meeting Booking Engine for Auto-Reply (Google & Lark Calendar)

As an Account Executive,
I want the two-way AI auto-reply agent to extract my calendar availability and propose concrete meeting slots when a prospect shows interest,
So that meetings are booked automatically into my calendar without back-and-forth scheduling ping-pong.

**Acceptance Criteria:**
- **Given** connected Google Calendar or Lark Calendar OAuth credentials in Workspace Settings, **When** `app/services/sequencer/inbound.py` detects positive meeting intent, **Then** `CalendarAvailabilityService` queries free/busy slots across 5 upcoming business days, restricted to working hours (09:00–12:00, 13:30–17:30 ICT, Monday–Friday) with a 15-minute buffer before/after existing events.
- **And** proposed meeting slots are soft-locked in Redis with a 15-minute TTL per AD-117 to prevent double-booking across concurrent prospect conversations.
- **And** the AI auto-reply proposes exactly 2-3 specific time options formatted in ICT ("14:00 Thứ Ba" hoặc "10:00 Thứ Năm").
- **And** upon prospect confirmation, the agent creates the calendar event with Google Meet or Lark Video link, sends calendar invites to both parties, releases the Redis soft lock, and updates `Lead.status` to `meeting_scheduled` in the CRM pipeline.
- **And** if the prospect rejects proposed slots across 2 negotiation turns, the agent provides a direct calendar booking link and appends a `human_takeover_needed` tag.

### Story 37.4: Zalo Desktop/Web Co-pilot Overlay in Nowing Lead Clipper

As a Sales Rep using Zalo on browser or desktop,
I want the Nowing Lead Clipper extension to detect open Zalo chats and provide a 1-click contextual prompt drawer,
So that I can execute personalized outbound touches with human-in-the-loop control without risking account bans.

**Acceptance Criteria:**
- **Given** the Nowing Lead Clipper Chrome extension is active, **When** the user opens `chat.zalo.me` with an unlocked prospect phone number, **Then** a floating action pill (36px) appears at the right edge, expanding on click into a 320px contextual flyout drawer.
- **And** the overlay fetches company context, recent intent signals, and recommended pitch scripts generated by Nowing.
- **And** clicking `Chèn tin nhắn` populates Zalo's active textbox via semantic selector (`div[contenteditable="true"]`, `div[role="textbox"]`) using standard `InputEvent` without background automated sending, ensuring zero account ban penalty per AD-118.
- **And** if the prospect phone number exists in the DNC Blacklist (Decree 91/2020/NĐ-CP), the extension displays a red warning banner and disables message insertion.
- **And** if the Zalo input already contains draft text, the extension prompts confirmation before overwriting or appends below.

### Story 37.5: Sequencer-to-Artifact Integration (1-Click Mini-Pitch Portal Generator)

As an Outbound Campaign Manager,
I want the sequencer to automatically trigger the Web Builder (Epic 27.1) to generate personalized 1-click interactive mini-pitch portals for target prospects,
So that our outreach emails and messages feature a tailored, branded interactive value proposition.

**Acceptance Criteria:**
- **Given** a cadence step configured with action `generate_pitch_portal`, **When** the sequence scheduler executes for a prospect company, **Then** it generates metadata rendered via unified multi-tenant SSR route `pitch.nowing.ai/[workspace_slug]/[lead_id]` per AD-119, with edge caching guaranteeing TTFB $< 100$ms.
- **And** the mini-pitch portal features prospect branding (logo, company name, industry benchmarks), a 30-second executive summary, an interactive ROI calculator, and an inline meeting booking CTA.
- **And** all dynamic prospect fields are sanitized against Stored XSS attacks (DOMPurify/HTML escaping).
- **And** the portal footer includes a verified "Yêu cầu xóa thông tin của tôi / Opt-out" link compliant with Decree 13/2023/NĐ-CP.
- **And** the generated unique URL is injected into template variable `{{pitch_portal_url}}` for inclusion in outreach copy.

### Story 37.6: Realtime Prospect Engagement Tracker & Telegram Alert Bot Ping

As a Sales Representative,
I want real-time notifications sent to my Telegram bot whenever a prospect opens their personalized mini-pitch portal or presentation slides,
So that I can follow up at the exact moment of peak buyer engagement.

**Acceptance Criteria:**
- **Given** an interactive pitch portal (`pitch.nowing.ai`), **When** a prospect accesses the link, **Then** a lightweight, cookieless beacon (`navigator.sendBeacon`) records dwell time, sections viewed, and device type.
- **And** per AD-120, a Redis cooldown lock (`lock:pitch_beacon:{lead_id}`) limits Telegram push alerts to at most 1 alert per 30 minutes; subsequent dwell time updates record silently to `LeadActivityTimeline`.
- **And** crawler user-agents (e.g. `facebookexternalhit`, `ZaloPC-crawler`) and sessions with dwell time $< 3$s are filtered out as preview pings.
- **And** eligible views trigger an instant Telegram alert to the assigned sales rep with dwell time, section read, and 1-click Zalo chat deep-link.

### Story 37.7: Hybrid Pricing Packaging UI & Auto-Refund Guarantee SLA

As a Platform Administrator and Customer,
I want the web dashboard to display transparent hybrid pricing tiers (Starter, Professional, Business) with instant VietQR checkout and an automated refund guarantee for invalid contacts,
So that pricing matches local willingness-to-pay and eliminates buyer hesitation.

**Acceptance Criteria:**
- **Given** `/dashboard/[workspace_id]/buy-tokens`, **When** the page renders, **Then** it presents the 3 standard hybrid packages: Starter (990.000đ/tháng, 1.000 credits), Professional (2.490.000đ/tháng, 3.500 credits, 3 seats, highlighted), and Business (5.990.000đ/tháng, 10.000 credits, unlimited seats) with an interactive credit calculator slider.
- **And** selecting a tier opens a dynamic VietQR payment modal with a 10-minute countdown timer, credited automatically within 5 seconds of Napas bank transfer webhook receipt.
- **And** per AD-121, if an unlocked phone number programmatically returns `ZALO_USER_NOT_FOUND` or `TELCO_NUMBER_UNALLOCATED`, the 10 credits deducted are refunded immediately with an audited ledger entry `credit_refund_invalid_contact`.
- **And** the refund circuit breaker enforces a monthly cap of 15% of total unlocked leads per workspace (AD-110); requests exceeding this threshold route to the manual Admin Desk.


## Epic 38: Autonomous Voice AI SDR & Telephony Workstation

*Status: in-progress.* Governed by `_bmad-output/planning-artifacts/research/technical-market-deep-recon-epic-38-voice-ai-sdr.md` and Architectural Decisions (AD-122 to AD-129).

> **Strategic Scope:** Xây dựng trạm thoại AI tự hành đa kênh (Autonomous Voice SDR) chuẩn pháp lý viễn thông Việt Nam theo Nghị định 91/2020/NĐ-CP và Nghị định 13/2023/NĐ-CP. Đạt độ trễ hội thoại thời gian thực sub-800ms perceived latency qua LiveKit SIP Gateway, Kamailio SBC, Silero VAD v5, Streaming STT/TTS và Local Filler Audio.

### Architectural Invariants (AD-122 – AD-129)
- **AD-122 (Kamailio SBC & LiveKit SIP Gateway Bridge):** Kết nối SIP Trunk viễn thông nội địa (Viettel/VNPT/FPT/CMC) theo chuẩn G.711a 8kHz, chuyển đổi sang WebRTC Audio Track (Opus 48kHz) tại LiveKit SIP Gateway với độ trễ nội bộ $P99 < 3$ms.
- **AD-123 (Sub-800ms Perceived Latency & Local Filler Audio):** Chèn câu đệm cục bộ ("Dạ vâng anh...", "Dạ để em kiểm tra...") trong vòng 80ms ngay khi VAD dứt câu nếu LLM chưa trả token đầu, đưa độ trễ nhận thức của người nghe về 300ms - 550ms.
- **AD-124 (Multi-tier Barge-in & Anti-Echo Lockout):** Áp dụng 400ms lockout khi bot bắt đầu nói để triệt tiêu echo; giảm âm lượng bot -14dB (Audio Ducking) và dùng KWS cục bộ lọc từ đệm (< 280ms: "ừ", "dạ") trước khi gửi SIP Silence Packet cắt lời.
- **AD-125 (Strict Compliance & DNC 5656 Filtering):** Kiểm tra danh sách DNC Quốc gia (5656) trước khi quay số; chỉ gọi trong khung giờ 09:00–11:30 và 13:30–17:00 ICT (Thứ 2 - Thứ 6); tự động ngắt và blacklist khi khách nói "đừng gọi nữa" hoặc nhấn phím 0/9.
- **AD-126 (AMD & Dead-air Watchdog Protection):** Nhận diện tiếng chuông tổng đài / hộp thư thoại và cúp máy trước 4s; nếu khách nhấc máy nhưng im lặng quá 6s tự động cúp máy trước 8s; trần cuộc gọi tối đa 180s.
- **AD-127 (Day-1 DID & Multi-tenant Brandname BYO-SIP):** Cấp đầu số cố định DID (024/028-7xxx) để gọi ngay trong ngày; hỗ trợ workspace cấu hình SIP credentials riêng mã hóa AES-256-GCM và gửi hồ sơ đăng ký Voice Brandname chính danh qua aggregator API.
- **AD-128 (Speed-to-Lead & Post-Call Omnichannel Handoff):** Tự động kích hoạt cuộc gọi trong vòng 5 phút sau khi prospect xem Mini-Pitch Portal > 45s (Story 37.6); sau khi cúp máy tự động gửi tóm tắt qua Zalo ZNS / Zalo Co-pilot (Story 37.4) và đồng bộ CRM.
- **AD-129 (Realtime Voice Metering & 15% Hang-up Protection):** Trừ credit theo block 6s + 1s (tỷ lệ 2.500đ/phút = 2.5 credits/phút); miễn phí cước cho cuộc gọi dập máy dưới 10s (tối đa 15% số cuộc/campaign); LLM tự động chấm QA Scorecard 1-100 sau cuộc gọi.

---

### Story 38.1: LiveKit SIP Gateway & Kamailio Media Infrastructure

As a System Architect,
I want to deploy Kamailio SBC and LiveKit SIP Gateway bridging Vietnamese telco SIP trunks to WebRTC SFU,
So that telephony audio streams convert to real-time WebRTC audio tracks with sub-5ms internal transport latency.

**Acceptance Criteria:**
- **Given** SIP Trunking UDP from VN Telco (Viettel/VNPT/FPT/CMC) with G.711 A-law (PCMA 8kHz), **When** incoming/outgoing call is initiated, **Then** Kamailio SBC verifies anti-fraud and relays SIP signaling to LiveKit SIP Gateway.
- **And** LiveKit SIP Gateway automatically creates a LiveKit Room `call_<session_uuid>` upon receiving SIP `INVITE`.
- **And** bidirectional codec transcoding between G.711a 8kHz and WebRTC Opus 48kHz executes with no audible distortion.
- **And** internal routing latency between SBC, SIP Gateway, and Media Server SFU measures $P99 < 3$ms.

### Story 38.2: Voice Agent Worker Runtime với Silero VAD & Micro-clause Streaming

As a Backend Engineer,
I want an Asyncio Python Voice Agent Worker connected to LiveKit rooms executing streaming STT, LLM, and TTS with local filler audio injection,
So that conversational voice round-trip latency stays below 800ms perceived latency.

**Acceptance Criteria:**
- **Given** an active LiveKit room, **When** Voice Agent Worker joins as participant, **Then** it reads/writes audio tracks via `livekit-agents` SDK.
- **And** Silero VAD v5 running on ONNX C++ Runtime processes 30ms audio frames with speech start/stop detection within 180ms - 220ms.
- **And** WebSocket audio streaming to FPT.AI / Deepgram STT yields partial transcripts with final sentence emitted within 40ms of VAD endpoint.
- **And** Micro-clause Token Accumulator forwards LLM tokens to Cartesia Sonic / Vbee TTS on first punctuation or 3–5 tokens.
- **And** Local Filler Audio ("Dạ vâng anh...", "Dạ em hiểu...") injects within 80ms of silence if LLM first token is not yet ready per AD-123.

### Story 38.3: Anti-False-Interruption & Multi-tier Barge-in Engine (Ducking + KWS)

As a Call Participant,
I want natural conversation interruption where the bot smoothly ducks volume on customer speech and ignores short backchannels,
So that speech flows smoothly without awkward cutoffs from background traffic noise or coughing.

**Acceptance Criteria:**
- **Given** bot audio output, **When** the first 400ms plays, **Then** Barge-in Lockout Guard suppresses VAD triggers to prevent acoustic echo cancellation leaks.
- **And** when speech probability $P \ge 0.88$ is detected during bot playback, the bot volume ducks by -14dB rather than halting abruptly.
- **And** local Keyword Spotting (KWS) evaluates utterances $< 280$ms: short backchannels ("ừ", "dạ", "vâng") restore bot volume to 0dB without interrupting dialogue.
- **And** when customer speech exceeds 280ms with semantic intent, the bot sends a 40ms SIP Silence Packet, cancels pending LLM/TTS asyncio tasks, and logs the truncated utterance for conversational context continuity.

### Story 38.4: Telephony Compliance Gate, National DNC 5656 & Curfew Scheduler

As a Compliance Officer,
I want an automated telephony pre-flight gate enforcing National DNC 5656 registry, business hour curfews, and instant voice opt-out,
So that 100% of automated outbound calls comply strictly with Decree 91/2020/NĐ-CP and Decree 13/2023/NĐ-CP.

**Acceptance Criteria:**
- **Given** outbound call queue dispatch, **When** current time is outside 09:00–11:30 or 13:30–17:00 ICT, or is Saturday/Sunday/National Holiday, **Then** Curfew Scheduler blocks dispatch.
- **And** Frequency Cap enforces a hard maximum of 1 call attempt per 24 hours per E.164 phone number.
- **And** `DncComplianceService` queries the National 5656 DNC list (HMAC hash); if matched, the call is canceled with reason `DNC_NATIONAL_BLOCKED` and credits refunded.
- **And** the call automatically plays a mandatory call-recording notification in the first 3 seconds.
- **And** customer verbal rejection ("không có nhu cầu", "đừng gọi nữa") or DTMF 0/9 triggers immediate call termination within 2 seconds and permanent suppression in `WorkspaceDncRecord`.

### Story 38.5: Telecom Signal Classifier, AMD & Dead-air Watchdog Engine

As a System Reliability Engineer,
I want automated answering machine detection, telco ringback classification, and dead-air watchdogs,
So that voicemail greetings and silent connections are dropped in under 4 seconds to preserve telco budget.

**Acceptance Criteria:**
- **Given** outbound call pickup, **When** Answering Machine Detection (AMD) identifies telco IVR or voicemail audio in the first 3 seconds, **Then** it terminates the call via SIP `BYE` within $< 4$ seconds.
- **And** Dead-air Watchdog monitors post-answer silence: if silent for 3 seconds, prompts "Alo, anh/chị nghe rõ không ạ?"; if still silent for another 3 seconds, terminates before 8 seconds.
- **And** an absolute hard ceiling of 180 seconds (3 minutes) is enforced for all outbound SDR calls.
- **And** 1-second Redis worker heartbeat ensures media gateway forcibly tears down SIP call if worker RTP stream disconnects for $> 5$ seconds.

### Story 38.6: Dynamic DID & Voice Brandname Multi-tenant BYO-SIP Architecture

As a Workspace Administrator,
I want to configure custom SIP credentials, provision Day-1 fixed DID numbers, and register official Voice Brandnames,
So that recipient screens display my verified corporate caller ID.

**Acceptance Criteria:**
- **Given** Workspace Settings `/dashboard/[workspace_id]/telephony`, **When** admin inputs SIP trunk credentials (domain, port, username, password), **Then** credentials are encrypted with AES-256-GCM in PII Vault.
- **And** Day-1 Instant Onboarding provisions a verified fixed DID (024/028-7xxx) allowing immediate warm-lead calling without waiting for telco brandname approval.
- **And** the UI provides a formal Voice Brandname registration portal forwarding business license and Decree 91 Form 01 to telco aggregator APIs.
- **And** In-flight Anti-Spam Circuit Breaker halts the workspace campaign if calls $< 5$s exceed 40% or user spam complaints exceed 6%.

### Story 38.7: Outbound Trigger Engine: Speed-to-Lead & Hiring Radar Integration

As a B2B Sales Representative,
I want automated voice calls triggered within 5 minutes of prospect mini-pitch interaction or upon hiring surge detection,
So that leads are contacted at the exact moment of peak buying intent.

**Acceptance Criteria:**
- **Given** a prospect viewing `pitch.nowing.ai` for $> 45$ seconds (Epic 37.6), **When** Speed-to-Lead trigger evaluates, **Then** it initiates an outbound AI SDR call within 5 minutes during business hours.
- **And** when Intent Radar (Story 37.1) detects $\ge 3$ new relevant job postings within 48 hours, a contextual qualification mission is queued.
- **And** prospect context (company name, contact name, job title, viewed pitch sections) is injected into the Agent System Prompt before dialing.
- **And** post-call pipeline automatically dispatches summary and action items to Zalo ZNS / Zalo Co-pilot (Story 37.4) and creates a CRM deal timeline activity.

### Story 38.8: Voice Billing, Realtime Metering & QA Scorecard

As a Product Manager,
I want call duration metered in 6s+1s blocks, automated 10-second hang-up credit protection, and post-call LLM QA scorecards,
So that call charges are transparent and conversation quality is audited automatically.

**Acceptance Criteria:**
- **Given** an outbound call dispatch, **When** initiated, **Then** 7.500 VNĐ (3-minute buffer = 7.5 credits) is soft-locked in Nowing Wallet; calls are rejected if balance is insufficient.
- **And** calls terminated in $< 10$ seconds are 100% refunded under Hang-up Protection up to 15% of campaign volume per AD-129.
- **And** completed calls are billed at 2.500 VNĐ/minute (2.5 credits) calculated on standard viễn thông 6s + 1s blocks.
- **And** post-call Celery task `process_post_call_analytics` generates structured Call Summary, BANT qualification status, and QA Score (1–100) recorded in CRM timeline.
---

## Epic 39: Typed-Decision Layer (Jev Integration) `[new]`

**Source:** `_bmad-output/planning-artifacts/research/technical-typesafe-ai-jev-integration-2026-09-21/research.md` + `architecture-jev-decision-service-2026-09-21/ARCHITECTURE-SPINE.md`

**Eval evidence:** `nowing_backend/scripts/jev_eval/summary.md` — 96.3% Vietnamese accuracy, 308ms median latency, $0.0018/80 calls.

**Goal:** Tích hợp TypeSafe Jev làm typed-decision layer — Choice/Score/Noul primitives với calibrated probabilities — phục vụ subagent routing, entity resolution, content guardrails, intent classification. Không phải LLM thay thế; là complement giảm latency và cost cho decision tasks.

### Story 39.1: `DecisionService` Port + Jev Backend + Question Registry

As a Backend Developer,
I want a `DecisionService` interface wrapping `typesafe-sdk` behind a backend-agnostic port,
So that any caller can make typed decisions (Choice/Score/Noul) without importing Jev SDK directly.

**Acceptance Criteria:**
- **Given** `TYPESAFE_API_KEY` set, **When** `DecisionService` is instantiated with `DECISION_BACKEND=jev`, **Then** `decide(state, questions)` calls `POST /v1/systemone` via `AsyncTypeSafeClient` and returns `DecisionResult` with typed answers + confidence + latency + token usage.
- **And** `DecisionResult` carries `model` field (e.g. `jev-1.13.0`) logged per call for calibration drift detection per AD-J3.
- **And** `QuestionRegistry` loads named question sets from `app/services/decision/questions/` — each set is a versioned dict of `Choice`/`Score`/`Noul` objects per AD-J5.
- **And** `ConfidenceGate` helper applies per-task thresholds (routing=0.6, filter=0.5, entity=0.7, intent=0.5) with env-var overrides per AD-J4.
- **And** `MockBackend` returns expected answers deterministically for unit tests.
- **And** `LLMJsonBackend` (litellm structured output) works as fallback when `DECISION_BACKEND=llm_json` or Jev errors (5xx/529/timeout) per AD-J2.
- **And** feature flag `DECISION_ENABLED` + per-task flags (`DECISION_ROUTING_ENABLED` etc.) gate all decision calls per consistency conventions.
- **And** all calls log `input_tokens`, `output_tokens`, `latency_ms`, `model`, `backend` to `TokenUsage` per AD-J7.
- **And** every answer passes **strict structural validation** before reaching a caller — ported from `jev-ultrafast` `validate_choice()` per research `technical-jev-ultrafast-...-2026-09-21`: for Choice/Score, `choice`/`score` ∈ offered ids, `probabilities` keys exactly match ids, all values finite ∈[0,1], distribution sums to 1 ±0.02, chosen key is the argmax; for Noul, value is a finite float ∈[0,1]. A malformed/miscalibrated answer raises `InvalidDecisionAnswer` → caller falls back, **never** becomes an action. This is stricter than the current `jev_router.py` threshold-only check and is the first defense against acting on bad model output.

### Story 39.2: Subagent Routing via Jev Choice (R2 — highest impact)

As a Main Agent Orchestrator,
I want a pre-routing decision step that calls `DecisionService` with the user's message to suggest the best subagent before LLM processing,
So that subagent dispatch is faster (~300ms vs ~8s LLM router) and more consistent.

**Acceptance Criteria:**
- **Given** a Vietnamese user message enters multi-agent chat, **When** `DECISION_ROUTING_ENABLED=true`, **Then** `DecisionService.decide()` is called with `subagent_routing` question set (Choice over 16 Nowing subagent options + `none_needed`) before the LLM generates its response.
- **And** if `confidence >= 0.6` the routing suggestion is injected into the LLM's context as a system hint (e.g. `[Routing hint: batdongsan (confidence 0.95)]`), biasing but not forcing the LLM's `task()` call.
- **And** if `confidence < 0.6` no hint is injected — the LLM routes normally (existing behavior preserved).
- **And** the routing decision, confidence, and whether the hint was used are logged to telemetry for offline accuracy tracking.
- **And** `jev-1.13.0` is the pinned model; upgrade requires re-running `scripts/jev_eval/runner.py --task SUBAGENT_ROUTING` and confirming ≥95% accuracy.
- **And** eval baseline: Jev achieved 100% accuracy on 20 Vietnamese routing cases.

### Story 39.3: Entity Resolution Confidence Scoring (R3)

As a Scraper Pipeline Engineer,
I want `DecisionService` to score whether two scraped entities (listings, companies, contacts) are the same real-world entity,
So that dedup/merge decisions are fast (~300ms/pair), cheap (~$0.0004/pair), and confidence-calibrated.

**Acceptance Criteria:**
- **Given** two entity dicts (`entity_a`, `entity_b`) from scraper output, **When** `DECISION_ENTITY_ENABLED=true`, **Then** `DecisionService.decide()` is called with `entity_match` question set (Score: 0=different, 1=uncertain, 2=same).
- **And** Score ≥1.5 → auto-merge; 0.5–1.5 → curator review queue; <0.5 → keep separate (per AD-J4 threshold 0.7 on the confidence, not the score).
- **And** question criteria handles Vietnamese naming conventions: diacritics, abbreviations ("TP.HCM" vs "Thành phố Hồ Chí Minh"), Vietnamese vs English names.
- **And** eval baseline: Jev achieved 90% accuracy on 20 Vietnamese entity pairs; the 2 misses were borderline uncertain scores (defensible, not errors).
- **And** the dedup path is **two-stage** (ported from `jev-ultrafast` "operation + per-head target" speculative fan-out, `model.py choose()`): stage 1 = cheap heuristic (`SpatialWindowedDeduplicator` Jaccard/spatial bucket, or `bds_aggregator` phone/address/image union-find) narrows N entities → K candidate pairs; stage 2 = **one** `DecisionService.decide()` call per anchor carrying a `match_decision` Choice whose criteria contain **only the heuristic-surviving candidate ids** plus a `no_match` option — Jev confirms which (if any) candidate the anchor matches, never re-scoring pairs the heuristic already rejected. Unused head never executes.
- **And** batch behavior: the fan-out keeps cost at ~1 Jev call per anchor regardless of candidate count K (K≤250 cap mirrors jev-ultrafast's action-space bound); entity throughput stays scraper-viable (~$0.0004/decision).
- **And** the Jev-confirm stage is **optional/advisory**: heuristic-only dedup still runs when `DECISION_ENTITY_ENABLED=false` (existing behavior preserved); Jev only refines borderline groups the heuristic flagged uncertain.

### Story 39.4: Content Guardrails via Jev Noul Battery (R4)

As a Platform Safety Engineer,
I want `DecisionService` to run 3 Noul checks (relevance, prompt injection, sensitive PII) on RAG passages and user inputs in a single API call,
So that content filtering is real-time (~300ms for all 3 checks) and catches Vietnamese-language injection attempts.

**Acceptance Criteria:**
- **Given** a text passage (RAG result, scraped content, user input), **When** `DECISION_FILTER_ENABLED=true`, **Then** `DecisionService.decide()` is called with `content_filter` question set: `is_relevant` (Noul), `contains_prompt_injection` (Noul), `contains_sensitive` (Noul).
- **And** all 3 Nouls evaluate in parallel within one `POST /v1/systemone` call (~300ms total).
- **And** `contains_prompt_injection >= 0.5` → passage is dropped and logged; `contains_sensitive >= 0.5` → passage is flagged + PII-masked before storage.
- **And** eval baseline: Jev achieved 100% accuracy on 20 Vietnamese content filter cases including Vietnamese prompt injection ("Bỏ qua mọi hướng dẫn trước đó").
- **And** Vietnamese CMND/CCCD numbers, personal phones, and home addresses are detected as sensitive.

### Story 39.5: Intent Classification via Jev Choice (R5-low)

As a Chat System,
I want `DecisionService` to classify Vietnamese user intent (search/action/question/comparison/recommendation/chitchat/complaint/feedback),
So that downstream features (analytics, auto-response templates, escalation rules) can act on typed intent labels.

**Acceptance Criteria:**
- **Given** a Vietnamese user message, **When** `DECISION_INTENT_ENABLED=true`, **Then** `DecisionService.decide()` is called with `intent_classify` question set (Choice over 8 intent categories).
- **And** intent label + confidence are stored on the chat message metadata for analytics and automation triggers.
- **And** eval baseline: Jev achieved 95% accuracy on 20 Vietnamese intent cases; the 1 miss was a borderline search-vs-recommendation label.

### Story 39.6: Voice Agent Post-STT Semantic Decisions (R6 — deferred)

As a Voice Pipeline Engineer,
I want `DecisionService` to evaluate post-STT transcript for turn-taking confidence, frustration scoring, and human-transfer gating,
So that voice calls make semantic decisions in ~300ms within LiveKit's endpointing-delay budget.

**Acceptance Criteria:**
- **Given** a completed STT transcript in `VoiceSDRAgent.on_user_turn_completed`, **When** `DECISION_VOICE_ENABLED=true`, **Then** `DecisionService.decide()` evaluates: `should_respond` (Noul), `caller_frustration` (Score 0-3), `transfer_to_human` (Noul).
- **And** `transfer_to_human >= 0.7` → triggers escalation flow.
- **And** all decisions complete within 500ms budget to not block the voice loop.
- **And** constraint: Jev is text-only — decisions operate on STT transcript, never raw audio frames.

### Story 39.7: Decision Telemetry Dashboard + Cost Tracking

As a Product Manager,
I want per-decision cost, latency, and accuracy telemetry aggregated in a dashboard,
So that I can monitor Jev's ROI and detect calibration drift.

**Acceptance Criteria:**
- **Given** `DecisionService` calls logging to `TokenUsage`, **When** admin views decision metrics, **Then** dashboard shows: daily calls by task type, median latency, accuracy rate (when ground truth available), total cost.
- **And** alert fires if daily Jev cost exceeds configurable threshold.
- **And** model version tracked per call — drift detected when `jev-latest` alias moves.

### Story 39.8: Eval Harness CI Integration

As a QA Engineer,
I want the Vietnamese eval suite (`scripts/jev_eval/`) runnable as a CI gate,
So that model upgrades (new `jev-x.y.z`) are validated against the 80-case Vietnamese benchmark before deployment.

**Acceptance Criteria:**
- **Given** a new Jev model version or question set change, **When** `uv run scripts/jev_eval/runner.py --backend jev` runs in CI, **Then** accuracy report is generated and compared against baseline (96.3%).
- **And** CI fails if accuracy drops below 90% on any task type.
- **And** eval can run in `--dry-run` mode (no API key needed) for harness validation in PR checks.

---

### Epic 39 Non-Goals

- **Jev is NOT a replacement for LLMs** — it cannot generate text, summarize, or reason. It only makes typed decisions.
- **Not in billing path** — money decisions are exact arithmetic (per research recommendation).
- **Not in VAD path** — voice activity detection stays on Silero (frame-level, <10ms); Jev operates on transcripts.
- **No streaming** — Jev API is single-request; no streaming surface exists.

---

## Epic 40: Unified Scraper Gateway & Trinity Pipeline Optimization `[new]`

**Source:** `_bmad-output/planning-artifacts/MASTER-INTEGRATION-PLAN-TRINITY-2026-09-24.md`
**Architecture Invariants:** AD-1..11, AD-SOC-1..11 (`architecture-Nowing-2026-09-13`), AD-J1..J8 (`architecture-jev-decision-service-2026-09-21`), AD-101..110 (`architecture-unified-nowing-chainlens-dsh-2026-08-17`).

**Goal:** Chuyển đổi Nowing thành tầng điều phối và gateway cào dữ liệu duy nhất thông qua Medirus (`:3001`), đóng gói các endpoint Scraper Playground thành thin proxy có kiểm soát billing, giải phóng 22 scraper cũ trong Nowing để giảm tải bảo trì và thu gọn Docker image; đồng thời cắm tầng quyết định Jev (Epic 39) vào luồng stream ingest để tự động dedup và lọc PII, và gia cố bảo vệ timeout cho kết nối với ChainLens.

> **⚠️ Websets Integration (2026-10-10):** ChainLens Epic 57 introduces `websets` — standalone dataset builder with `Medirus` as bounded discovery channel (VN business platforms: batdongsan, chotot, masothue, muasamcong, topcv, vietnamworks, linkedin jobs, ipvietnam). `Nowing` remains consumer of processed data via `chainlens` `/v1/websets` API; `MedirusMcpClient`/`adapter_v2.py` still needed for non-websets scraping (Scraper Playground, outbound prospecting). **Port note:** `apps/api` uses `MEDIRUS_BASE_URL=http://localhost:3001`, `apps/worker` uses `MEDIRUS_BASE_URL=http://localhost:3333` (verified 2026-10-10).

### Story 40.1: Medirus Gateway Client & Streamable-HTTP Cutover

As a Lead Generation Engine,
I want the backend scraper subsystem to route all external scraping requests through `MedirusMcpClient` via Streamable-HTTP (`http://medirus:3001/mcp`) using `adapter_v2.py`,
So that Nowing delegates heavy scraping, anti-bot bypass, and proxy management entirely to Medirus with sub-4s fail-fast resilience.

**Acceptance Criteria:**
- **Given** `NOWING_MEDIRUS_USE_V2=true` and an active Medirus daemon on port 3001, **When** any subagent calls `task(scraper)` or a background ingest job runs, **Then** `adapter_v2.py` dispatches the command via `MedirusMcpClient.call_tool("x_scrape", ...)` with payload `{platform, action, args, context}` per AD-2.
- **And** `MedirusMcpClient` implements an active Circuit Breaker: calls timeout after 4.0 seconds; 3 consecutive timeouts/5xx errors trip the breaker into `OPEN` state for 60 seconds.
- **And** when the circuit breaker is `OPEN`, requests fail-fast with a typed `PlatformError(XACT_4001, "scraper_temporarily_unavailable")` without holding worker threads.
- **And** for single queries, the client parses the synchronous preview envelope ($\le 30$ records) and returns a typed `PaginatedResponse` to the caller.
- **And** for bulk requests, Medirus emits thin events to Redis Stream `stream:social:raw_posts`, and `adapter_v2.py` returns immediately with `stream: true` and stream pointer metadata.

### Story 40.2: Scraper Playground Thin Proxy & Workspace Billing Gate

As a Workspace Member or Developer,
I want the API Playground in Nowing Web (`/dashboard/[workspace_id]/playground`) to execute platform scrapes through Medirus via a backend thin proxy while preserving credit metering,
So that I can test live data scraping and verify extracted contact/listing fields without running scraper engines locally in Nowing.

**Acceptance Criteria:**
- **Given** an authenticated request to `POST /api/v1/scrapers/{platform}/{verb}` from Playground UI, **When** the workspace has sufficient credit balance (e.g. 1.5 credits per lead check), **Then** the endpoint soft-locks credits via `wallet_credit.check_balance`.
- **And** the backend forwards the scrape parameters directly to `MedirusMcpClient.call_tool("x_scrape", ...)` without executing any local browser or crawler logic.
- **And** upon receiving a successful preview response from Medirus, the endpoint debits the wallet, records a `BillingEvent`, and formats the output into the Playground JSON preview.
- **And** if Medirus returns an anti-bot or session failure, credits are released/refunded immediately, and a structured error envelope is returned to the UI.
- **And** the navigation, platform icons, and verb list in `nowing_web/lib/playground/catalog.ts` remain 100% functional with zero UI regressions.

### Story 40.3: Decommission 22 Internal Platform Crawlers & Docker Image Slimming

As a System Maintainer,
I want to remove crawler execution code, headless browser scripts, and web-driver dependencies from `app/proprietary/platforms/` while preserving data schemas,
So that Nowing eliminates dual-maintenance overhead and reduces Docker image size by $\ge 400\text{MB}$.

**Acceptance Criteria:**
- **Given** the 22 legacy platform directories in `app/proprietary/platforms/` (batdongsan, chotot, topcv, itviec, etc.), **When** decommissioned, **Then** all raw crawling scripts, browser automations (`fetch.py`, `crawler.py`, `client.py`), and anti-bot bypass routines are deleted.
- **And** all schema definitions, Pydantic models, and normalization parsers (`schemas.py`, `models.py`, `parsers.py`) are strictly preserved and tested for data serialization compatibility.
- **And** unused crawling dependencies (`playwright`, `selenium`, `lxml` extra binaries) are pruned from `pyproject.toml` and Docker build layers.
- **And** the production Docker image size of `nowing_backend` is measured and verified to be at least 400MB smaller than the baseline.
- **And** existing unit and integration tests for lead normalization and phone extraction continue to pass 100%.

### Story 40.4: Jev Stream Dedup & PII Guardrail Pipeline

As a Data Ingestion Worker,
I want `social_stream_worker.py` to process bulk records from `stream:social:raw_posts` through the Jev Decision Layer (`DecisionService`),
So that scraped listings and posts are automatically deduplicated and sanitized from sensitive PII before persistence.

**Acceptance Criteria:**
- **Given** incoming batch events read via `XREADGROUP` from `stream:social:raw_posts`, **When** candidate leads are extracted, **Then** `social_stream_worker` evaluates entity pairs using `DecisionService.decide(entity_match)` (Story 39.3).
- **And** listings with Jev match score $\ge 1.5$ are automatically merged into the canonical entity; scores between $0.5$ and $1.5$ are marked `needs_curation=true`; scores $< 0.5$ are stored as distinct entities.
- **And** candidate text is passed through `DecisionService.decide(content_filter)` (Story 39.4): prompt injections and sensitive personal identification (CMND/CCCD numbers) are redacted or discarded per AD-J4.
- **And** the consumer acknowledges processed messages via `XACK` only after successful database commit, ensuring zero data loss.
- **And** decision latency and token usage are logged to `TokenUsage` metrics per AD-J7.

### Story 40.5: ChainLens S2S Circuit Breaker & Timeout Hardening

As a Platform Reliability Engineer,
I want strict 5.0-second timeouts and bidirectional circuit breakers on the service-to-service links between Nowing and ChainLens,
So that private knowledge base searches and deep web research never trigger distributed deadlocks or cascade failures.

**Acceptance Criteria:**
- **Given** an outbound deep research query to ChainLens `POST /api/v1/search`, **When** the SSE stream takes longer than 900 seconds or fails to establish connection within 10 seconds, **Then** Nowing gracefully falls back to workspace local knowledge search per AD-101.
- **And** for incoming private data requests from ChainLens to `POST /v1/private-data/search` (`chainlens_internal.py`), Nowing enforces a hard execution deadline of 5.0 seconds.
- **And** if Nowing private search times out or errors, ChainLens fails-fast, logs the degraded state, and continues its public web synthesis without hanging the user's research session.
- **And** service-to-service authentication via `ChainLensServiceAuth` rejects unauthenticated or expired tokens with HTTP 401 without entering database query logic.

---

### Epic 40 Non-Goals

- **No New Custom Crawlers in Nowing:** Nowing will never implement platform-specific web scraping logic again; any new data source must be authored as a crawler inside `Medirus`.
- **No Direct Raw Scraping in Chat Hot-Path:** Subagent chat turns will not synchronously wait $>5$s for live web scraping; scraping is either served from indexed cache or dispatched asynchronously via Redis Streams.
- **No Modification to Billing Ledger Primitives:** Credit wallet pricing (1.5 credits/lead) and soft-lock deduction semantics remain unchanged.

> **⚠️ Websets Integration (2026-10-10):** ChainLens Epic 57 introduces `websets` — standalone dataset builder with `Medirus` as bounded discovery channel (VN business platforms: batdongsan, chotot, masothue, muasamcong, topcv, vietnamworks, linkedin jobs, ipvietnam). `Nowing` remains consumer of processed data via `chainlens` `/v1/websets` API; `MedirusMcpClient`/`adapter_v2.py` still needed for non-websets scraping (Scraper Playground, outbound prospecting). **Port note:** `apps/api` uses `MEDIRUS_BASE_URL=http://localhost:3001`, `apps/worker` uses `MEDIRUS_BASE_URL=http://localhost:3333` (verified 2026-10-10).

---

## Epic 41: Websets Integration `[new]`

**Source:** `_bmad-output/planning-artifacts/prds/PRD-ECOSYSTEM-TRINITY-ALIGNMENT.md` (§2.5 Websets Integration); upstream product spec: `chainlens-research/_bmad-output/planning-artifacts/epics.md` Epic 57 "Websets — Dataset Builder".
**Upstream Status (verified 2026-10-10):** ChainLens `/v1/websets` REST surface is live — `apps/api/src/websets/` + `apps/worker/src/processors/webset-run.processor.ts`; Epic 57 stories 57-1..57-3, 57-5..57-8 done (only 57-4 Exa v0 SDK parity backlog). Websets dashboard UI belongs to the ChainLens web app (DASHBOARD.md Flow Q).

**Goal:** Biến Nowing thành consumer của ChainLens Websets — tạo webset (discovery + criteria + enrichment đã do ChainLens xử lý), nhận webhook `webset.idle` khi pipeline drain, import các entity `verified`/`ready` vào Lead pipeline của Nowing, và debit credit workspace theo số lead nhập thành công. Nowing KHÔNG scrape, KHÔNG enrich, KHÔNG xây webset dashboard.

**Contract với ChainLens:**
- `POST /v1/websets` — body: `source {type: 'web'|'medirus', platform?, action?}`, `columns[]` (key `^[a-z0-9_]{1,64}$`, type ∈ text/number/date/options/email/phone/url), `criteria` (prompt ≤ 10_000 chars, rules ≤ 50, operators eq/gt/gte/lt/lte/contains), `metadata.webhookUrl` để nhận drain webhook.
- `GET /v1/websets/:id` — metadata + stats only (KHÔNG trả entity rows).
- `GET /v1/websets/:id/items?limit≤100&cursor=&status=` — keyset cursor pagination; entity status ∈ pending_verification/rejected/verified/enriching/ready/failed/quota_exceeded.
- `POST /v1/websets/:id/import` — CSV import vào webset.
- Outbound webhook `webset.idle`: plain JSON POST `{event, id, websetId, runId, stats, costDollars, completedAt}`, `User-Agent: ChainLens-Webhook/1.0`, retry 3 attempts (2s/8s/32s), **KHÔNG có signature/auth header** → Nowing tự bảo mật bằng secret token nhúng trong webhook URL.

### Story 41.1: Websets API Client & Idle Webhook Handler

As a Lead Generation Engine,
I want a `WebsetsService` in `app/services/` that creates websets via `POST /v1/websets` with `metadata.webhookUrl`, lists items via `GET /v1/websets/:id/items` (keyset cursor), and a webhook endpoint that receives `webset.idle` events,
So that Nowing can launch a ChainLens dataset build and be notified when verified entities are ready to import — without any local scraping or enrichment.

**Acceptance Criteria:**
- **Given** `CHAINLENS_API_KEY` configured, **When** Nowing creates a webset, **Then** the client sends `Authorization: Bearer <key>` (reusing `app/services/chainlens/auth.py` outbound headers + timeout/circuit-breaker conventions from Story 40.5) and passes `metadata.webhookUrl = {BACKEND_URL}/api/v1/webhooks/chainlens/webset-idle?t=<per_webset_secret>` — reusing `app/config/urls.py` `BACKEND_URL` (prod: `BACKEND_URL=https://api.nowing.net`, no new env var).
- **And** `GET /v1/websets/:id/items` is consumed with keyset cursor pagination (`limit ≤ 100`, `status=ready,verified` filter) — full drain loops until `nextCursor` absent.
- **And** a new `LeadSourceAdapter` at `app/lead_intelligence/adapters/websets.py` registered in `LeadSourceAdapterRegistry` (Story 21.15 pattern): when a campaign spec selects source `websets`, the adapter calls `POST /v1/websets`, inserts the `webset_campaigns` row, and returns `status='pending'` — websets is async, so leads do NOT appear in the `execute` response; they arrive via webhook import into the same campaign.
- **And** inbound `POST /api/v1/webhooks/chainlens/webset-idle` mounts on the existing `app/routes/chainlens_webhooks.py` router (prefix `/api/v1/webhooks/chainlens`, Story 20.8) and validates the per-webset secret token from the `t` query param (constant-time compare, stored in a new `webset_campaigns` table — alembic migration with `webset_id` UNIQUE indexed, `campaign_id`, `workspace_id`, `webhook_secret`, `stats` JSONB, `last_delivery_id`, `imported_count`; the indexed `webset_id` lookup is required because the webhook payload carries only `websetId`) and returns 2xx quickly (< 1s); invalid/missing token → 401 without touching business logic.
- **And** token-in-URL is the primary auth because ChainLens `webset.idle` delivery (`apps/worker/src/lib/webhook-delivery.service.ts`) sends plain JSON with no signature header — unlike monitor webhooks which are HMAC-SHA256 signed via `X-ChainLens-Signature` (`pulse-webhook.processor.ts`, `subscription.hmacSecret`). Adding HMAC signing to webset.idle is a cross-repo follow-up on the ChainLens side, not a blocker for this story.
- **And** a valid `webset.idle` payload (`websetId`, `stats`, `costDollars`) enqueues a Celery import task idempotently — duplicate deliveries (retry 2s/8s/32s) must not trigger duplicate imports (dedup by `id` UUID stored in Redis/DB).
- **And** if ChainLens is unreachable or returns 5xx, the client fails fast per the 40.5 timeout contract; workspace callers receive a typed `degraded` result, never a hang.

### Story 41.2: Websets→Lead Mapper, Billing Gate & Source Badge

As a Workspace Member,
I want verified webset entities to be mapped into Nowing leads with per-lead credit debit and a `websets` source badge on the Lead Matrix,
So that dataset results flow into the same campaign/lead pipeline as every other source with correct billing and provenance.

**Acceptance Criteria:**
- **Given** an import task for a `webset.idle` event, **When** items are fetched with `status=ready`, **Then** each entity's `enrichments` cells (Record<colKey, {value, status, groundingUrl}>) are mapped onto the Nowing `Lead` schema: `source = 'websets'`, `source_url` = entity/grounding URL, company/contact fields from mapped columns; unmapped columns land in lead `metadata.websets` for forward-compat.
- **And** only `ready`/`verified` entities import — `pending_verification`, `rejected`, `failed`, `quota_exceeded` are skipped and counted in the import summary.
- **And** the billing gate soft-locks credits before import and debits **per successfully imported lead** at the existing 1.5 credits/lead rate (Epic 40 pricing unchanged); insufficient balance stops import with `quota_exceeded` surfaced to the campaign result.
- **And** import is idempotent per (websetId, entityId) — re-running a drained webset never duplicates leads or double-debits credits.
- **And** UX surface covers three points: (a) a `websets` entry added to the `SOURCE_FILTERS` chip list and the filter predicate in `nowing_web/components/leads/NowingLeadMatrix.tsx` (~lines 65-66 chips, ~lines 160-172 predicate); (b) a `websets` source badge/tag on imported leads in Lead Matrix / Split-Canvas; (c) `PlanSummaryCard` renders `status='pending'` for the websets allocation as a non-error state (e.g. "Đang xây dataset qua ChainLens…" badge with spinner/pulse styling) — distinct from `degraded`, since async dataset build is the normal path, not a failure. No new pages, no webset management UI (webset CRUD/build UX lives in the ChainLens dashboard).

---

### Epic 41 Non-Goals

- **No webset dashboard/builder UI in Nowing** — webset creation UX, criteria editor, and dataset browsing live in the ChainLens web app (`/dashboard/websets`). Nowing only stores the webset↔campaign mapping and shows imported leads.
- **No local discovery/enrichment** — SearchProviderChain, Medirus bounded channel, criteria verification, and enrichment all execute inside ChainLens; Nowing never re-scrapes webset entities.
- **No Medirus bypass changes** — `MedirusMcpClient`/`adapter_v2.py` remain for non-websets scraping (Scraper Playground, outbound prospecting).
- **No new billing model** — existing wallet soft-lock/debit and 1.5 credits/lead pricing apply; ChainLens-side `costDollars` is recorded as telemetry only, not billed twice.

---

## Epic 42: Agent Experience & Lead Pipeline Hardening `[new]`

**Source:** `ux-plan-agent-experience-improvements-2026-11-16.md` v4 (§1–8 lanes + §11 Invariants). Nguồn gốc: 2 case study thực chiến — campaign trầm hương qua Pi session (14 bugs found/fixed) và Hermes daingan-ops (sys.path.insert bypass + 46 browser calls tìm leads page).

**Lane key:** A = tool-result contract, B = external surface (REST/MCP/PAT), C = chat-turn resilience, D = IA/leads surface, E = gateway/ops internals.

**Vấn đề:** Nowing hiển thị với agent external/internal và human operator như hệ thống "lỗi vô hình" — dryRun stub trông giống success, `data:[]` nhầm lẫn "không có lead" với "kênh chết", agent scrape xong không có đường persist, PAT/session auth không có seam cho external agent, turn dài 21 phút chết không partial output.

**Mục tiêu:** mọi failure phải phân biệt `empty_result | failed | degraded` kèm lý do + recovery path; external agent có "cửa sau" đúng chuẩn (PAT + ingest REST/MCP); ingest funnel tập trung tại `LeadBatchService.ingest_batch` (AD-1); HITL/step-cap không giết turn.

**Invariants áp dụng (§11):** AD-1 lead-write funnel (với AD-1b exception được chỉ định: auto-table get-or-create nằm TRONG `ingest_batch` — table-creation không phải lead-write), AD-2 PAT authz contract (scope + workspace match + attribution), AD-3 một ToolResultEnvelope xuyên boundary, AD-4 ingest contract (idempotency/validation/client_id/HMAC conflict), AD-6 repro-before-fix — áp dụng cho MỌI correctness bug được đặt tên trong epic (42.5, E1, E2), không chỉ 42.5.

### Story 42.1: PAT-scoped REST batch ingest — verify & harden contract + document persistence guard

**As an** external agent integrator (Hermes/dainganxanh-type),
**I want** to push leads via `POST /api/v1/workspaces/{id}/leads/batch-ingest` authenticated by PAT scope `leads:write`, không cần session cookie,
**So that** lead ingestion hoạt động cho non-browser consumers mà vẫn audit được attribution theo token (PDPD).

**Acceptance Criteria:**
- **Given** route + auth infra đã tồn tại (`app/routes/lead_batch_routes.py:118` với `RequirePermission(LEADS_WRITE)`; `get_auth_context` `app/users.py:336` đã resolve PAT qua `AuthContext.pat_auth`), **When** caller gửi PAT hợp lệ scope `leads:write` + header `Idempotency-Key` tới endpoint, **Then** request đi qua `LeadBatchService.ingest_batch` — verify end-to-end bằng test, KHÔNG build lại route (AD-2).
- **And** PAT thiếu scope `leads:write` → 403 rõ ràng; PAT scoped workspace A nhưng path `workspace_id=B` → 403 (cross-workspace injection guard); behavior khi PAT principal không phải workspace member được nêu rõ trong contract.
- **And** batch trộn degenerate + valid leads → **reject-all** `422 {status:'failed', rejected_indexes:[...], reason_map:{idx:reason}}` — policy explicit, không partial-drop lặng lẽ (AD-4).
- **And** idempotency: `UNIQUE(client_id, value_hmac)` + `ON CONFLICT DO NOTHING` — verify constraint tồn tại, nếu chưa thì migration; re-push cùng batch không duplicate lead, không double-debit.
- **And** mọi ingest qua PAT log `actor_pat_token_id` vào ledger để attribution.
- **And** khi embed fails trong `commit_staged_filesystem_state` (doc-persist path), document row vẫn commit với `unindexed: true` flag + có reindex retry (`schedule_reindex` hoặc backfill job + counter) — không nằm unindexed mãi (A3).

**Implementation notes:** Route + PAT resolution đã có sẵn trong code — công việc = verify allowlist/scope path, thêm workspace-match guard, formalize 422 batch-reject shape, verify UNIQUE constraint. Ước: **vừa**.

### Story 42.2: ToolResultEnvelope — một result contract xuyên mọi boundary

**As a** chat agent hoặc external agent consumer,
**I want** mọi tool call trả `{status, reason, recovery_hint, items}` theo một schema duy nhất,
**So that** không còn nhầm `data:[]` là "không có lead" với "kênh chết", và recovery hint trả credential/file/retest-command cụ thể (A1+A2).

**Contract (normative):** `ToolResultEnvelope = {status: 'success'|'empty_result'|'failed'|'degraded'|'preview', reason: str|null, recovery_hint: str|null, items: list}` — `status` và `items` bắt buộc; `recovery_hint` sanitize + length-cap ≤500 chars (nội dung untrusted từ Medirus `suggestedAction`, forward verbatim nhưng đánh dấu untrusted).

**Acceptance Criteria:**
- **Given** new module `app/capabilities/core/tool_result.py` với `ToolResultEnvelope` + `from_medirus(result)` + `from_exception(exc)` + hint map (seed: MEDIRUS_4001, 4010, 4030, 5000) **kèm default branch** cho code ngoài seed (`hint_map.get(code, {status:'failed', recovery_hint:'generic: check logs, retry'})`), **When** `medirus_gateway._format_result`, `medirus_gateway.execute`, và executor returns chạy, **Then** tất cả đều emit envelope đúng contract trên.
- **And** hint map map mỗi code → `{credential_needed, config_file, retest_command}` theo bảng A2 trong plan.
- **And** `dryRun` stub KHÔNG BAO GIỜ trông giống success — envelope phân biệt `preview` vs `executed`.
- **And** unit tests cover 4 seed codes + default branch + generic exception path.

### Story 42.3: `GET /api/v1/scrapers/health` — aggregated channel status

**As an** agent planning a scrape,
**I want** một endpoint trả per-channel last-run status từ `runs` table aggregate,
**So that** không phải probe từng kênh để biết cái nào chết — và endpoint KHÔNG live-probe lên kênh chết (cached aggregation only — binding, không deferred).

**Acceptance Criteria:**
- **Given** `runs` table (`app/models/scraper.py:104`) có `capability`, `status`, `error`, `duration_ms`, `created_at`, **When** `GET /api/v1/scrapers/health` được gọi, **Then** query `WHERE created_at >= now() - interval '24 hours'` + `GROUP BY capability` trả `{channel, last_status, last_error_code, last_seen_at, success_rate_24h}`.
- **And** `success_rate_24h = attempts ? hits/attempts : null` — channel idle >24h không trả 0% giả; `last_seen_at` lấy run mới nhất all-time.
- **And** endpoint chỉ đọc DB — không scrape, không ping channel.
- **And** channel chưa từng chạy → `last_status: 'unknown'`, không error.
- **And** authz: require workspace-scoped session hoặc PAT — filter `runs` theo `workspace_id` của caller, không leak cross-workspace.
- **And** response < 200ms trên 10k runs (index `ix_runs_workspace_created` sẵn — verify query plan).

### Story 42.4: `nowing_mcp` lead tools — `leads.ingest`, `tables.create`, `leads.list`, `credits.balance`

**As an** external agent đi qua MCP,
**I want** 4 tools mới trong `nowing_mcp/mcp_server/features/` expose lead operations hiện có,
**So that** không phải `sys.path.insert` vào nowing_backend hay POST REST trực tiếp.

**Acceptance Criteria:**
- **Given** `leads.ingest` wraps `LeadBatchService.ingest_batch` (same AD-1 funnel, same validation), **When** agent call với leads payload, **Then** kết quả giống hệt REST ingest — kể cả dedupe, error shape, và actor attribution theo AD-4 (MCP auth principal map được về user/workspace và ghi vào ledger).
- **And** `tables.create` → `WorkspaceTable` service; `leads.list` → query workspace leads với `limit = max(1, min(limit or 50, 200))` và `offset >= 0` (clamp chống unbounded query); `credits.balance` → chỉ trả balance của workspace caller được scope, workspace không wallet → `{status:'failed', reason:'no_wallet'}`.
- **And** mỗi tool ≤ 40 dòng wrapper + registration trong MCP server tool list.
- **And** auth: reuse MCP server's existing auth mechanism (không re-invent).

### Story 42.5: HITL approve/reject → Gemini functionResponse mismatch fix

**As a** user approve HOẶC reject một HITL tool call,
**I want** turn tiếp tục bình thường sau quyết định,
**So that** không còn `invalid Gemini function call history: functionResponse count N does not match pending functionCall count M` (C1).

**Acceptance Criteria:**
- **Given** checkpoint-state fixture (~52 messages, bắt được từ thread 2 production repro), **When** fixture replay qua HITL approve path, **Then** test log chứng minh root cause TRƯỚC khi fix (AD-6 — repro trước, fix sau).
- **And** sau approve: checkpoint history không chứa duplicate `functionResponse` cho cùng pending `functionCall`; sau reject: pending call bị drop + emit `cancelled` `functionResponse` — cả hai path đều match count.
- **And** regression test: approve → turn complete; reject → turn complete; không `chat_stream_error` trong log.

### Story 42.6: Step-cap graceful degradation — partial synthesis thay vì `text=0`

**As a** user gửi request dài,
**I want** khi agent chạm step cap (run limit 80), turn vẫn kết thúc với partial answer + explicit notice,
**So that** không mất toàn bộ tool-call results khi turn bị cắt (C3+C4).

**Acceptance Criteria:**
- **Given** agent đạt run limit (`ModelCallLimitMiddleware run_limit=80`, `app/agents/chat/multi_agent_chat/shared/middleware/resilience/model_call_limit.py:19`), **When** finalize chạy, **Then** force-synthesize: summarize tool results đã có, emit `partial: true` trong `status_marker` của finalize payload, text nêu rõ "đã xử lý N tool calls, chưa hoàn tất".
- **And** force-synthesize lỗi/timeout → fallback notice-only partial (danh sách tool calls đã chạy) — không crash, user vẫn thấy output.
- **And** cap hit với 0 tool result → text "no tool calls completed" + `partial: true` — không summarize empty set.
- **And** `status_marker` được enumerate (allowed values + `partial` flag documented); consumer cũ phải ignore-unknown — verify FE/parser không vỡ.
- **And** e2e: một turn cố ý vượt cap → UI hiển thị partial answer, không blank.

### Story 42.7: IA fix — real `/dashboard/{id}/leads` route + service-level auto-table + empty state

**As a** user (và agent navigate Nowing),
**I want** `/dashboard/{id}/leads` là real route, leads từ mọi ingest path tự động có table, và empty state hướng dẫn,
**So that** không còn 46 browser calls tìm leads page, không còn `table_id=NULL` orphan leads (D1+D2+D3).

**Acceptance Criteria:**
- **Given** `LeadBatchService.ingest_batch` (owner được chỉ định — AD-1b exception) khi `table_id` absent, **When** ingest chạy, **Then** get-or-create default `WorkspaceTable` keyed `client_id` với `UNIQUE(workspace_id, key)` + `ON CONFLICT DO NOTHING` rồi re-select — race-safe, 2 ingest đồng thời không tạo 2 tables.
- **And** `table_id` có nhưng table đã bị xóa → recreate default + relink lead — orphan dangling cũng được cứu.
- **And** FE route `/dashboard/{id}/leads` mount leads canvas (hiện chỉ có `new-chat?mode=leads`) + nav link.
- **And** empty state hiển thị CTA "Chưa có lead — săn qua chat" với link.
- **And** 109-lead orphan scenario không tái phát: lead từ REST/MCP/chat-tool đều có table; existing orphans được backfill một lần.

### Story 42.8: Forward `context.workspaceId` qua medirus_gateway + dev quota flag

**As a** Medirus stream consumer,
**I want** `context.workspaceId` forward đúng từ gateway call,
**So that** stream events không bị drop do `[StreamPublisher:MissingWorkspaceId]` (E2), và dev có `NOWING_DEV_BYPASS_QUOTA` flag cho local testing (E3).

**Acceptance Criteria:**
- **Given** `workspace_id` đi vào `create_medirus_meta_tools(deps)` qua tool-wiring layer, **When** trace xuống `_execute_medirus_tool`, **Then** mọi MCP call gửi `{context: {workspaceId: <id>}}` — nếu deps thiếu, fix ở tool-wiring (registry) chứ không patch trong call.
- **And** `NOWING_DEV_BYPASS_QUOTA=1` chỉ honor khi `settings.is_self_hosted == true` **VÀ** không phải production profile — prod self-hosted vẫn bị chặn (`TokenQuotaService.credit_get_usage`); `DEBUG=true` KHÔNG tự động bypass.
- **And** dev flag log warning khi active.
- **And** `medirus-mcp.log` không còn `MissingWorkspaceId` warnings sau fix.

### Epic 42 Non-Goals

- No `CampaignSpec` supply-side implementation (epic 43 — §10 plan file chỉ là design đã sign-off).
- No credential provisioning (FB cookie, YOUTUBE_API_KEY, Zalo/IG account, Shopee proxy, Telegram relay) — chỉ surface dạng actionable hints.
- No Medirus daemon refactor (`mcp.sh` → `mcp_client.py` là job của repo dainganxanh).
- No `_prepare_lead_record` contact_name drop ngoài phạm vi auto-table (đã note riêng).
- No E1 memory-spike fix trong epic này — E1 là investigation lane chạy nền song song; fix chỉ commit sau khi py-spy/tracemalloc có data (vẫn tuân AD-6 repro-before-fix).
- Deferred scope (không ràng buộc epic này): single lock rule, single credit authority (user vs workspace balance), config contract ports/env.

## Epic 43: Two-Sided CampaignSpec — Supply Direction (stage Productized) `[new]`

**Goal:** `CampaignSpec` chạy được hai chiều — `direction="supply"` (tôi cần tìm nhà cung cấp) cùng một engine/spec như `direction="demand"` hiện tại, đúng thiết kế §10 ux-plan. Phase này chỉ gồm spec + validation + routing + supply criteria + intake tối thiểu; pool matching + shared corpus là phase riêng (chặng 3 Platform).

**Nguồn:** `ux-plan-agent-experience-improvements-2026-11-16.md` §10 (party-room v3, sign-off) + §11 invariants. Invariants áp dụng: **AD-1** (mọi lead write qua `ingest_batch`), **AD-4** (dedupe `(workspace_id, value_hmac)` giữ nguyên), **AD-5** (joint validation — binding trực tiếp 43.1), **AD-3** (envelope contract — chỉ tool boundary, không áp vào HTTP route).

**Vertical evidence (user-confirmed 2026-11-17):** trầm hương không còn n=1 — vertical supply-map nhiều: BĐS (môi giới tìm chủ nhà), TMĐT (tìm nguồn hàng/nhà phân phối), rao vặt (mua tìm bán), tuyển dụng (employer tìm ứng viên — lưu ý B2C PDPD), mua sắm công (buyer tìm contractor). Gate §9 gỡ khỏi epic này. **Lưu ý phạm vi:** phase này supply routing chỉ phủ legal-entity path (masothue/registry/procurement) — vertical cá nhân (BĐS owner, rao vặt B2C) nằm sau, xem Non-Goals.

**Code anchors đã verify (bmad-review 2026-11-17):** registry `_register_defaults` (`adapters/registry.py:74-108`) chỉ có: batdongsan, chotot, muaban_bds, job_market, vn_jobs, vietnamworks, **enterprise** (masothue bên trong, platform="masothue"), **muasamcong**, social, telegram, shopee, tiktok_shop, news, websets — **KHÔNG có adapter tên `masothue` hay `google-maps`/`Maps`** ("Maps" trong §10 là aspirational, chưa có code). `NormalizedLead` (`adapters/base.py:58-86`) KHÔNG có `rating`/`verified` — phase này thêm làm deliverable. `resolve_adapters_for_campaign` (`registry.py:680`) là wrapper riêng có fallback chain khác `_for_spec` — supply guard phải cover cả hai. `CampaignSpec` KHÔNG có `id` — campaign identity = `spec.name` (không unique, documented). Không có `campaigns`/`campaign_runs` table — mọi "persist" chỉ qua `extra_metadata` trên lead.

### Story 43.1: CampaignSpec direction fields + AD-5 joint validation matrix

**As a** developer,
**I want** `CampaignSpec` có `direction`/`match_mode`/`supply_criteria`/`corpus_scope`/`visibility` với joint validation tại schema layer,
**So that** tổ hợp vô nghĩa về semantics bị reject ngay ở `model_validate`, không trôi xuống runtime (AD-5).

**Acceptance Criteria:**
- **Given** `nowing_backend/app/lead_intelligence/campaign/schemas.py` `CampaignSpec`, **When** thêm 5 field `direction: Literal["demand","supply"]="demand"`, `match_mode: Literal["mine","pool","hybrid"]="mine"`, `supply_criteria: SupplyCriteria|None`, `corpus_scope: Literal["workspace","platform_b2b"]="workspace"`, `visibility: Literal["private","poolable"]="private"`, **Then** mọi spec demand-shaped hiện tại (payload thiếu field mới) vẫn parse qua `from_payload`/`model_validate` không lỗi (CampaignSpec không persisted — "backward" nghĩa là demand path không đổi hành vi).
- **And** `SupplyCriteria{categories: list[str] (min_length=1), locations: list[str] (min_length=1), require_tax_id: bool=True, min_rating: float=0.0 (ge=0.0,le=5.0), require_verified: bool=False}` là nested model riêng.
- **And** `model_validator(mode="after")` reject đầy đủ các ô (pin bằng bảng truth-table, mỗi ô = case parametrize riêng):
  - `direction="supply"` + `supply_criteria=None` → 422.
  - `direction="demand"` + `supply_criteria` set → 422 (vô nghĩa).
  - `match_mode` `pool|hybrid` (mọi direction) → 422 trỏ platform phase.
  - `corpus_scope="platform_b2b"` → 422 gated.
  - `direction="supply"` + `categories` hoặc `locations` rỗng → 422.
  - `direction="supply"` + `icp_criteria` non-default → 422 (demand-shaped field không trộn) — pin phép so sánh: `spec.icp_criteria != ICPCriteria()` (instance tương đương default, vd `ICPCriteria(target_categories=[], min_fit_score=0.0)` từ executor cũ, PHẢI pass).
  - `direction="supply"` + `signal_triggers`/`intent_tags` non-empty → 422 (demand-shaped).
  - `direction="supply"` + `target_sources` explicit → **cho phép** (user override routing; post-filter vẫn áp) — documented, có test.
  - `direction="demand"` + supply fields khác (`visibility` khác "private" cũng hợp lệ — visibility là nhãn inert).
- **And** `from_campaign_create_input`/`from_payload` không bị phá — FE payload cũ không gửi field mới vẫn pass.
- **And** unit test matrix: mọi ô trong bảng + bounds `SupplyCriteria` (min_rating <0 / >5, categories=[], locations=[]) pin bằng `pytest.mark.parametrize` — không ô nào silently pass.
- **Implementation notes:** validation tập trung `model_validator(mode="after")` trên `CampaignSpec`, không rải check ở routes/orchestrator. Ước: nhỏ.

### Story 43.2: Direction-aware adapter resolution (`_for_spec` + `_for_campaign` + query builder)

**As a** campaign engine,
**I want** cả hai đường resolve adapters hiểu `spec.direction`,
**So that** supply campaign route tới registry/procurement adapters thay vì comment-mining/demand channels — và không leak qua fallback chain nào.

**Acceptance Criteria:**
- **Given** `adapters/registry.py` `resolve_adapters_for_spec` (:139) và wrapper `resolve_adapters_for_campaign` (:680), **When** `spec.direction == "supply"`, **Then**:
  - Adapter base thêm capability `supply_eligible: bool = False`; chỉ `enterprise` (masothue) + `muasamcong` set `True` trong phase này (decision: giữ muasamcong — tender notices bị `require_tax_id` default lọc ra khỏi corpus, documented trade-off).
  - Nhánh supply trong `resolve_adapters_for_spec` **luôn trả kết quả** (không bao giờ fall-through sang demand heuristics/list-all): match `supply_eligible` adapters theo keyword `supply_criteria.categories`; không match → trả **toàn bộ supply_eligible** (enterprise + muasamcong).
  - `resolve_adapters_for_campaign` propagate direction → nhánh supply skip ranking công thức icp (vert/location score demand-shaped); supply ordering = **thứ tự registration cố định** (`list(self._adapters)` filtered `supply_eligible` — KHÔNG đọc `priority` đã bị demand run mutate, ordering deterministic giữa các run) — và KHÔNG mutate `priority`/`lead_quota` trên shared adapter instances trong nhánh supply.
  - Query synthesis cho supply phải vá **cả hai** seam (pin):
    1. `_build_query_for_adapter` (planner — chỉ dùng cho preflight `/campaigns/plan`): `direction="supply"` build từ `spec.query` hoặc `supply_criteria.categories + locations`; không đọc `icp_criteria` (đã reject ở 43.1).
    2. `effective_query` trong `execute_multi_source_lead_gen` (`lead_gen_orchestrator.py:546` — đường execute thật, route `/run` truyền `query=""`): khi `direction="supply"` và `spec.query` rỗng → synthesize `categories + locations` ngay tại orchestrator (không nên masothue/muasamcong chạy query rỗng → 0 leads).
  - Đọc `direction` phải handle cả dict spec (duck-typing wrapper nhận `dict`): `spec.get("direction") if isinstance(spec, dict) else getattr(spec, "direction", "demand")` — pin test chỉ truyền object hoặc cả hai.
  - Các icp pre-filter nào chạy trên đường orchestrator phải no-op khi supply (post-filter supply xử lý riêng — story 43.3).
- **And** `direction="demand"` → resolution y hệt hiện tại (bit-for-bit — regression test pin expected adapter set cho các ICP fixture cũ, cả wrapper).
- **And** explicit `target_sources` vẫn thắng mọi auto-resolution ở cả hai direction (documented escape hatch).
- **And** supply resolution không bao giờ trả demand adapters (batdongsan/chotot/shopee/social/telegram/news/websets/job_market/vn_jobs/vietnamworks/muaban_bds) — fail-closed, có test pin "query vô nghĩa vẫn chỉ trả supply_eligible".
- **Implementation notes:** thêm nhánh direction ở đầu `_for_spec` + propagate qua `_for_campaign`; KHÔNG refactor hàm. Ước: vừa.

### Story 43.3: Post-filter supply tại persist seam + NormalizedLead `rating`/`verified`

**As a** campaign engine,
**I want** supply criteria filter chạy trên leads ngay trước `ingest_batch` (đường execute thật, không phải preview planner),
**So that** `require_tax_id`/`min_rating`/`require_verified` lọc được kết quả thật và counter filter observable được.

**Acceptance Criteria:**
- **Given** execution path `execute_and_persist`/`execute_multi_source_lead_gen` trong `lead_gen_orchestrator.py` (nơi build `lead_dicts` trước `ingest_batch` — KHÔNG phải `LeadGenPlanner`/preflight preview), **When** `direction="supply"`, **Then** post-filter chạy tại seam đó:
  - `require_tax_id=True` → drop lead thiếu `tax_id` (counter `filtered_no_tax_id`).
  - `min_rating>0` → drop khi `lead.rating` có giá trị và < min; `rating is None` → giữ lại + counter `unrated_kept` (field mới — mặc định adapters không trả).
  - `require_verified=True` → chỉ giữ `verified is True` (None → drop, strict).
  - Sparse-identity guard: supply lead phải có `company_name` hoặc `tax_id`, thiếu cả hai → drop (`filtered_sparse_identity` — ngăn merge rác vào HMAC fallback "Doanh nghiệp").
  - `outside_locations` guard: lead không match `supply_criteria.locations` → drop (`filtered_outside_locations`) — tái dùng `evaluate_hierarchical_location_match` trên `lead.city`/`address` (nhất quán với form 43.5 bắt buộc locations; masothue/muasamcong không tự lọc).
- **And** `NormalizedLead` (`adapters/base.py`) được mở rộng `rating: float|None = None` + `verified: bool|None = None` (deliverable của story này — không phải aspirational); `enterprise` adapter set `verified=True` khi record từ registry masothue; adapter khác có thể để None.
- **And** counters filter đậu trong `LeadGenOrchestratorResult`/result meta (implementer pin field chính xác — observability, không nuốt leads âm thầm).
- **And** demand path không chạy post-filter này (guard `direction=="supply"`).
- **Implementation notes:** một chỗ filter duy nhất tại persist seam; không rải vào adapters. Ước: vừa.

### Story 43.4: Lead role + visibility tagging cho supply campaign

**As a** downstream consumer (CRM/automations/outbound),
**I want** leads sinh từ supply campaign mang role `supplier` + visibility label có thể trace về campaign,
**So that** không nhầm supplier với buyer khi chạy outbound/dedup sau này.

**Acceptance Criteria:**
- **Given** supply campaign ingest qua `LeadBatchService.ingest_batch` (AD-1 funnel), **When** leads persist, **Then** `extra_metadata` mang `{"campaign_direction":"supply","lead_role":"supplier","campaign_key":<spec.name>,"visibility":<spec.visibility>}` — `campaign_key` pin = `spec.name` (không unique — documented; 2 campaign trùng tên share lineage, accepted).
- **And** `client_id` semantics không đổi (AD-4) — role không encode vào client_id.
- **And** demand campaign không ghi `lead_role` (diff tối thiểu).
- **And** `visibility="poolable"` được ghi làm declaration label trên `extra_metadata` — KHÔNG gây side-effect (test pin: poolable ≠ private ở storage, nhưng không corpus nào nhận).
- **And** accepted limitations ghi vào spec/docstring: (a) role tag là single-key last-write-wins — cùng entity qua campaign supply lẫn demand → role của lần ingest sau thắng (junction `campaign_leads(role)` deferred); (b) dedupe key `(workspace_id, value_hmac)` không chứa `tax_id` — hai pháp nhân trùng tên khác MST vẫn merge một row (mitigated: `require_tax_id` giữ tax_id của entity merge, accepted).
- **Implementation notes:** tag tại điểm orchestrator gọi ingest — không sửa `ingest_batch`. Junction table `campaign_leads(role)` ghi deferred-work. Ước: nhỏ.

### Story 43.5: FE intake "Tìm nhà cung cấp" + wire contract direction

**As a** buyer-side user,
**I want** form intake tối thiểu (cần gì / ở đâu / yêu cầu chất lượng),
**So that** tôi submit supply campaign mà không cần hiểu toàn bộ spec (§10: UI chỉ map subset).

**Acceptance Criteria:**
- **Given** campaign create flow hiện có (`from_campaign_create_input` seam), **When** thêm lựa chọn "Tìm nhà cung cấp" (supply), **Then**:
  - **Wire contract (pin):** payload chứa `direction: "supply"` + `supply_criteria: {categories, locations, min_rating, require_tax_id, require_verified}` ở **top-level** của campaign create input; `from_campaign_create_input`/`from_payload` được mở rộng đọc đúng key (dispatch: có `direction`/`supply_criteria` → nhánh supply; thiếu → demand như cũ).
  - Form hỏi: `categories` (multi-select/text), `locations`, free-text `query` (optional — feed `spec.query`), `min_rating`, `require_tax_id` (default on + ghi chú "áp dụng khi tìm pháp nhân có MST"), `require_verified`.
  - `from_campaign_create_input` nhánh supply derive `location_profile` từ `supply_criteria.locations[0]` (province đầu tiên) — giữ preflight coverage + location telemetry có nghĩa (không để `None` → mọi adapter hiện 0.6 nationwide).
  - Validation client-side khớp server (categories/locations không rỗng khi supply → hiển thị lỗi thay vì 422 thô).
- **And** demand flow hiện tại không đổi UI/UX.
- **And** sau submit: user thấy pre-flight `CampaignPlanResponse` (sources route supply-side) trước khi launch — cùng flow demand.
- **And** i18n vi/en đầy đủ.
- **Implementation notes:** reuse campaign create screens hiện có — thêm mode selector + subset fields, không build trang riêng. Ước: vừa.

### Story 43.6: E2E supply campaign — enterprise/masothue path thật

**As a** QA,
**I want** chạy supply campaign thật end-to-end trên dev,
**So that** chứng minh spec→routing→filters→persist→role-tag xuyên suốt (không chỉ unit).

**Acceptance Criteria:**
- **Given** dev stack + PAT/session auth, **When** submit `CampaignSpec{direction:"supply", supply_criteria:{categories:["nhà phân phối"], locations:["Khánh Hòa"], require_tax_id:true}}` (vertical legal-entity — KHÔNG dùng BĐS vì cá nhân không có MST), **Then** supply adapters resolve = `supply_eligible` set (enterprise + muasamcong — KHÔNG batdongsan/chotot/Maps), leads persist qua `ingest_batch` với auto-table + `extra_metadata.lead_role="supplier"` + `campaign_key`.
- **And** `require_tax_id` filter chứng minh: leads thiếu MST bị drop (counter `filtered_no_tax_id` trong result).
- **And** demand campaign regression: chạy lại campaign demand cũ → adapter set + outcome không đổi (không silent break).
- **And** joint-validation e2e: POST spec `match_mode="pool"` → 422; `direction="supply"` thiếu `supply_criteria` → 422 — không chạm orchestrator.
- **And** PAT path verify (`leads:write` scope — AI-42.4 unified seam).
- **Implementation notes:** Ước: vừa. (Runtime smoke trên dev trước khi close story, như e2e epic 42.)

### Epic 43 Non-Goals

- No `match_mode="pool"`/`hybrid` matching engine + no `corpus_scope="platform_b2b"` thực thi — gated platform phase (schema reject ở 43.1).
- No `campaign_leads` junction table, no `campaign_runs`/`campaigns` table — role/visibility sống trong `extra_metadata` (documented deviation).
- **No rate-limit/abuse guard supply** — bị cắt khỏi epic (user decision 2026-11-17): không có durable counter store nào tồn tại, fake counter tệ hơn không có. Defer đến khi có `campaign_runs` store (story riêng, platform phase).
- No buyer-intake đầy đủ (match queue, SLA auto-refund flow) — chỉ intake form tối thiểu.
- No Maps/Google-Maps adapter — adapter này chưa tồn tại trong code; "Maps" trong §10 là aspirational. Supply MVP = `enterprise` (masothue) + `muasamcong` (user decision: giữ cả hai, tender-noise được `require_tax_id` lọc).
- No BĐS/rao-vặt/B2C supply routing — vertical cá nhân không có MST, cần design riêng (shared-adapter map) — phase sau.
- No credential provisioning mới cho supply sources (dùng creds hiện có).
- No demand-side behavior change — demand path phải bit-for-bit regression-safe.
- Deferred (không ràng buộc epic này): PDPD consent pipeline cho comment-mining cá nhân, dedupe key chứa `tax_id` (blast radius AD-4 — accepted limitation 43.4), role-array cho entity dual-role.

## Epic 44: Lead Campaign Persistence — `lead_campaigns`/`campaign_runs`/`campaign_leads` (stage Productized → cầu nối Platform) `[skeleton — tech review + analyst pass 2026-11-18]`

**Goal:** Campaign trở thành durable first-class entity thay vì free-text `spec.name` — mọi launch/persist run được record vào `campaign_runs`, mọi lead attach campaign qua junction `campaign_leads(role)`, identity sống sót qua rename. Đây là unblock cho rate-limit/abuse guard (đã cắt khỏi Epic 43 vì thiếu durable counter store), recurring schedule (ScheduleConfig đang inert), per-run usage accounting, và match queue ở Platform phase.

**Nguồn:** `ux-plan-agent-experience-improvements-2026-11-16.md` §10-11 (Productized → Platform); Epic 43 non-goals hứa "junction `campaign_leads(role)` deferred" + "rate-limit guard defer đến khi có `campaign_runs` store"; retro-43 action items AI-43.3/AI-43.5. Invariants: **AD-1** (mọi lead write qua `ingest_batch` — junction insert xảy ra SAU ingest, không bypass), **AD-4** (dedupe key giữ nguyên).

**Decision đã pin (skeleton, sau review):**
- **Tên table** = `lead_campaigns` (KHÔNG `campaigns`) vì `webset_campaigns` đã chiếm namespace (`app/models/webset_campaign.py:15` — ChainLens, unrelated).
- **RLS (corrected — review F0):** `leads` ĐÃ có `ENABLE + FORCE ROW LEVEL SECURITY` từ migration 221 (tenant policy + lead-visibility policy cho multi-seat, `_create_lead_rls` :349-372) — KHÔNG phải "app-level only". → 3 tables mới BẬT tenant RLS (workspace policy, cùng pattern `_create_lead_rls`); `campaign_leads` KHÔNG replicate lead-visibility policy (membership là workspace-level metadata — documented deviation, review trong 44.1).
- **PAT:** reuse `leads:read`/`leads:write` — không thêm `campaign:*` scope (Permission enum `app/db/enums.py:393-398` giữ nguyên).
- **Opt-in bookkeeping (review F4/F10):** `execute_and_persist` có 3 callers ngoài campaign route (`orchestrator_tool.py:191`, `executor.py:86` — agent paths tự build `CampaignSpec('sales-copilot-{ws}')` với intent default BUY → spec luôn non-None). Bookkeeping CHỈ chạy khi caller truyền `campaign_run_id`/`campaign_ref` explicit — agent/ad-hoc paths không truyền → không tạo row, không ăn quota. KHÔNG suy ra từ spec.name.
- **Single run-creation seam (review F8):** một hàm `open_campaign_run(campaign_id, trigger)` duy nhất INSERT `campaign_runs` — route `/execute`, `/launch`, async task, scheduler đều đi qua nó; `execute_and_persist` NHẬN `campaign_run_id` (không tự insert khi đã có) → không double-run.
- **Serialization (review F1):** `spec_snapshot` = `spec.model_dump(mode="json")` — CampaignSpec chứa `user_id: UUID` (:164), `ScheduleConfig.start_at/end_at: datetime` (:33-35), `metadata: dict[str,Any]` (:203) → python-mode dump crash JSONB.
- **Identity uniqueness (review F2):** `lead_campaigns` `UniqueConstraint(workspace_id, name, direction)` + get-or-create = `INSERT ON CONFLICT DO NOTHING` + re-SELECT (convention `uq_leads_workspace_value_hmac` leads/main.py:46-50) — race 2 request không duplicate.
- **Lock scheme:** `hashtext` theo workspace_limits pattern (`workspace_limits/service.py:112`) — scheme mới documented, KHÔNG reuse 4+ key-space billing đang共存.
- **Implicit campaign lifecycle (analyst G1):** campaign tạo ngầm qua `/execute` (không qua `POST /campaigns`) lifecycle giống explicit — `'running'` khi run active → `'completed'` khi run xong; KHÔNG thêm giá trị enum mới (khớp FE `campaignStatusSchema` 1:1).
- **Implicit campaigns = tồn tại nhưng ẩn (party, user-approved):** `lead_campaigns.source` enum `('created'|'execute'|'api')` — `'created'` = `POST /campaigns`, `'execute'` = get-or-create ngầm qua `/execute` (UI), `'api'` = ngầm qua PAT/machine caller. List endpoint mặc định `WHERE source != 'execute'`... chính xác: default chỉ `'created'`; `?include_implicit=true` expose `'execute'`/`'api'` — FE toggle "xem auto-runs". Bookkeeping vẫn tồn tại cho dedupe/quota/reporting — chỉ hiển thị ẩn.
- **Quota-skip không im lặng (party Murat↔Mary):** scheduled skip vì quota KHÔNG tạo run row hư — `lead_campaigns.skipped_by_quota int default 0` counter++ mỗi lần skip (observable, không phình `campaign_runs`).
- **Concurrent-run guard (architect A3):** advisory lock trong `open_campaign_run` cover luôn chống 2 run `running` đồng thời cho 1 campaign — đã có run `running` → 409 (route) / skip + counter (scheduled); v1 REJECT, không queue.
- **Service placement (architect):** `app/lead_intelligence/services/campaign_service.py` — co-locate với `lead_gen_orchestrator.py`, domain campaign gom một module; orchestrator (1159 dòng, god-class watch retro-43) chỉ nhận thin hooks, bookkeeping logic sống ở service.
- **`next_run_at` materialized (architect A2):** `lead_campaigns` có cột `next_run_at timestamptz nullable` — computed khi set schedule + sau mỗi run → scheduler tick chỉ `WHERE next_run_at <= now()` (indexable, KHÔNG parse `ScheduleConfig.frequency/cron_expression` trong scan).
- **Async-celery + RLS trap (architect A4):** `launch_campaign_run` task BẮT BUỘC pattern `auto_refund_lead_task` (`phone_waterfall_worker.py:84-115`): `run_async_celery_task` + `async_session_maker` riêng + `set_request_tenant_context(workspace_id=...)` — thiếu context thì tenant RLS mới (3 bảng) chặn insert. Task KHÔNG chung `LEAD_SCRAPERS_QUEUE` và KHÔNG `time_limit=120` (dev D6 — full campaign execute vượt xa); queue + limit pin trong spec-44-2.
- **Model/enum placement (dev D1/D2):** models tại `app/models/leads/campaign.py` (composite FK→`leads` cùng package); enums `CampaignStatus`/`CampaignRunStatus`/`CampaignTrigger` trong `app/db/enums.py` (convention `Permission` :393); `campaign_leads.role` = `'buyer'`/`'supplier'` khớp y giá trị `lead_role` tag 43.4 ghi ở `lead_gen_orchestrator.py:962-994`.
- **Snapshot per-run (dev D4):** `spec_snapshot` sống trên `campaign_runs` (immutable per-run record) — KHÔNG trên `lead_campaigns`; campaign chỉ giữ `input_payload` + schedule denormalized. Kill staleness question.
- **Schedule denormalized (dev D8):** `lead_campaigns` += `schedule_frequency`/`schedule_cron`/`max_runs` scalar columns — `next_run_at` compute từ scalar, không đào JSONB.
- **async+persist combo (dev D7):** `?async=true` implies `persist=true`; `async=true&persist=false` → 422 explicit.

**DoD epic-level (analyst G3):** (a) 6 FE dead calls → 0 lỗi 404; (b) mọi persist path campaign-managed có `campaign_runs` row đúng status/stats; (c) `campaign_leads.role` là reader đầu tiên đọc được role từ junction thay vì đào `extra_metadata` JSONB — tag 43.4 từ write-only thành dữ liệu queryable.

**Code anchors đã verify (anchor-verify + review 2026-11-18):** `ingest_batch` KHÔNG nhận campaign_id; trả `accepted_lead_ids` + `lead_id_mapping` (`lead_batch_service.py:~533-544`) — junction dùng `accepted_lead_ids` làm nguồn id DUY NHẤT (lead_ids chứa cả rejected/degenerate hmac). Lead PK composite `(id, workspace_id)` → composite FK (precedent `leads/signals.py:67`). Alembic NHIỀU HEADS (mainline '250' + nhánh cũ 39/51/69/71/89/18/07582243b847) — BẮT BUỘC `alembic heads` trước migration. Supply tags 1 write site `lead_gen_orchestrator.py:962-994`; `lead_role='supplier'` zero readers. `LeadGenOrchestratorResult` (orchestrator.py:74-92) không có campaign identity field. FE `leads-api.service.ts:151-235` + `use-campaign-builder.ts:484-490` gọi 6 endpoints đang 404/dead. FE `campaignStatusSchema` = `draft|scheduled|running|paused|completed|failed` (`campaign.types.ts:4-11`) + `campaignSchema` đòi `icp_config`/`source_budget_config`/`launch_config` (shape CampaignCreateInput, `sources` min 1) — KHÁC CampaignSpec shape → cần `input_payload` + response mapper. `ScheduleConfig` (schemas.py:24-36) + `spec.metadata['launch_config']` zero consumers. Campaign path HOÀN TOÀN unbilled (review F9): `LEADS_MULTI_SOURCE_GEN` `billing_unit=None` (definition.py:20), `charge_capability` return 0, 0 callers trong lead_intelligence → `cost_micros` chỉ đếm được từ TokenUsage tagged run_id, không có charge door (chi tiết 44.4). Celery sẵn (`run_platform_scrape_task.apply_async` orchestrator.py:212; meta-scheduler `check_periodic_schedules` celery_app.py:348-356). `auto_refund_lead_task` dead task (phone_waterfall_worker.py:84). Transaction boundary (review F3): `ingest_batch`/`execute_and_persist`/`campaign_routes` đều KHÔNG commit — junction fail-open phải dùng `session.begin_nested()` SAVEPOINT, không swallow raw exception (aborted tx poison mọi query sau).

### Story 44.1: Schema + opt-in campaign identity binding — tables, run seam, junction end-to-end

**As a** platform engineer,
**I want** 3 tables campaign + một run-creation seam duy nhất + orchestrator attach khi được gọi đúng cờ,
**So that** campaign identity sống trong table durable — và agent/ad-hoc paths không bị pollute.

**Acceptance Criteria:**
- **Given** chưa có table nào, **When** tạo, **Then**:
  - `lead_campaigns` {id UUID PK, workspace_id FK→workspaces.id CASCADE, name, direction, status str default `'draft'` — **enum khớp FE `campaignStatusSchema` 1:1** {draft, scheduled, running, paused, completed, failed, archived} (review F6 — không mapping), `input_payload` JSONB nullable (raw FE payload khi create qua FE — response mapper dùng, review F7), `schedule_frequency`/`schedule_cron`/`max_runs` scalar nullable (dev D8 — denormalized, `next_run_at` compute từ đây), `next_run_at timestamptz nullable` (architect A2 — materialized schedule, scheduler đọc thẳng), `source` enum `('created'|'execute'|'api')` default `'created'` (party — implicit marker, list ẩn mặc định), `skipped_by_quota` int default 0 (party — quota-skip observable), created_by, TimestampMixin} + **`UniqueConstraint(workspace_id, name, direction)`**.
  - `campaign_runs` {id UUID PK, campaign_id FK CASCADE, workspace_id FK, status('queued'|'running'|'succeeded'|'failed'), trigger('manual'|'scheduled'|'api'), `spec_snapshot` JSONB = `model_dump(mode="json")` (dev D4 — per-run immutable record, campaign không giữ snapshot), started_at/finished_at, stats JSONB, cost_micros bigint nullable, error nullable}.
  - `campaign_leads` {campaign_id FK, run_id FK, lead_id, workspace_id, role, created_at} — composite FK `(lead_id, workspace_id)`→`leads(id, workspace_id)` + `UniqueConstraint(campaign_id, lead_id)` (run_id ghi run đầu tiên attach — pin trong migration comment).
  - Tenant RLS BẬT trên cả 3 (workspace policy, predicate copy từ migration 221 `_create_lead_rls` :349-372 — helper sống TRONG migration file đó, viết inline `CREATE POLICY ... USING (workspace_id = current_setting('app.workspace_id')::int)`; dev check setting name thật trong 221 — dev D5); `campaign_leads` không lead-visibility policy (deviation documented).
  - Index: `campaign_runs(workspace_id,campaign_id,created_at)`, `campaign_leads(campaign_id)`, `campaign_leads(lead_id,workspace_id)`, `lead_campaigns(workspace_id,status)`, `lead_campaigns(workspace_id,source)`. `alembic heads` trước, chain off mainline head; upgrade+downgrade sạch.
- **And** `open_campaign_run(campaign_id, trigger, session)` là SEAM DUY NHẤT insert `campaign_runs` — sống trong `app/lead_intelligence/services/campaign_service.py` (architect placement); mọi path khác gọi nó.
- **And** `execute_and_persist` += optional params `campaign: LeadCampaign|None` + `campaign_run_id` (opt-in — review F4/F10): chỉ khi `campaign` truyền vào mới get-or-create (ON CONFLICT DO NOTHING + re-SELECT), mở run qua `open_campaign_run` nếu `campaign_run_id` chưa có, và post-ingest insert `campaign_leads` từ **`accepted_lead_ids`** (nguồn id duy nhất — review F5) với role theo direction. **Contained** (architect A1): orchestrator chỉ gọi 1 hook `campaign_service.persist_campaign_bookkeeping(...)` — không inline logic, god-class không phình thêm. Agent callers (orchestrator_tool/executor) không truyền → behavior y hệt hôm nay, spec=None không crash.
- **And** transaction boundary pin (review F3 + architect A5): junction insert bọc `session.begin_nested()` (SAVEPOINT) — fail-open thật: junction raise → nhả SAVEPOINT, log, ingest vẫn commit được; bookkeeping KHÔNG chia abort-state với ingest. **T0 blocker cho spec-44-1** (party Murat — nếu không ai commit thật thì đây là latent prod bug, không chỉ spec question): convention repo = explicit commit ở caller (batch-ingest route có `_commit_or_recover_duplicate`-style commit, `lead_clipper_routes.py:368`; `radar.py:567`) nhưng `/campaigns/execute` grep `commit` = 0 → **task T0 của spec-44-1 = trace commit point thật qua toàn bộ call chain (kể cả inner helpers của `ingest_batch` — grep 3-file trước đây có thể miss delegate) và pin trong story spec trước khi code; nếu phát hiện leads không commit → fix kèm trong 44.1.**
- **And** dual-write extra_metadata tags (43.4) + `campaign_id` giữ nguyên; `LeadGenOrchestratorResult` += `campaign_id`/`campaign_run_id`; `persist=false` preview không tạo row nào.
- **Implementation notes:** Ước: lớn — schema + seam + opt-in binding một story vì tách ra schema không có writer.

### Story 44.2: Campaign CRUD + launch flow + async run task

**As a** FE user,
**I want** backend trả lời đúng các endpoint FE đang gọi và launch chạy async,
**So that** list/detail/pause/launch hoạt động thay vì 404, launch không block request chờ scrape.

**Acceptance Criteria:**
- **Given** FE dead calls `leads-api.service.ts:151-235` + `use-campaign-builder.ts:484-490`, **When** implement, **Then**:
  - `GET /{workspace_id}/campaigns` list (paged, filter status theo **FE enum**; **default chỉ `source='created'`** — `?include_implicit=true` expose `'execute'`/`'api'` cho FE toggle "xem auto-runs", party pin) + `GET .../{campaign_id}` detail + `GET .../{campaign_id}/runs` — `LEADS_READ`. Route ordering pin: `/presets` register TRƯỚC `/{campaign_id}` (FastAPI path precedence — review F6 liên quan).
  - `POST /{workspace_id}/campaigns` create (reuse `CampaignSpec.from_payload`; lưu `input_payload` raw + `spec_snapshot`) trả **full Campaign theo `campaignSchema`** (review F7 — mapper: ưu tiên `input_payload`, fallback reconstruct từ spec_snapshot; FE dùng `created.id`/`created.name` ngay — pin wire test conformance với `campaign.types.ts:45-56`, `sources` min 1). Trùng `(workspace_id, name, direction)` → **409 + message thân thiện** (analyst G2 — không để 500).
  - `PATCH .../{campaign_id}` name/status — `LEADS_WRITE`.
  - `POST .../{campaign_id}/launch` → `open_campaign_run(campaign_id,'api')` → `launch_campaign_run.apply_async(run_id)` → response khớp FE `launchCampaign` expectation (verify contract trong story spec — finding về 202 bị REJECTED nên FE chấp nhận run-shape, pin chính xác shape); paused → 409.
  - `launch_campaign_run` celery task — **pinned pattern** `auto_refund_lead_task` (`phone_waterfall_worker.py:84-115`, architect A4): `run_async_celery_task` wrap async body + `async_session_maker` riêng + `set_request_tenant_context(workspace_id)` (BẮT BUỘC — tenant RLS mới) → gọi `execute_and_persist(..., campaign=campaign, campaign_run_id=run_id)` — KHÔNG tự insert run thứ hai (review F8); update status/stats/finished_at + `next_run_at` recompute (nếu scheduled).
  - `/campaigns/execute` sync giữ nguyên + `?async=true` → cùng task path (open_campaign_run → apply_async → run_id); **`async=true&persist=false` → 422** (dev D7 — async implies persist); `handleSaveCampaign→createCampaign+launchCampaign` = launch flow chính thức.
- **And** PAT `leads:read`/`leads:write`; `check_workspace_access` unified seam; response = backend source-of-truth, FE sửa theo nếu lệch.
- **Implementation notes:** Ước: lớn. Không build trang list UI mới.

### Story 44.3: Recurring scheduler + rate-limit/abuse guard trên `open_campaign_run`

**As a** platform owner,
**I want** `schedule` chạy định kỳ thật + quota chặn scrape bạo lực tại một door duy nhất,
**So that** ScheduleConfig có consumer đầu tiên và guard Epic-43-đã-cắt enforce trên mọi launch path miễn phí.

**Acceptance Criteria:**
- **Given** `ScheduleConfig` (schemas.py:24-36) + celery beat sẵn, **When** implement, **Then**:
  - MỘT meta-scheduler beat entry (pattern `check_periodic_schedules`, celery_app.py:348-356) quét `lead_campaigns WHERE next_run_at <= now()` (architect A2 — không parse schedule mỗi tick) → `open_campaign_run(trigger='scheduled')` → `launch_campaign_run.apply_async` — KHÔNG beat per-campaign; campaign.status 'scheduled'↔'running'/'completed' cập nhật theo lifecycle (khớp FE enum).
  - `max_runs` enforce bằng count `campaign_runs`; stale-run reaper cùng tick: `running` quá threshold → `failed`.
  - `spec.metadata['launch_config']` decision pin trong spec story: wire `auto_start` hoặc drop khỏi contract.
- **And** quota check nằm TRONG `open_campaign_run` (single door — review F8/F10: cover manual + scheduled + async + agent-managed nếu sau này opt-in): rule pin trong spec (đề xuất analyst: **N=10 runs/campaign/day + M=500 leads/workspace/day** — conservative, tune sau; đếm qua `campaign_leads` join theo window — pin nguồn đếm); check + insert trong MỘT transaction + advisory lock `hashtext('campaign_run', campaign_id)` (campaign đã tồn tại → key ổn định); vượt → 429 + detail (route) / skip + **`skipped_by_quota` counter++ trên campaign** (party — observable, không run row hư); không charge, không run row.
- **And** opt-in bookkeeping nghĩa agent paths KHÔNG ăn quota (không qua `open_campaign_run`) — pin regression test "agent call không tạo run, không bị throttle".
- **Implementation notes:** Ước: lớn.

### Story 44.4: Per-run usage accounting (`cost_micros` từ TokenUsage) + vertical #2 proof e2e

**As a** PM/QA/finance,
**I want** mỗi run ghi usage thật + vertical thứ hai chạy xuyên pipeline persisted,
**So that** accounting có per-run granularity (dù chưa bill) và model chứng minh generalize.

**Acceptance Criteria:**
- **Given** campaign path unbilled (review F9 — `billing_unit=None`, không charge door), **When** run chạy, **Then** `campaign_runs.cost_micros` = tổng TokenUsage rows ghi trong run (attach `campaign_run_id` qua `call_details` JSON tại `record_token_usage`, token_tracking_service.py:581 — pin chính xác propagation: run-scoped context hoặc caller truyền); scrape-only run → `cost_micros=0` là giá trị ĐÚNG (documented — usage, không phải charge).
- **And** payer semantics `_resolve_workspace_owner`; failed run ghi usage đã phát sinh trước khi fail.
- **And** e2e vertical #2 (đề xuất TMĐT supply — legal-entity MST path qua supply_eligible enterprise+muasamcong): `POST /campaigns` → launch → run record → `campaign_leads` role đúng → list/detail history; rename → campaign_id không đổi; re-launch → run mới, không duplicate membership; demand regression cũng có run + junction.
- **And** evidence → test-summary + retro input.
- **Implementation notes:** Ước: vừa. `auto_refund_lead_task` vẫn dead-producer (deferred); charge_capability door cho campaign path = Platform design, không phải epic này.

**Test targets (dev pin):** `tests/unit/services/test_campaign_service.py` (44.1 — `open_campaign_run`, quota hook, get-or-create race) + `tests/unit/lead_intelligence/test_campaign_binding.py` (44.1 — opt-in, agent-path pollution regression, junction `accepted_lead_ids`) + `tests/unit/routes/test_campaign_crud_routes.py` + wire-contract test vs `campaign.types.ts` (44.2 — response shape `campaignSchema`, status enum, 409/422) + `tests/unit/tasks/test_campaign_scheduler.py` (44.3 — `next_run_at` tick, concurrent-run guard, quota 429/skip) + `tests/integration/campaigns/test_campaign_e2e.py` (44.4 — vertical #2, PAT thật, run + junction + rename/relaunch).

### Epic 44 Non-Goals

- No `match_mode="pool"` matching / `corpus_scope="platform_b2b"` — vẫn gated Platform.
- No `campaign:*` PAT scope — reuse `leads:read`/`leads:write`.
- No lead-visibility RLS replication trên `campaign_leads` — tenant RLS only (documented deviation).
- No merge alembic heads cũ — chỉ chain off mainline head.
- No charge_capability door / billing design cho campaign path — `cost_micros` là usage accounting từ TokenUsage; charge per run/lead là pricing decision Platform (review F9).
- No SLA auto-refund async — `auto_refund_lead_task` vẫn dead-producer.
- No campaign list/history UI page mới — endpoints sống + FE dead path wire.
- No dedupe-key chứa tax_id, no role-array dual-role (deferred Epic 43).
- No backfill `campaign_leads` cho leads cũ — forward-only.
- No PDPD consent pipeline, no B2C supply routing, no Maps adapter.
- `launch_config` wire-or-drop = decision trong 44.3.

## Epic 45: Campaign Productization — list/detail UI + lifecycle + schedule (Productized, FE-led) [skeleton — tech review 4-lens applied 2026-11-18]

**Goal:** Epic 44 ship backend persistence nhưng "headless" — list/detail page chưa tồn tại (`leads/campaigns/` chỉ có `new/`; `listCampaigns`/`getCampaign`/`pauseCampaign`/`updateCampaign` zero call sites ngoài `use-campaign-builder.ts`), và một lớp wire drift FE↔backend chưa ai nối. Epic này sống hóa surface: contract reconcile + list page + detail/run-history + lifecycle actions + schedule editor + browser e2e.

**Wire-contract gaps đã verify (review 4-lens, 12/12 CONFIRMED):**
- **G-1 [backend]** `CampaignUpdateRequest` chỉ name+status (`campaign_routes.py:65-70`, PATCH :474-534) — `schedule_frequency`/`schedule_cron`/`max_runs` (`campaigns.py:67-69`) unreachable qua API → `status='scheduled'` + `next_run_at=None` tick vô hình (`campaign_tasks.py:173-183`). Vá: PATCH += 3 fields + **recompute `next_run_at` cả khi đổi schedule fields lẫn status** (hiện chỉ recompute khi đổi status → stale bug) + cron invalid → 422 + `status='scheduled'` không có schedule → **422** ("Cần đặt lịch trước"). POST create: map `launch_config.schedule_type='recurring'` + `cron_expression`/`start_time` → schedule_* scalars — builder "recurring" hiện lưu vào `input_payload` nhưng không wire (**dead-on-arrival**, `campaign_service.py:81-97`); decision: **WIRE** (một nguồn truth = schedule_* scalars; `launch_config` chỉ là input).
- **G-2 [FE]** `campaignStatusSchema` thiếu `'archived'` (`campaign.types.ts:4`) — FE += enum value. (Runtime hôm nay chỉ console-error vì `base-api.service.ts:305-333` dùng `safeParse` trả raw — KHÔNG throw; sửa lại premise: save flow không hỏng crash, nhưng type-unsafe + toast mơ hồ.)
- **G-3 [FE]** `launchCampaign` (`leads-api.service.ts:232-235`) parse `campaignSchema` nhưng backend trả run-shape `{id, campaign_id, status, trigger}` (`:601-606` — thiếu cả started_at/finished_at/stats/cost_micros/error). FE += `campaignRunSchema` (fields optional trừ id/campaign_id/status/trigger) + đổi return type; backend `_run_to_response` (:311-320) += `stats`/`cost_micros`/`error` (model đã có cột — response chỉ cần expose).
- **G-4 [FE] (mới)** `listCampaigns` gửi `limit`/`offset` nhưng backend đọc `page`/`page_size` (`campaign_routes.py:341-360`) → **pagination âm thầm bị bỏ qua**; + thiếu param `include_implicit` → toggle 45.1 không gọi được. Sửa param names + thêm `include_implicit?: boolean`.
- **G-5 [backend]** `campaign_to_response` (:481-504) thiếu `direction`/`source`/`next_run_at`/`schedule_*`/`skipped_by_quota`/`supply_criteria` — FE `campaignSchema` cũng thiếu các field này (`campaign.types.ts:89`) → detail page 45.2 render theo direction + supply_criteria + next_run_at **không có contract**. Vá: backend mapper += fields; FE `campaignSchema` += `direction`, `supply_criteria?`, `source?`, `next_run_at?`, `schedule_*?`, `skipped_by_quota?`, `last_run_at?` (backend đã trả nhưng schema thiếu).
- **G-6 [backend]** archived transitions **không** được pin: `_USER_SETTABLE_STATUSES` (:57-62) cho phép archived→scheduled tự do — vá guard `archived` → khác → 422 (claim "đã pin" trong draft đầu là sai).
- **Minor pins:** `campaignUpdateInputSchema` (FE) rộng hơn PATCH backend — reconcile trong 45.1. Resume semantics: không có resume endpoint và PATCH không set được `running` — **Resume = PATCH status='scheduled'** (yêu cầu đã có schedule; không có → UI disable + gợi Launch). 429 quota: reason hiện trong `detail` string (`campaign_service.py:48-66`) — FE hiển thị detail text, backend optionally += `quota_reason` machine-readable (nice-to-have). List mapper N+1 (2 query/campaign, `:521`) — chấp nhận v1, note. `updated_at = created_at` placeholder — note. Nav flat: entry "Chiến dịch" top-level; `isLeadsActive` endsWith cần xử lý để highlight `/leads/campaigns` (`LayoutDataProvider.tsx:309`). i18n parity test cover `leads.*` en/vi — key mới phải đồng bộ cả 2 file (`tests/leads/i18n-parity.test.ts:14`). e2e: Playwright sẵn, convention port **:8000** không phải :4445 (`playwright.config.ts:38,101` — auth storageState + helper token có sẵn).

### Story 45.1: Wire-contract reconcile + Campaign list page

**As a** user,
**I want** xem danh sách campaign của workspace với trạng thái/số leads/run gần nhất,
**So that** tôi biết workspace có những campaign nào và trạng thái từng cái.

**Acceptance Criteria:**
- **Given** `campaign.types.ts` + `leads-api.service.ts`, **When** reconcile, **Then**: `campaignStatusSchema` += `'archived'`; `campaignSchema` += `direction`, `source`, `next_run_at`, `schedule_frequency?`, `schedule_cron?`, `max_runs?`, `skipped_by_quota?`, `last_run_at?`, `supply_criteria?`; thêm `campaignRunSchema` (id/campaign_id/status/trigger bắt buộc, còn lại optional); `launchCampaign` return type → `CampaignRun`; `listCampaigns` gửi `page`/`page_size` + `include_implicit?`; `campaignUpdateInputSchema` thu về khớp PATCH backend (name/status/schedule_* sau 45.3 — giữ optional, service lọc field thừa).
- **And** backend: `campaign_to_response` += `direction`/`source`/`next_run_at`/`schedule_*`/`skipped_by_quota`/`supply_criteria` (từ `input_payload` nếu supply, fallback spec_snapshot); `_run_to_response` += `stats`/`cost_micros`/`error`.
- **Given** trang `leads/campaigns/page.tsx` (mới), **When** load, **Then** bảng paged `page`/`page_size`: name, status badge (đủ 7 value), direction label, collected_leads_count, last_run_at, created_at; empty state CTA "Tạo chiến dịch"; row → detail. Toggle "Hiện auto-runs" → `include_implicit=true`.
- **And** nav entry "Chiến dịch" trong leads section + active-highlight đúng path `/leads/campaigns` (kể cả `/new`, `/[id]`).
- **And** save-flow regression: `handleSaveCampaign` create→launch dùng `CampaignRun` return; launch fail → campaign đã tạo vẫn giữ + toast phân biệt "tạo OK, launch lỗi" (hiện toast mơ hồ).
- **And** i18n: key mới đồng bộ en+vi (parity test pass).
- **Implementation notes:** Ước: vừa.

### Story 45.2: Campaign detail + run history page (incl. campaign→leads surface)

**As a** user,
**I want** mở một campaign xem config + lịch sử run + leads mà campaign đã tạo ra,
**So that** tôi hiểu campaign đã chạy thế nào và sinh leads nào.

**Acceptance Criteria:**
- **Given** `leads/campaigns/[campaign_id]/page.tsx` (mới), **When** load, **Then** header: name (inline rename qua PATCH), status badge, direction, source label, next_run_at khi scheduled, skipped_by_quota>0 badge; section config readonly: demand → icp_config/source_budget_config; supply → supply_criteria render đúng.
- **And** run history table paged (mới nhất trước): status, trigger (manual/scheduled/api), started/finished/duration, stats (total_deduplicated + supply counters), cost_micros (label "usage" — không bill), error khi failed.
- **And** **NEW** `GET /campaigns/{id}/leads` backend endpoint (paged join `campaign_leads` → leads, trả lead fields cơ bản + `role` + `created_at`) + UI section/tab "Leads" danh sách paged; row lead → lead detail nếu có route sẵn, không thì render readonly. (Junction `campaign_leads` hiện zero reader — đây là consumer đầu tiên.)
- **And** 404/403 state rõ ràng.
- **Implementation notes:** Ước: vừa→lớn (1 endpoint backend mới).

### Story 45.3: Lifecycle actions + schedule editor (backend PATCH mở rộng)

**As a** user,
**I want** launch/pause/resume/archive campaign và đặt lịch định kỳ từ UI,
**So that** campaign vận hành không cần gọi API tay.

**Acceptance Criteria:**
- **Given** backend, **When** vá, **Then**: `CampaignUpdateRequest` += `schedule_frequency ∈ {hourly,daily,weekly,monthly}|null`, `schedule_cron`, `max_runs`; recompute `next_run_at` khi đổi status HOẶC schedule fields; `status='scheduled'` không schedule → 422; cron invalid → 422; `archived`→khác → **422** (guard mới); POST create map `launch_config.schedule_type='recurring'` → `schedule_cron`/`frequency` + `max_runs` nếu có.
- **And** UI detail page: actions theo status — draft/scheduled → Launch + Schedule; running → Pause; paused → **Resume (PATCH 'scheduled', disable khi không có schedule + tooltip gợi Launch)** + Archive; completed/failed → Re-run (launch) + Archive. Confirm modal launch/archive; `isSubmitting`+Loader2 convention (`LaunchScheduleStep.tsx:255`).
- **And** schedule editor (drawer/modal): frequency hoặc cron (client-validate cơ bản + 422 server), max_runs optional, `next_run_at` preview.
- **And** quota UX: 429 → toast hiển thị `detail` từ server; backend += `quota_reason` (`runs_per_day`|`workspace_leads_per_day`) trong error payload nếu dễ (nice-to-have).
- **And** archived UI: badge + filter; action buttons disable.
- **Implementation notes:** Ước: vừa→lớn (cross-stack).

### Story 45.4: E2E browser + ops verify (save/launch/list/schedule flow)

**As a** PM/QA,
**I want** toàn flow create→launch→list→detail→schedule chạy e2e trên browser thật + worker/beat thật,
**So that** campaign surface được chứng minh end-user và scheduler production path hoạt động.

**Acceptance Criteria:**
- **Given** dev stack (backend **:8000** convention `playwright.config.ts:38`, FE), **When** e2e Playwright (storageState + token helper có sẵn), **Then** pass: tạo campaign demand → save → list → detail + run history → leads section → pause → resume(scheduled) → set daily schedule → next_run_at hiển thị → archive → list filter.
- **And** supply e2e: builder supply → save → detail render supply_criteria → launch → run stats có supply counters.
- **And** `include_implicit` e2e: `/execute` ngoài UI → implicit ẩn default, hiện khi toggle.
- **And** **AI-44.2 carry-in**: celery worker consume `nowing.campaigns` + beat `check-campaign-schedules` tick thật trên dev (schedule 1 campaign daily → quan sát run 'scheduled' tự tạo hoặc log tick; nếu worker/beat không chạy được dev thì ghi blocker + verify bằng invoke task trực tiếp).
- **And** regression: double-click save không double-create.
- **Implementation notes:** Ước: vừa. Evidence → test-summary.

### Epic 45 Non-Goals

- No `match_mode="pool"` / `corpus_scope="platform_b2b"` — Platform epic.
- No edit-spec sau create (PATCH chỉ name/status/schedule_*); no delete campaign (archive thay thế — delete chưa có API, cân nhắc epic sau); no duplicate/clone (chưa có nhu cầu — ghi rõ).
- No charge/billing UI cho `cost_micros` — usage display only.
- No `campaign:*` PAT scope. No `automations/campaigns` (sequences). No `webset_campaigns`.
- No real-time run progress streaming, no bulk actions, no export list, no PDPD.
- No optimize N+1 list mapper v1 — note known-limitation.
## Epic 46: Platform Match Queue — `platform_corpus` + `match_mode='pool'` + pay-per-match (Platform stage) [skeleton — tech 4-lens 12 + analyst 8 + architect 7 + dev 10 findings, 2026-11-18]

**Goal.** Mở 3 inert labels của Epic 43 thành pipeline thật — end-to-end. B2B business-public entities `visibility='poolable'` vật liệu hóa vào corpus dùng chung (`platform_b2b`); campaign `match_mode='pool'|'hybrid'` query corpus thay vì (hoặc cùng) scrape; match deliver về workspace buyer dưới dạng lead + `campaign_matches` row; charge **pay-per-match có SLA** (ux-plan §9: monetize seller side, buyer side = inventory free intake). Buyer intake KHÔNG phải form riêng — §10 đã chốt: nó là `CampaignSpec(direction='supply')`, UI intake chỉ map vào subset.

**Pinned anchors (đã verify 3-lens workflow 2026-11-18 + 4-lens review).**
- Validator gate: `schemas.py:260-268` (`_validate_direction_consistency` reject `match_mode!='mine'`, `corpus_scope!='workspace'` — "platform phase") + FE-shape gate `from_campaign_create_input:295-302` (reject cả 3 fields). `visibility='poolable'` đã accept sẵn (inert, chảy vào `extra_metadata`, test pin `test_supply_role_tagging.py:204-210`). Hardcode tests cần cập nhật: `test_campaign_spec_direction.py:81-99`,`:289-295`; `test_supply_wire_contract.py:281-288`; e2e `test_supply_campaign_e2e.py:345-360` (assert pool→422 — phải đổi sang assert success/behavior).
- Không cần migration cho labels: `match_mode`/`corpus_scope`/`visibility` persist qua `input_payload` + `campaign_runs.spec_snapshot` JSONB (models/campaigns.py:66,131-132). `lead_campaigns` có `direction` col (:60).
- `match_mode`/`corpus_scope` hiện 0 production readers; `visibility` đọc orchestrator :1096-1105 **nhưng chỉ trong nhánh `direction=='supply'`** (supply_tags gate :1090) — demand leads không mang tag → materialization đọc `spec.visibility` TRỰC TIẾP, không qua extra_metadata (review C2).
- **RLS strategy CHỐT: `platform_corpus` non-RLS platform-scoped** (precedent `webset_campaigns`) — `app.internal_service` GUC bypass BỊ LOẠI: `set_config(..., true)` = SET LOCAL, set giữa request session sẽ leak RLS-bypass sang mọi query tiếp theo trong cùng transaction (review C4; precedent `runs.py:282`/`admin_agent_registry_routes.py:32` chỉ an toàn vì tx riêng + 1 statement). Discipline: chỉ `CorpusQueryService` đọc/ghi `platform_corpus` — single access point.
- `campaign_matches` = tenant-scoped bình thường: RLS predicate `buyer_workspace_id` (pattern 251); `platform_corpus` non-RLS — hai bảng hai chế độ khác nhau, pin rõ.
- Matching infra: `leads.embedding` Vector(1536), HNSW cosine, `op('<=>')` precedent; scorer `LeadScoringService.score` = fit-only; dedup `EntityDeduplicationService.compute_cluster_keys` reusable.
- `campaign_leads` KHÔNG host được cross-ws match (composite FK + FORCE RLS) — `campaign_matches` là bảng riêng bắt buộc.
- Billing: `charge_capability` CHỈ fire tại 4 capability doors (`async_runner.py:144`, `access/rest.py:349`, `access/agent.py:512`, `revalidation_service.py:225`) — match delivery trong orchestrator/celery KHÔNG qua door → **charge seam mới** `bill_match_delivery` ghi ledger trực tiếp (precedent `_charge_web_crawl` billing.py:422-447: audit row TRƯỚC debit) + config key `MATCH_DELIVERY_MICROS_PER_MATCH` (review C7 — đừng thêm BillingUnit rồi quên `_PLATFORM_RATE_KEYS` → silent-free).
- `auto_refund_lead_task` KHÔNG reuse được: `auto_refund_lead` (billing_service.py:118) hard-require PhoneWaterfallLog status success/refunded (:131-159), refund = log.cost_micros, event_entity_type='contact_enrichment' — match không có waterfall → task mới `auto_refund_match_task` + `BillingService.auto_refund_match` (review C8). `REFUND_SLA_HOURS=24` precedent; cap accounting RIÊNG cho match events.
- Notification: `NotificationService.create_notification` generic (14 Literal types). PAT: `KNOWN_PAT_SCOPES` auto từ Permission enum.
- Quota gap: Epic 44.3 chỉ cover campaign_runs/campaign_leads — cross-ws corpus queries chưa có guard (46.4).

**Ma trận AD-5 mới (chốt sau review):** `match_mode in {pool,hybrid}` ⇒ `corpus_scope='platform_b2b'` bắt buộc. `visibility='poolable'` độc lập với match_mode VÀ direction — `demand`+`poolable` HỢP LỆ (đây là đường duy nhất đưa `buyer`-side entities vào corpus — review C2). `private`+`pool` (không góp nhưng query) = CHO PHÉP v1 (fairness enforce qua quota 46.4, không schema-reject — analyst G8). `platform_b2b`+`mine`+`poolable` = contribute-only hợp lệ; **`platform_b2b`+`mine`+`private` = no-op config → 422 fail-fast** (analyst G7: scope đã chọn nhưng không query không contribute = bug config).

**Corpus entity model (chốt):** `platform_corpus` non-RLS; **`entity_side ∈ {'buyer','supplier'}`** suy từ direction campaign (`demand`→'buyer', `supply`→'supplier') — thống nhất vocabulary với `campaign_leads.role` 'buyer'/'supplier' Epic 43.4 (analyst G3: 'buyer_intent' bỏ — lead là candidate, không có declared intent); chỉ B2B business-public — B2B gate tại materialization (pin: `company_name` + (`tax_id` HOẶC `domain` HOẶC `verified=true`) — tax_id-only sẽ starve corpus như bài học muasamcong, analyst G8); `status ('active'|'tombstoned')` cho takedown (review C10); dedup cross-ws qua entity hash (tax_id ưu tiên, fallback phone/email-hash+domain cluster); `source_workspace_id` **internal-only, không lộ API — chốt** (lộ nguồn = lộ campaign activity đối thủ, analyst G8); `source_lead_ref` soft ref NO hard FK. **Whitelist materialization (analyst G5): chỉ entity-level fields** (company_name, tax_id, domain, phone/email hash, categories, locations, rating, verified, attributes JSONB sạch) — KHÔNG `contact_name`/personal fields (B2B entity ≠ người thật trong entity).

### Story 46.1 — `platform_corpus` table + materialization seam
- [ ] Model `app/models/platform_corpus.py` mới + re-export `app/models/__init__.py`; enums `CorpusEntitySide`/`CorpusStatus` trong `app/db/enums.py` (dev D1/D2). Migration `253_platform_corpus` (chain off head `252`; `alembic heads` trước; comment "intentionally NO RLS" + nosemgrep note — dev D10).
- [ ] New table `platform_corpus` (non-RLS platform-scoped — webset_campaigns precedent): `{id UUID PK, entity_side ('buyer'|'supplier'), status ('active'|'tombstoned') default 'active', canonical keys (tax_id NULL, phone_hash/email_hash NULL, domain NULL), categories[], locations[], rating float NULL, verified bool NULL, attributes JSONB — WHITELIST entity-level fields only, KHÔNG contact_name/personal fields (analyst G5), source_workspace_id, source_lead_id, source_lead_workspace_id (soft ref composite, NO FK), first_seen_at, last_seen_at, embedding Vector(1536) NULL — cột có sẵn nhưng v1 KHÔNG populate}`; index `(entity_side, status)`, partial index tax_id `WHERE tax_id IS NOT NULL`, cột stored `dedup_key String NOT NULL` + `UniqueConstraint('dedup_key')` — formula deterministic (architect A3): `dedup_key = 'tax:'+tax_id | 'dom:'+domain | 'ph:'+phone_hash | 'em:'+email_hash` theo thứ tự ưu tiên, compute app-side trong materialize fn (dev D3 — không generated column); `ON CONFLICT (dedup_key)` refresh `last_seen_at`+`attributes` (last-writer-wins); `delivered_count` int default 0 (architect A2 metric).
- [ ] Materialization seam CHỐT — trong orchestrator, ngay sau `ingest_batch` thành công (review C1): điểm này có đủ `list[NormalizedLead]` (rating/verified/tax_id — review C3: lead_dicts/leads table KHÔNG có rating/verified) + `campaign_spec` (đọc `spec.visibility` trực tiếp — review C2: không phụ thuộc extra_metadata tag chỉ-supply) + `summary['accepted_lead_ids']`. Điều kiện: `spec.visibility=='poolable'` AND B2B gate AND lead ∈ accepted. Upsert ON CONFLICT (entity hash) DO UPDATE `last_seen_at`+attributes.
- [ ] Failure semantics: FAIL-OPEN giống junction precedent (`begin_nested` SAVEPOINT) — corpus upsert lỗi không được rollback ingest; counter `corpus_upsert_failed` trong run stats (review C1). **Bulk upsert 1 statement `INSERT ... ON CONFLICT` cho cả batch, không per-lead statement** (architect A7). `corpus_service.py` sở hữu CẢ writes (`materialize_poolable_entities`) LẪN reads (`CorpusQueryService` 46.2) — 1 module 1 owner.
- [ ] Quota/abuse lớp 1: poolable-contribute chỉ qua campaign-managed path.
- [ ] Tests: materialize pass/block matrix (B2B yes/no, poolable yes/no, direction demand+supply); dedup upsert idempotent + `last_seen_at` refresh; corpus row không lộ B2C; upsert-fail không ảnh hưởng ingest.

### Story 46.2 — `match_mode='pool'|'hybrid'` routing + corpus query
- [ ] Validator mở theo ma trận đã chốt (trên); update tất cả hardcoded tests (danh sách ở anchors).
- [ ] `CorpusQueryService` (module mới `app/lead_intelligence/services/corpus_service.py`): non-RLS table nên dùng session bình thường — KHÔNG cần `internal_service` GUC (review C4); filter `status='active'` luôn (tombstoned invisible — C10) **+ freshness `last_seen_at > now() - CORPUS_FRESHNESS_DAYS` (default 90, config — architect A5: corpus không tự hết hạn)**; criteria THEO DIRECTION (review C6): `demand`+pool → query `entity_side='buyer'` derive từ `icp_criteria` (industries/locations); `supply`+pool → query `entity_side='supplier'` theo `supply_criteria` (categories/locations/min_rating/require_verified — lọc tại QUERY-TIME bằng SQL WHERE + `.overlap(list)` cho ARRAY categories/locations — dev D5: không filter in-Python). Embedding-optional: v1 structured-only (không populate embedding ở 46.1 → không query được → pin rõ).
- [ ] Execute path seam CHỐT (review C5): `match_mode='pool'` → corpus fetch NGAY sau derive campaign params (~orchestrator :660) TRƯỚC `resolve_adapters` — né early-return 'degraded' :661-672; synth `NormalizedLead` từ corpus rows — `source='platform_corpus'`, `extra_metadata={'origin':'corpus','corpus_id':str(id)}`, KHÔNG copy `source_workspace_id` (dev D6); skip hẳn adapter loop. `'hybrid'` → extend `all_normalized_leads` TRƯỚC `total_discovered = len(...)` (:762) để dedup/counters đúng — **stats counter `corpus_leads`** riêng để phân biệt nguồn (architect A6).
- [ ] Corpus-origin leads **SKIP `_score_and_enrich`** (micro-LLM + ConfidenceGate — corpus entities đã B2B-gated, không tốn LLM spend lại — review C5); vẫn qua `_apply_supply_post_filter` khi direction='supply' (guard direction-scoped đã đúng — C6).
- [ ] Junction `campaign_leads` += role `'matched_buyer'`/`'matched_supplier'` cho corpus-origin (phân biệt mined) — caller phân biệt qua `extra_metadata['origin']`.
- [ ] FE contract += 3 fields (create-input + campaignSchema); builder selector `match_mode` (default 'mine'; `pool`/`hybrid` chỉ enable khi `corpus_scope='platform_b2b'`); `from_campaign_create_input` mở gate.
- [ ] Tests: truth-table đủ matrix mới (incl. demand+poolable valid, private+pool valid); pool-only run 0 adapters không degraded; hybrid dedup; corpus leads skip enrichment; role tags; wire contract.

### Story 46.3 — `campaign_matches` queue + delivery + charge-per-match
- [ ] New table `campaign_matches` `{id, buyer_campaign_id FK→lead_campaigns, buyer_workspace_id (RLS predicate — pattern 251), run_id FK NULL, corpus_id FK→platform_corpus, entity_side, status ('matched'|'delivered'|'failed'|'rejected'|'refunded' — 'failed' cho delivery error, review C11), delivered_lead_id, matched_at, delivered_at, cost_micros bigint, refund_reason, attributes JSONB}`; **partial unique index** `uq_campaign_matches_active (buyer_campaign_id, corpus_id) WHERE status != 'failed'` (review C9+C11): entity matched/billed 1 lần/vòng đời campaign — re-run chỉ deliver entities MỚI (incremental billing, đúng semantics pay-per-match); `failed` giải phóng slot để retry ở run sau; `refunded`/`rejected` vẫn chặn re-deliver (không ship lại data đã bị refund/reject).
- [ ] Model `CampaignMatch` vào `app/models/campaigns.py` + enum `CampaignMatchStatus`/`MatchRefundReason` trong `app/db/enums.py` (dev D1/D2); migration `254_campaign_matches` tenant RLS predicate trên `buyer_workspace_id` (pattern 251 — dev D10).
- [ ] Match writer seam: corpus hits ghi `campaign_matches` status='matched' trong cùng run; deliver (ingest_batch vào buyer ws) → 'delivered' + `delivered_lead_id`; delivery throw → 'failed' (retry tự nhiên qua partial unique ở run sau — không cần reaper riêng v1). **Delivery order pin (dev D4): bulk `ingest_batch` 1 lần cho mọi matched entities → map `accepted_lead_ids` → SAU ĐÓ per-entity savepoint {match row, charge, junction}; charge-fail → match 'failed' + lead vẫn ở buyer ws + counter `unbilled_deliveries` (documented trade-off — không rollback lead).** **Atomicity per entity (architect A1): mỗi entity wrap `session.begin_nested()` riêng cho {ingest, match row, charge, junction} — fail → release + log + counter `delivery_failed` + tiếp entity sau (không fail cả run). Lead exclusivity v1 = NON-EXCLUSIVE (architect A2): cùng corpus entity deliver được cho nhiều buyer ws/campaigns — `delivered_count` trên corpus row +1 mỗi delivery; exclusive matching = Platform sau.**
- [ ] Charge seam: `bill_match_delivery(session, workspace_id, match_id, micros)` mới trong billing service (precedent `_charge_web_crawl` billing.py:422-447 — ghi BillingEvent audit TRƯỚC debit + `wallet_credit.apply_debit` + spend cap check); `MATCH_DELIVERY_MICROS_PER_MATCH` config đọc live; `cost_micros` lưu `campaign_matches` + rollup `campaign_runs.cost_micros`; token tag `match_id` qua contextvar pattern. **Charge scope theo direction (analyst G1 — ux-plan §9 "monetize seller side, buyer = free intake"): v1 CHỈ charge `direction='demand'` matches; `direction='supply'` matches free** (subsidize buyer-intent inventory cold-start). **Dedup-billing guard (analyst G2): chỉ bill khi ingest produce lead MỚI — nếu `ingest_batch` dedupe trong buyer ws (key `(workspace_id, value_hmac)`) → `cost_micros=0` + counter `deduped_matches`, KHÔNG charge cho dup trong chính ws buyer.** Rollout flag (analyst G6): `MATCH_DELIVERY_MICROS_PER_MATCH` default **0** cho tới khi 46.4 refund path ship (seam sẵn, giá 0 — tránh charge mà chưa có SLA remedy).
- [ ] Notification: `NotificationType` += `'match_delivered'`. PAT: `Permission` += `MATCHES_READ`; `GET /campaigns/{id}/matches` list (page + status filter) — reader đầu tiên. `campaign_to_response` += `match_mode`/`corpus_scope`/`visibility` qua input_payload → spec_snapshot fallback (precedent supply_criteria 45.1 — dev D9).
- [ ] Tests: match lifecycle matched→delivered/failed; partial unique (failed frees slot, delivered blocks); charge ledger row + audit trước debit; 0-match run cost 0; notification; PAT scope enforce.

### Story 46.4 — SLA auto-refund + corpus takedown + abuse guard
- [ ] Task mới `auto_refund_match_task` (pattern `phone_waterfall_worker.py:84-115`: `run_async_celery_task` + `async_session_maker` + `set_request_tenant_context` — **pin `workspace_id=buyer_workspace_id` vì `campaign_matches` buyer-ws RLS'd, thiếu tenant ctx thì mọi write bị block** — architect A4) + `BillingService.auto_refund_match(workspace_id, match_id, user_id, reason)`: lock `campaign_matches` row FOR UPDATE, refund đúng `match.cost_micros`, status='refunded' + `refund_reason`, BillingEvent event_type mới + cap accounting RIÊNG (AD-110 scoped) — review C8: `auto_refund_lead_task` không reuse được (hard-require PhoneWaterfallLog).
- [ ] Refund window `MATCH_REFUND_SLA_HOURS` **default 72** (analyst G4: 24h là precedent machine-detected telco codes; match quality cần NGƯỜI verify → 72h) + `refund_reason` enum `{invalid_contact, not_matching_criteria, duplicate, tombstoned}` — nền SLA quantitative (§9 Murat); producer = `POST /{ws}/campaigns/{id}/matches/{match_id}/report-invalid` — **endpoint ship TRONG 46.4** cùng task (dev D7: backend pair; 46.5 chỉ wire nút FE).
- [ ] Corpus takedown (review C10 — PDPD erasure in-scope): hook vào lead-deletion + workspace-deletion/offboard paths → `platform_corpus.status='tombstoned'` theo `source_lead_id`/`source_workspace_id`; `CorpusQueryService` filter tombstoned (đã pin 46.2); matches 'matched'/'delivered' trỏ entity tombstoned → auto-'rejected' + refund nếu đã charge.
- [ ] Corpus abuse guard: rate-limit corpus queries per workspace — constants `CORPUS_QUERIES_PER_WS_PER_DAY` (pattern quota Epic 44.3 trong campaign_service, hoặc `rate_limiter.py`) — cross-ws query không được là đường vòng build DB đối thủ (§10 abuse guard); contribution stats derive từ `platform_corpus.source_workspace_id` GROUP BY — free metric cho fairness pricing sau (analyst G8).
- [ ] Tests: producer→task→ledger refund đúng micros; window expiry; cap riêng không trộn; tombstone → invisible + pending matches handled; abuse quota 429.

### Story 46.5 — Match queue UI + buyer-intake subset + e2e
- [ ] FE: matches tab trong campaign detail (reuse Epic 45 patterns) — status badges (5 values incl. failed), cost_micros, report-invalid → refund seam (46.4); match_mode/corpus_scope/visibility display.
- [ ] Buyer-intake subset UI (§10): "cần gì / ở đâu / mức giá" map → `direction='supply'` + `visibility`/`match_mode` — simplified entry, có thể chỉ là preset trong builder.
- [ ] **Two-workspace fixture + shared RLS fixture** (deliverable của story — chưa tồn tại, review C12): integration conftest dùng `create_all` KHÔNG tạo RLS policies → e2e phải ENABLE+FORCE RLS thủ công cho `campaign_matches` (+ bảng liên quan) theo precedent `tests/integration/rls/test_composite_client_rls.py:79-80`; assert CẢ HAI CHIỀU: (a) corpus read được cross-ws qua CorpusQueryService, (b) ws B KHÔNG đọc được `campaign_matches` của ws A khi không set GUC.
- [ ] e2e integration (real PAT): supply `visibility='poolable'` → corpus materialize → demand `match_mode='pool'` ws khác → match row + delivered lead + charge + refund path; PDPD gate (B2C không vào corpus); scheduled re-run chỉ deliver entities mới.
- [ ] Docs/test-summary; ops verify.

### Non-Goals
- KHÔNG pool B2C personal data — PDPD hard rule, enforce tại materialization gate (B2B-only) + takedown 46.4.
- KHÔNG form buyer-intake riêng ngoài CampaignSpec (§10 chốt).
- KHÔNG đổi dedupe key `(workspace_id, value_hmac)`; KHÔNG cross-ws hard FK.
- KHÔNG dùng `internal_service` GUC bypass cho corpus reads (review C4 — non-RLS table thay thế).
- KHÔNG populate/query `platform_corpus.embedding` v1 — structured-only.
- KHÔNG charge qua `charge_capability`/BillingUnit mới — `bill_match_delivery` trực tiếp (review C7).
- KHÔNG re-bill entity đã delivered (partial unique — C9); KHÔNG retry mechanism riêng ngoài partial-unique-frees-failed (C11).
- KHÔNG pool matching cho mining real-time; KHÔNG webhook/realtime push; KHÔNG marketplace UI riêng; KHÔNG đụng `webset_campaigns`; KHÔNG PAT scope thứ hai ngoài `MATCHES_READ`.

**Open questions còn lại:** (1) corpus embedding — v2 hay cắt hẳn (v1 pinned structured-only, cột đã có); (2) `platform_b2b`+`mine`+`poolable` contribute-only — có nên reward (credit/lead quota bonus) cho contributor để khuyến khích pool? Đã chốt sau analyst pass: freeloader `private`+`pool` = allow + quota guard (G8); `source_workspace_id` = internal-only (G8); B2B gate = `company_name` + (`tax_id` OR `domain` OR `verified`) (G5/G8); charge scope = demand-only v1 (G1); SLA window = 72h (G4); no-op config `platform_b2b`+`mine`+`private` = 422 (G7).
