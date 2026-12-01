---
tracker_id: ""
id: "epic-chat-agents"
type: epic
title: "Chat & Agents"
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

# Chat & Agents

## Description

Multi-agent runtime + memory tools + research continuity. **FRs:** FR-14,15,16,17 (+4.5, 4.6). **Open:** 4.7 pointer-based tabs `[ready-for-dev]`, 4.8d chat quality LLM-as-judge `[ready-for-dev]`.

## Outcome

Multi-agent runtime + memory tools + research continuity. **FRs:** FR-14,15,16,17 (+4.5, 4.6). **Open:** 4.7 pointer-based tabs `[ready-for-dev]`, 4.8d chat quality LLM-as-judge `[ready-for-dev]`.

## Requirements

- R46 (parent FR-14): Chat Threads & Messages — Người dùng tạo thread, gửi message, nhận streaming response. Thread có `title`, `archived`, `visibility`, `workspace_id`, `created_by_id`.
- R47 (parent FR-15): Multi-agent Runtime with Tools `[BUILT — DONE per sprint-status: core multi-agent + tools + auto-extract]` — Main agent gọi tools (scraper, filesystem, memory, report, podcast, …); có subagents chuyên biệt (chainlens, …); recall workspace memory (agent gọi `nowing_recall`); dùng `AgentFeatureFlags` để bật/tắt middleware.
- R48 (parent FR-16): Real-time Collaborative Chat — Nhiều người dùng cùng xem/cập nhật thread qua Zero sync; hỗ trợ comments, mentions.
- R49 (parent FR-17): Anonymous Chat with Quota — Người dùng chưa đăng nhập có thể chat với một document upload và quota giới hạn.
- R41 (parent FR-33): Research Continuity — Agent có thể tiếp tục một research thread đã có, tự động recall memory liên quan và citations trước đó.
- R42 (parent FR-34): Memory Correction — Người dùng/agent có thể update hoặc flag một memory là sai/không còn đúng; hệ thống lưu version history.
- R50 (parent FR-42): Chat Response Benchmark — Hệ thống cung cấp benchmark trong `nowing_evals` để đo chat response với dữ liệu thực tế hoặc curated.
- R89 (parent NFR-10): Chat Response Regression Gate — Mọi deploy production phải qua gate chat regression trước khi mở rộng traffic.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 4)

## Notes

- Migrated from v6 epics.md Epic 4; stories: 12.
