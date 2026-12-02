---
tracker_id: ""
id: "epic-full-stack-web-app-builder-instant-hosting-creative-studio"
type: epic
title: "Full-Stack Web App Builder, Instant Hosting & Creative Studio"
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

# Full-Stack Web App Builder, Instant Hosting & Creative Studio

## Description

Cung cấp trọn bộ công cụ sáng tạo và sản xuất phần mềm tự hành gồm Web Builder deploy `*.apps.nowing.net`, công cụ chỉnh sửa trực quan Design View (Mark Tool), studio soạn thảo slide thuyết trình PPTX/Marp, và pipeline bóc tách ghi âm cuộc họp thành Action Items. **FRs:** FR-93 (Web App Builder & Instant Hosting), FR-94 (Design View Mark Tool & Presentation Studio). **ADs:** AD-113, AD-114.

## Outcome

Cung cấp trọn bộ công cụ sáng tạo và sản xuất phần mềm tự hành gồm Web Builder deploy `*.apps.nowing.net`, công cụ chỉnh sửa trực quan Design View (Mark Tool), studio soạn thảo slide thuyết trình PPTX/Marp, và pipeline bóc tách ghi âm cuộc họp thành Action Items. **FRs:** FR-93 (Web App Builder & Instant Hosting), FR-94 (Design View Mark Tool & Presentation Studio). **ADs:** AD-113, AD-114.

## Requirements

- R101 (parent FR-86): Nowing Split-View Canvas & Workspace Modernization — → **E21.16 P0** (Unified New Chat, 340px Chat + Dynamic Multi-Mode Matrix, Real Credits & APIs, Sọc Caro, Emerald Green).
- R102 (parent FR-87): Complete Origami Landing Page & Public Site Transformation — → **E21.17 P0** (10 sections, Origami Mint Logo, 12 verticals).
- R72 (parent FR-93): Full-Stack Web App Builder & Instant Hosting — Người dùng có thể mô tả một ứng dụng web bằng ngôn ngữ tự nhiên, agent sinh project Next.js/React + Tailwind CSS vào `/workspace/web-app`, và deploy 1-click lên `https://[app-name].apps.nowing.net` với HTTPS qua Traefik/Caddy.
- R73 (parent FR-94): Design View Mark Tool & Presentation Studio — Người dùng có thể chỉnh sửa UI đã sinh bằng công cụ khoanh vùng trực quan (Mark Tool) để AST-mutate JSX, và có thể tạo/xuất slide deck PPTX/Marp từ prompt cùng bản ghi cuộc họp có speaker diarization.

## Constraints

- Ràng buộc từ initiative; chi tiết AD/NFR trong `archive-v6/epics.md` và architecture docs.

## Done when

Tất cả stories trong epic này done; requirements liên quan verified.

## Boundaries

- Phạm vi theo stories trong epic; không mở rộng sang epic khác.

## References

- parent — _bmad-output/initiative-nowing/initiative-nowing.md
- v6 source — _bmad-output/archive-v6/epics.md (Epic 27)

## Notes

- Migrated from v6 epics.md Epic 27; stories: 7.
