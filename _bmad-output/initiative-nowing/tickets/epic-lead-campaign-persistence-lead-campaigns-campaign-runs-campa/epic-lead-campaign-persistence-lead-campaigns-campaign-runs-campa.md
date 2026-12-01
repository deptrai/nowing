---
tracker_id: ""
id: "epic-lead-campaign-persistence-lead-campaigns-campaign-runs-campa"
type: epic
title: "Lead Campaign Persistence — `lead_campaigns`/`campaign_runs`/`campaign_leads` (stage Productized → cầu nối Platform) `[skeleton — tech review + analyst pass 2026-11-18]`"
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

# Lead Campaign Persistence — `lead_campaigns`/`campaign_runs`/`campaign_leads` (stage Productized → cầu nối Platform) `[skeleton — tech review + analyst pass 2026-11-18]`

## Description

Campaign trở thành durable first-class entity thay vì free-text `spec.name` — mọi launch/persist run được record vào `campaign_runs`, mọi lead attach campaign qua junction `campaign_leads(role)`, identity sống sót qua rename. Đây là unblock cho rate-limit/abuse guard (đã cắt khỏi Epic 43 vì thiếu durable counter store), recurring schedule (ScheduleConfig đang inert), per-run usage accounting, và match queue ở Platform phase.

## Outcome

Campaign trở thành durable first-class entity thay vì free-text `spec.name` — mọi launch/persist run được record vào `campaign_runs`, mọi lead attach campaign qua junction `campaign_leads(role)`, identity sống sót qua rename. Đây là unblock cho rate-limit/abuse guard (đã cắt khỏi Epic 43 vì thiếu durable counter store), recurring schedule (ScheduleConfig đang inert), per-run usage accounting, và match queue ở Platform phase.

## Requirements

- (không có FR mapping trong v6)

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 44)

## Notes

- Migrated from v6 epics.md Epic 44; stories: 4.
