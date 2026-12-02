---
tracker_id: ""
id: "epic-nowing-revenue-engine-unified-outbound-workstation"
type: epic
title: "Nowing Revenue Engine — Unified Outbound Workstation"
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

# Nowing Revenue Engine — Unified Outbound Workstation

## Description

*Status: in-progress.* Governed by `sprint-change-proposal-2026-09-17-phase-next-ai-sdr-impact-gap-analysis.md`, Market Research Deep-Recon (`market-dinh-gia-dung-luong-thi-truong-b2b-outbo-2026-09-17`), and Architectural Review (AD-115 to AD-121).

## Outcome

*Status: in-progress.* Governed by `sprint-change-proposal-2026-09-17-phase-next-ai-sdr-impact-gap-analysis.md`, Market Research Deep-Recon (`market-dinh-gia-dung-luong-thi-truong-b2b-outbo-2026-09-17`), and Architectural Review (AD-115 to AD-121).

## Requirements

- R126 (parent FR-105): Proactive Buying Intent Radar (Background Ingestion & Telegram Stream Matcher) — → **E37.1 P0** (Periodic Celery scan on TopCV/VietnamWorks/MST + Redis stream telegram regex keyword matcher).
- R127 (parent FR-106): Vietnam Cultural Honorific & Relationship Tone Engine — → **E37.2 P0** (Hierarchy/age resolution from MST/LinkedIn, native Anh/Chị/Em/Quý đối tác phrasing for sequencer & auto-reply).
- R128 (parent FR-107): Smart Meeting Booking Engine for Auto-Reply — → **E37.3 P1** (Google & Lark Calendar free/busy slot extraction, auto meeting invite on positive response).
- R129 (parent FR-108): Zalo Web Co-pilot in Nowing Lead Clipper — → **E37.4 P0** (Human-in-the-loop contextual drawer on chat.zalo.me, 1-click prefilled message, zero-ban risk).
- R130 (parent FR-109): Sequencer-to-Artifact Generator (1-Click Mini-Pitch Portal) — → **E37.5 P1** (Automatic static landing page `pitch.nowing.ai/{lead}` with prospect branding & audit from Web Builder).
- R131 (parent FR-110): Realtime Prospect Engagement Tracker & Telegram Alert Bot Ping — → **E37.6 P1** (Live telemetry on pitch portal views, instant Telegram push alert to sales rep).
- R132 (parent FR-111): Hybrid Pricing Tiers UI & Auto-Refund Guarantee SLA — → **E37.7 P0** (Starter 990k / Pro 2.490k / Business 5.990k VietQR checkout + 100% credit refund for invalid phones).

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 37)

## Notes

- Migrated from v6 epics.md Epic 37; stories: 7.
