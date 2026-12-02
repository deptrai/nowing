---
tracker_id: ""
id: "epic-platform-match-queue-platform-corpus-match-mode-pool-pay-per"
type: epic
title: "Platform Match Queue — `platform_corpus` + `match_mode='pool'` + pay-per-match (Platform stage) [skeleton — tech 4-lens 12 + analyst 8 + architect 7 + dev 10 findings, 2026-11-18]"
parent: "initiative-nowing"
covers: []
sources: []
companions: []
after: []
assignee: ""
refined: false
hitl: false
risk: low
---

# Platform Match Queue — `platform_corpus` + `match_mode='pool'` + pay-per-match (Platform stage) [skeleton — tech 4-lens 12 + analyst 8 + architect 7 + dev 10 findings, 2026-11-18]

## Description

**Goal.** Mở 3 inert labels của Epic 43 thành pipeline thật — end-to-end. B2B business-public entities `visibility='poolable'` vật liệu hóa vào corpus dùng chung (`platform_b2b`); campaign `match_mode='pool'|'hybrid'` query corpus thay vì (hoặc cùng) scrape; match deliver về workspace buyer dưới dạng lead + `campaign_matches` row; charge **pay-per-match có SLA** (ux-plan §9: monetize seller side, buyer side = inventory free intake). Buyer intake KHÔNG phải form riêng — §10 đã chốt: nó là `CampaignSpec(direction='supply')`, UI intake chỉ map vào subset.

## Outcome

**Goal.** Mở 3 inert labels của Epic 43 thành pipeline thật — end-to-end. B2B business-public entities `visibility='poolable'` vật liệu hóa vào corpus dùng chung (`platform_b2b`); campaign `match_mode='pool'|'hybrid'` query corpus thay vì (hoặc cùng) scrape; match deliver về workspace buyer dưới dạng lead + `campaign_matches` row; charge **pay-per-match có SLA** (ux-plan §9: monetize seller side, buyer side = inventory free intake). Buyer intake KHÔNG phải form riêng — §10 đã chốt: nó là `CampaignSpec(direction='supply')`, UI intake chỉ map vào subset.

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
- v6 source — _bmad-output/archive-v6/epics.md (Epic 46)

## Notes

- Migrated from v6 epics.md Epic 46; stories: 5.
