---
tracker_id: ""
id: "epic-workspace-billing-usage-transparency"
type: epic
title: "Workspace Billing & Usage Transparency"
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

# Workspace Billing & Usage Transparency

## Description

Token tracking, ví credit, dashboard usage, guardrail chi phí, docs/vision sync, admin UI cho global LLM model config, workspace limits, và PostHog analytics. **FRs:** FR-30, FR-31, **FR-41** *(mới)*. 8.10, 8.11, 8.12, 8.13 **done**. **Open:** 8.14 Usage & Credit Dashboard v2 — per-turn cost + auto-extract budget toggle `[ready-for-dev]` *(mới 2026-08-21 từ PRFAQ, UX-DR-PRFAQ-4; re-scope 2026-08-23 là follow-up của Story 8.3)*.

## Outcome

Token tracking, ví credit, dashboard usage, guardrail chi phí, docs/vision sync, admin UI cho global LLM model config, workspace limits, và PostHog analytics. **FRs:** FR-30, FR-31, **FR-41** *(mới)*. 8.10, 8.11, 8.12, 8.13 **done**. **Open:** 8.14 Usage & Credit Dashboard v2 — per-turn cost + auto-extract budget toggle `[ready-for-dev]` *(mới 2026-08-21 từ PRFAQ, UX-DR-PRFAQ-4; re-scope 2026-08-23 là follow-up của Story 8.3)*.

## Requirements

- R150 (parent AR-10): Docs/README/epics sync sang research-memory (Fumadocs) + CI docs-drift.
- R145 (parent AR-5): Observability + cost/turn quantification (spans extraction/recall + aggregate).
- R146 (parent AR-6): Auto-extract cost control — **DONE**: kill-switch/global + per-workspace flags, wallet pre-check, spend/budget cap, rate-limit thời gian; 59 tests passed.
- R63 (parent FR-30): Token Usage Tracking — Mỗi assistant turn ghi `TokenUsage` với `prompt_tokens`, `completion_tokens`, `total_tokens`, `cost_micros`, `model_breakdown`, `usage_type`, `thread_id`, `message_id`, `workspace_id`, `user_id`.
- R64 (parent FR-31): Credit Wallet & Purchases — `User.credit_micros_balance` và `credit_micros_reserved` là ví tín dụng. `CreditPurchase` và `PagePurchase` theo dõi Stripe; `UserIncentiveTask` thưởng credit.
- R65 (parent FR-41): Admin UI cho Global LLM Model Configuration  `[DONE — story 8-11]` — Platform admin (không phải workspace Owner/Editor/Viewer — một vai trò mới, cấp toàn hệ thống) có thể xem, thêm, sửa, xoá, bật/tắt các **global chat model** (model dùng chung cho Auto mode/toàn platform, hiện chỉ cấu hình được qua `global_llm_config.yaml` hoặc biến môi trường `GLOBAL_LLM_CONFIG_B64`) thông qua một trang settings trên web UI, **không cần** sửa file/env và restart backend.
- R86 (parent NFR-7): Usage & Credit Dashboard `[DONE]` — Dashboard tổng hợp usage/credit theo workspace, model, connector, thời gian đã được implement ở story `8-3`.
- R168 (parent RS-10): cost/turn beta trước pricing
- R163 (parent RS-5): docs-sync bắt buộc

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 8)

## Notes

- Migrated from v6 epics.md Epic 8; stories: 10.
