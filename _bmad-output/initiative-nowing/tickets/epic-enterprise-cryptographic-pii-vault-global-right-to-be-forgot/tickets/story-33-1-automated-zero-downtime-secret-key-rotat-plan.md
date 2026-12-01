---
ticket: "1"
status: done
type: feature
---

# Plan — Automated Zero-Downtime SECRET_KEY Rotation with Dual-Key Fallback (v6 story 33.1) — tối thiểu (migrated v6)

Build record v6 **không tồn tại** — status `done` map từ sprint-status.yaml. Full criteria trong `archive-v6/epics.md` (Epic 33, Story 33.1) và entry trong `tickets.toml`.

## Acceptance criteria (v6)

- Given: a new primary encryption key, When: reading existing `VerifiedContact` records, Then: the vault falls back to the secondary key to decrypt and re-encrypts using the new primary key.
