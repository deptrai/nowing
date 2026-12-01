---
ticket: "6"
status: done
type: feature
---

# Plan — Canonical Action Matrix & Legacy Tool Deprecation (v6 story 36.6) — tối thiểu (migrated v6)

Build record v6 **không tồn tại** — status `done` map từ sprint-status.yaml. Full criteria trong `archive-v6/epics.md` (Epic 36, Story 36.6) và entry trong `tickets.toml`.

## Acceptance criteria (v6)

- Given: `x_actions_list` returns canonical `ActionDescriptor[]` for all platforms, When: `UniversalScrapeTargetMapper` or a `SocialMonitoredTarget` resolves, Then: the dispatch `action` and payload `args` are derived from the descriptor's canonical `action`/`requiredArgs` and dispatched via `x_scrape` — not from hard-coded tool/action mappings.
- And: dispatch arguments are packaged as `x_scrape` nested form `{platform, action, args, context:{targetId, workspaceId}, accountId?, proxyUrl?}` — never flat top-level fields.
- And: the catalog is cached with a TTL; on refresh failure or an empty/partial catalog it serves the stale cache or a validated static fallback matrix rather than failing all mappings.
- And: `SocialMonitoredTarget` creation/update validates `platform`+`action` against the matrix (falling back to the static matrix when Medirus is down) and rejects unsupported combinations with a `422` error.
- And: legacy per-platform tools migrate to `x_scrape` only behind feature flag `MEDIRUS_USE_UNIFIED_DISPATCH` and only for platforms whose descriptor + stream routing are confirmed live — so working Facebook/Twitter monitoring does not regress.

> **Cross-repo note:** `SocialMonitoredTarget.platform` values must equal Medirus canonical platform keys; the shared matrix (REQ-X4) is the single source both sides validate against.
