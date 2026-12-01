---
tracker_id: ""
id: "epic-lead-capture-real-time-enrichment-automated-outreach"
type: epic
title: "Lead Capture, Real-Time Enrichment & Automated Outreach"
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

# Lead Capture, Real-Time Enrichment & Automated Outreach

## Description

*Governed by Architecture Spine: `architecture-epic23-lead-infrastructure.md`* *Reviewed & Ratified: 2026-08-16 by Winston (Arch), Mary (BA), Sally (UX), Amelia (Dev), Murat (QA)*

## Outcome

*Governed by Architecture Spine: `architecture-epic23-lead-infrastructure.md`* *Reviewed & Ratified: 2026-08-16 by Winston (Arch), Mary (BA), Sally (UX), Amelia (Dev), Murat (QA)*

## Requirements

- R31 (parent FR-65): Enriched Contact Data `[IN-PROGRESS]` — As an SDR, I want verified contact data (email, phone) for my target accounts, so that I can reach out to the right decision-makers.
- R32 (parent FR-66): Outbound Prospecting Automation `[IN-PROGRESS]` — As a sales team, I want to automate personalized outreach across channels, so that I can scale outbound without sacrificing quality.
- R67 (parent FR-69): Outcome-Based Pricing Option `[IN-PROGRESS]` (mới 2026-08-10) — As a sales team, I want to pay per qualified meeting booked (not just per seat), so that cost is tied to actual pipeline value delivered.
- R92 (parent FR-81): Actionable Turn Dispatches (Suggested Action Pills) — → **E21.11** (contextual 1-click execution chips after scrape turns).
- R93 (parent FR-82): Viral Social Outbound Co-pilot — → **E21.12** (AI Voice Learner + Viral post analyzer via Medirus FB/Twitter).
- R114 (parent FR-89): Async Scraper Worker Pool (Celery + Redis Streams) — → **E23.1 P0** (Non-blocking background scraping + live matrix stream).
- R115 (parent FR-90): Official Zalo OA Webhook & ZNS Template Automation — → **E23.2 P0** (Zalo OpenAPI v3 signature verification + ZNS template delivery).
- R116 (parent FR-91): Automated VietQR Affiliate Payout Reconciliation — → **E23.3 P1** (Instant 24/7 Napas bank settlement + cryptographic audit receipts).
- R117 (parent FR-92): PostgreSQL RLS & Table Partitioning for Multi-Million Leads — → **E23.4 P1** (Sub-10ms query isolation on partitioned lead stores).

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 23)

## Notes

- Migrated from v6 epics.md Epic 23; stories: 4.
