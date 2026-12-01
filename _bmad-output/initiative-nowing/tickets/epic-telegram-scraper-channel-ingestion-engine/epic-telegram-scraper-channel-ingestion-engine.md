---
tracker_id: ""
id: "epic-telegram-scraper-channel-ingestion-engine"
type: epic
title: "Telegram Scraper & Channel Ingestion Engine"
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

# Telegram Scraper & Channel Ingestion Engine

## Description

Public channel web preview, MTProto Userbot session pool, distributed mutex lock, FloodWait cooldown state machine, regex entity extractor, S3 media chunk streaming, realtime stream daemon, Alert Engine trigger, AI Agent tools. **Stories:** 22.1–22.3. Governed by `architecture-telegram-scraper-2026-08-15`.

## Outcome

Public channel web preview, MTProto Userbot session pool, distributed mutex lock, FloodWait cooldown state machine, regex entity extractor, S3 media chunk streaming, realtime stream daemon, Alert Engine trigger, AI Agent tools. **Stories:** 22.1–22.3. Governed by `architecture-telegram-scraper-2026-08-15`.

## Requirements

- R104 (parent FR-70): Telegram Web Preview Scraper — → **E22.1** (`t.me/s/{channel}`, no login, zero-risk).
- R105 (parent FR-71): Telegram MTProto Client Ingestion — → **E22.2** (Telethon, private channels, discussion comments).
- R106 (parent FR-72): Telegram Scraper Platform Accounts & Session Onboarding — → **E22.2** (AES-256 encrypted `StringSession` in DB).
- R107 (parent FR-73): Telegram Rate Limiter & FloodWait Cooldown — → **E22.2** (`ScraperPlatformAccountRotator`, Redis mutex lock).
- R108 (parent FR-74): Telegram Async S3 Media Streaming — → **E22.3** (128KB chunk stream directly to S3/MinIO).
- R109 (parent FR-75): Telegram Entity Extraction — → **E22.3** (VN phone, BĐS price, email into `raw_entities` JSONB).
- R110 (parent FR-76): Telegram Realtime Stream Daemon — → **E22.3** (`events.NewMessage` -> Redis Stream `stream:telegram:raw_events`).
- R111 (parent FR-77): Telegram Alert Engine Trigger — → **E22.3** (matching Telegram messages trigger `AlertRule`).
- R112 (parent FR-78): Telegram AI Agent Tools — → **E22.3** (`telegram_search_channel`, `telegram_fetch_recent_posts`).
- R113 (parent FR-79): Telegram PostgreSQL Storage & Zero Cache Sync — → **E22.1** (composite unique `(channel_id, message_id)`).

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 22)

## Notes

- Migrated from v6 epics.md Epic 22; stories: 3.
