---
tracker_id: ""
id: "epic-hr-recruitment-vertical"
type: epic
title: "HR/Recruitment Vertical"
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

# HR/Recruitment Vertical

## Description

VietnamWorks, TopCV, ITviec, Indeed, LinkedIn Public Guest API (`seeMoreJobPostings`); job listing normalization/dedup/PII/ingest; saved searches + job market alerts. **Done:** 12.1–12.5, 12.4a–e (code merged; FR-43–47 marked `DONE` here, PRD status to be ratified in next `bmad-prd` pass). **Open:** 12.6, 12.9, 12.10.

## Outcome

VietnamWorks, TopCV, ITviec, Indeed, LinkedIn Public Guest API (`seeMoreJobPostings`); job listing normalization/dedup/PII/ingest; saved searches + job market alerts. **Done:** 12.1–12.5, 12.4a–e (code merged; FR-43–47 marked `DONE` here, PRD status to be ratified in next `bmad-prd` pass). **Open:** 12.6, 12.9, 12.10.

## Requirements

- R151 (parent AR-11): Data export / portability cho workspace memory và research threads (PRFAQ Q5 — self-host/cloud split, giảm lock-in trước GA).
- R9 (parent FR-43): VietnamWorks Scraper (Vietnam Job Market) — Cung cấp capability `vietnamworks.scrape` gọi `POST https://ms.vietnamworks.com/job-search/v1.0/search` (no auth) để lấy job postings từ VietnamWorks.
- R10 (parent FR-44): TopCV Scraper (Vietnam Job Market) — Cung cấp capability `topcv.scrape` để lấy job postings từ `https://www.topcv.vn` qua HTML scraping + anti-bot.
- R11 (parent FR-45): ITviec Scraper (Vietnam Job Market) — Cung cấp capability `itviec.scrape` để lấy job postings từ `https://itviec.com` qua HTML server-rendered parsing.
- R12 (parent FR-46): Vietnam Job Market Aggregator (`vn_jobs.aggregate`) — Cung cấp capability `vn_jobs.aggregate` để gom dữ liệu từ FR-43, FR-44, FR-45, chuẩn hóa, dedupe, tính confidence score, phát hiện conflict, rồi **gửi `Chunk[]` tới `chainlens-research` qua `POST /v1/ingest/scraper`** để indexing và search. Nowing không giữ local search corpus.
- R13 (parent FR-47): PII Redaction for Job Data — Pipeline xử lý dữ liệu từ job scrapers **trước khi gửi `Chunk[]` tới `chainlens-research`** (hoặc lưu vào private `Memory`) để phát hiện và loại bỏ/mask thông tin cá nhân (phone, email, names) trong `jobDescription` / `jobRequirement`.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 12)

## Notes

- Migrated from v6 epics.md Epic 12; stories: 13.
