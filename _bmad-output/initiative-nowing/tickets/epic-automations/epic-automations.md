---
tracker_id: ""
id: "epic-automations"
type: epic
title: "Automations"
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

# Automations

## Description

_Đã DONE: 6.1 triggers, 6.2 runs/retries, 6.3 agent_task._

## Outcome

_Đã DONE: 6.1 triggers, 6.2 runs/retries, 6.3 agent_task._

## Requirements

- R54 (parent FR-18): Automation Action Types  `[DONE — cải chính 2026-07-25]` — Automation action registry có action `agent_task` (chạy một turn của multi_agent_chat), **direct write-back actions riêng cho Notion/Slack/Linear/Jira**, và `continue_research`.
- R55 (parent FR-19): Automation Triggers — Hỗ trợ trigger `schedule` (cron) và `event` (webhook/connector event).
- R56 (parent FR-20): Automation Runs & Retries — Mỗi lần kích hoạt tạo `AutomationRun` với status, error, progress; có retry policy.
- R57 (parent FR-35): Memory-Driven Automations  `[DONE — cải chính 2026-07-25]` — Automation có thể kích hoạt khi memory thay đổi (ví dụ: có fact mới về competitor) hoặc tiếp tục một research thread đã lưu.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 6)

## Notes

- Migrated from v6 epics.md Epic 6; stories: 9.
