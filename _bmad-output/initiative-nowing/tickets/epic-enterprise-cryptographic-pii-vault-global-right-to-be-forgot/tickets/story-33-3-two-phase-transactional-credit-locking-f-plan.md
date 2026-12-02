---
ticket: "3"
status: done
type: feature
---

# Plan — Two-Phase Transactional Credit Locking for Phone Waterfall Provider (v6 story 33.3) — tối thiểu (migrated v6)

Build record v6 **không tồn tại** — status `done` map từ sprint-status.yaml. Full criteria trong `archive-v6/epics.md` (Epic 33, Story 33.3) và entry trong `tickets.toml`.

## Acceptance criteria (v6)

- Given: a phone waterfall lookup, When: provider resolution fails, Then: the locked balance is released atomically without calling Celery refund tasks.
