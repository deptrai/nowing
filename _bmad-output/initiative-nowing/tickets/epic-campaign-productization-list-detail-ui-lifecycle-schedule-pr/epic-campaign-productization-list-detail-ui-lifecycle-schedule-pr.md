---
tracker_id: ""
id: "epic-campaign-productization-list-detail-ui-lifecycle-schedule-pr"
type: epic
title: "Campaign Productization — list/detail UI + lifecycle + schedule (Productized, FE-led) [skeleton — tech review 4-lens applied 2026-11-18]"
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

# Campaign Productization — list/detail UI + lifecycle + schedule (Productized, FE-led) [skeleton — tech review 4-lens applied 2026-11-18]

## Description

Epic 44 ship backend persistence nhưng "headless" — list/detail page chưa tồn tại (`leads/campaigns/` chỉ có `new/`; `listCampaigns`/`getCampaign`/`pauseCampaign`/`updateCampaign` zero call sites ngoài `use-campaign-builder.ts`), và một lớp wire drift FE↔backend chưa ai nối. Epic này sống hóa surface: contract reconcile + list page + detail/run-history + lifecycle actions + schedule editor + browser e2e.

## Outcome

Epic 44 ship backend persistence nhưng "headless" — list/detail page chưa tồn tại (`leads/campaigns/` chỉ có `new/`; `listCampaigns`/`getCampaign`/`pauseCampaign`/`updateCampaign` zero call sites ngoài `use-campaign-builder.ts`), và một lớp wire drift FE↔backend chưa ai nối. Epic này sống hóa surface: contract reconcile + list page + detail/run-history + lifecycle actions + schedule editor + browser e2e.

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
- v6 source — _bmad-output/archive-v6/epics.md (Epic 45)

## Notes

- Migrated from v6 epics.md Epic 45; stories: 4.
