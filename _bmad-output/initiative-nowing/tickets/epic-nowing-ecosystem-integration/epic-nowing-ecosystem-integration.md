---
tracker_id: ""
id: "epic-nowing-ecosystem-integration"
type: epic
title: "Nowing Ecosystem Integration"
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

# Nowing Ecosystem Integration

## Description

`NowingIngestService` + `to_chunks()`, gap-fill caller, `NowingPrivateProvider`, service-to-service auth. **Open:** none.

## Outcome

`NowingIngestService` + `to_chunks()`, gap-fill caller, `NowingPrivateProvider`, service-to-service auth. **Open:** none.

## Requirements

- R24 (parent FR-58): Scraper Feed to chainlens-research (Ecosystem Integration) — As a platform engineer, I want every Nowing domain scraper and aggregator to feed `chainlens-research` via a canonical ingest endpoint, So that public/vertical search data is indexed in a single canonical index owned by the research engine.
- R25 (parent FR-59): Gap-Fill Trigger via chainlens-research — As a workspace user, I want the chat agent to trigger a gap-fill research run when the canonical index lacks data for my query, So that the system can fetch missing data on-demand without building a local search corpus.
- R26 (parent FR-60): Private Data Provider (NowingPrivateProvider) — As a workspace user, I want my private documents and connectors to be searchable by the chat agent without being pre-indexed in `chainlens-research`, So that private data stays in Nowing but can still answer cross-corpus queries.
- R27 (parent FR-61): Cross-Project Service Auth & Cost Allocation — As a platform operator, I want service-to-service calls between Nowing and `chainlens-research` to be authenticated and metered, So that cost and usage can be attributed correctly and the services cannot be spoofed.
- R28 (parent FR-62): Canonical Chunk Metadata Schema (`source` enum) — As a platform engineer, I want a strict `Chunk.metadata` schema and `source` enum shared between Nowing and `chainlens-research`, So that ingestion, search, and citation are consistent across the ecosystem.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 20)

## Notes

- Migrated from v6 epics.md Epic 20; stories: 11.
