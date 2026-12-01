---
tracker_id: ""
id: "epic-self-host-trust-data-portability-cloud-ga-legal-readiness"
type: epic
title: "Self-Host Trust, Data Portability & Cloud GA Legal Readiness"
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

# Self-Host Trust, Data Portability & Cloud GA Legal Readiness

## Description

Người dùng self-host và cloud có thể tin tưởng Nowing với research memory dài hạn: dữ liệu có thể xuất, được mã hóa, quản lý bởi policy rõ ràng, và self-host chạy trong <10 phút.

## Outcome

Người dùng self-host và cloud có thể tin tưởng Nowing với research memory dài hạn: dữ liệu có thể xuất, được mã hóa, quản lý bởi policy rõ ràng, và self-host chạy trong <10 phút.

## Requirements

- R141 (parent AR-1): Thêm **suite memory-recall** vào `nowing_evals` (**DONE**: suite + dataset + oracle + metrics + gate đã có; 168 tests passed; baseline ratified 2026-08-04).
- R151 (parent AR-11): Data export / portability cho workspace memory và research threads (PRFAQ Q5 — self-host/cloud split, giảm lock-in trước GA).
- R152 (parent AR-12): Encryption-at-rest + key management cho cloud memory content/PII/metadata; BYOK/managed key; embedding encryption deferred sau benchmark (PRFAQ Q4, AD-28.1).
- R153 (parent AR-13): ToS/legal review + retention / right-to-delete policy cho dữ liệu scrape lưu dài hạn (PRFAQ IQ9 — Reddit/YouTube/TikTok/Amazon).
- R154 (parent AR-14): Self-host onboarding <10 phút (`docker compose up`, local LLM/embedding, README mới) (PRFAQ Q6/IQ6 — OSS motion / aha moment).
- R143 (parent AR-3): Dedupe/confidence *validation & tuning* (primitive đã có: `repository.py` cosine<0.08 + `update_on_duplicate`, đã wire vào auto-extract) — bench + tune qua eval.
- R148 (parent AR-8): MCP tool contract/selfcheck CI (`EXPECTED_TOOLS`, e2e smoke), toggle-aware.
- R121 (parent FR-95): Data export & portability — → workspace/self-host user có thể export memory, research threads, và citations ra JSON/CSV (PRFAQ Q5, RS-8).
- R122 (parent FR-96): Encryption-at-rest & key management for cloud memory — → dữ liệu `content`, PII trong `source_input`, và metadata memory/version/relation trong cloud được mã hóa với BYOK hoặc managed key; `embedding` v1 giữ plaintext để HNSW/GIN search hoạt động, mã hóa embedding deferred cho đến khi benchmark searchable encryption (PRFAQ Q4, AD-28.1).
- R123 (parent FR-97): ToS/legal review + retention policy for long-term scraped data — → review ToS các nguồn, đặt retention + right-to-delete policy + workspace memory count cap trước GA cloud (PRFAQ IQ9, RS-11, AD-DEFER-4, AD-18).
- R124 (parent FR-98): Self-host OSS onboarding <10 min — → README + `docker compose` + local LLM/embedding config để dev tự host trong 10 phút (PRFAQ Q6, IQ6, RS-13).
- R125 (parent FR-99): Recall precision/noise gate before scale — → chốt ngưỡng precision và top-k noise trên `nowing_evals` trước khi mở rộng auto-extract (PRFAQ IQ1, Q8, RS-7).

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 28)

## Notes

- Migrated from v6 epics.md Epic 28; stories: 5.
