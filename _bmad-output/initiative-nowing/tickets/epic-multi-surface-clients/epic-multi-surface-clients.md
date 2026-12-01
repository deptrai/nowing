---
tracker_id: ""
id: "epic-multi-surface-clients"
type: epic
title: "Multi-surface Clients"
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

# Multi-surface Clients

## Description

Web/desktop/extension/Obsidian/MCP. **FRs:** FR-25,26,27,28,29. **Open:** 7.4 dedicated connectors layout `[ready-for-dev]`.

## Outcome

Web/desktop/extension/Obsidian/MCP. **FRs:** FR-25,26,27,28,29. **Open:** 7.4 dedicated connectors layout `[ready-for-dev]`.

## Requirements

- R58 (parent FR-25): Web Client (Next.js) — Frontend chính: landing, dashboard, chat, connectors, settings, docs (Fumadocs). Server proxy tới backend qua `/api/v1/[...path]`.
- R59 (parent FR-26): Desktop Client (Electron) — Bọc web app, thêm global shortcut, quick assist, screenshot assist, folder watcher.
- R60 (parent FR-27): Browser Extension (Plasmo) — Thu thập lịch sử duyệt web và gửi về backend.
- R61 (parent FR-28): Obsidian Plugin — Đồng bộ vault qua REST API `/obsidian/*`.
- R62 (parent FR-29): MCP Server — MCP server expose scraper, KB, **memory**, và research tools qua Model Context Protocol. Client gọi bằng `Authorization: Bearer <NOWING_API_KEY>`.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 7)

## Notes

- Migrated from v6 epics.md Epic 7; stories: 3.
