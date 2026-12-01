---
tracker_id: ""
id: "epic-connectors"
type: epic
title: "Connectors"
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

# Connectors

## Description

Built-in scrapers + OAuth connectors + external MCP connectors; connectors là memory ingestion source. **FRs:** FR-6,7,8. **All 6 stories done:** 2.5 MCP toggle, 2.6 Indeed, 2.7 Walmart, 2.8 Amazon EU, 2.9 input validation, 2.10 Exa MCP (with citation ACs).

## Outcome

Built-in scrapers + OAuth connectors + external MCP connectors; connectors là memory ingestion source. **FRs:** FR-6,7,8. **All 6 stories done:** 2.5 MCP toggle, 2.6 Indeed, 2.7 Walmart, 2.8 Amazon EU, 2.9 input validation, 2.10 Exa MCP (with citation ACs).

## Requirements

- R6 (parent FR-6): Built-in Scraper Connectors — Backend cung cấp các endpoint scraper cho Reddit, YouTube, Instagram, TikTok, Google Search, Google Maps, Amazon, web crawl. Mỗi scraper là một capability tự đăng ký route.
- R7 (parent FR-7): External OAuth Connectors — Người dùng có thể thêm connector Notion, Slack, Linear, Jira, Google Drive/Calendar/Gmail, Dropbox, OneDrive, Confluence, ClickUp, Airtable, Discord, Luma, … qua OAuth.
- R8 (parent FR-8): External MCP Connectors — Người dùng có thể thêm MCP server bên ngoài vào workspace thông qua OAuth/composio, cho phép agent sử dụng tool của MCP server đó.
- R35 (parent FR-8.1): Exa MCP Search Connector `[DONE 2026-08-05]` — As a workspace user, I want to connect the Exa AI MCP server as a first-class search connector, So that the agent can answer questions with up-to-date web search and full-page fetch without human-in-the-loop approval.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 2)

## Notes

- Migrated from v6 epics.md Epic 2; stories: 6.
