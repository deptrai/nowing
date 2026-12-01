---
type: migration
title: "Migration v6 → v7 — nowing"
status: done
created: 2026-11-30
---

# Migration v6 → v7 — nowing

Thực hiện theo `bmod-method/migration-1.toml` (BMAD v7.0.1). Plan chi tiết: task workspace `bmad-v7-upgrade/migration-plans/NOWING-migration-1-plan.md`.

## Detect signals & inventory

- `implementation-artifacts/` (IA) flat-ish: ~92 record `N-M-slug.md` + `spec-N-M-slug.md` ở root, `stories/` 234 files, evidence/review/code-reviews/validation-reports/archive… — `_bmad-output` tổng 1639 files.
- `planning-artifacts/epics.md` (6092 lines) canonical: `## Requirements Inventory` + `## Epic List` + `## Epic N:` details với `### Story N.M:` headers — 286 headers; story tự gán epic theo số đầu.
- 45 epics (1–18, 20–46; không có 19). Epics 1/5/13 không có stories (brownfield/archive — epic 13 chỉ còn records trong `archive/epic-13/`).
- Story numbering phi chuẩn: `8c-followup`, `7-followup`, `9.6-followup`, `12.0`, `4.8a–h`, `9.1a/b`, `14.2a/b`, `21.8a–g`, `26.9a–c`, `27.1a–d`, `27.2a/b`, duplicate `3.18` (→ `18`/`18b`).
- `sprint-status.yaml`: 281 story keys + 44 epic + 44 retro, tất cả done; keys chứa tiếng Việt/zero-width; `.bak` đi kèm.
- PRD canonical `prd-Nowing-2026-07-22` (FR-1..104 + FR-8.1/41b, NFR, OQ, NG); `prd-Nowing-2026-10-14` draft stub giữ folder.
- epics.md bổ sung FR-69.2–6, FR-70..92, FR-95..99, FR-105..119, NFR-1b/c/d, AR-1..18, RS-1..13 → 171 requirements.

## Đã làm

1. Backup `.v6-v7-migration-backup-20261130-1636/` (`_bmad` 307 + `_bmad-output` 1639 files, verified).
2. `planning-artifacts` → `initiative-nowing/`: epics.md → archive-v6; sprint-status.yaml + `.bak` → archive-v6; deferred-work.md → initiative root; PA grouping folders (architecture/prds/briefs/ux-designs/research) dissolve — run folders lên top-level; `archive/` + loose files + 10 non-grouping dirs → `archive-v6/planning-artifacts/`; shells dọn.
3. `implementation-artifacts`: 278 record groups → `tickets/<epic>/tickets/story-N-M-*-plan.md` (primary = file lớn nhất); ~265 leftovers (evidence/review/specs/archive-epic-13) → `archive-v6/implementation-artifacts/` giữ relpath; sprint-status + epic-*.md retros → archive-v6; IA rmdir.
4. Output root: `7-4-diff.txt`, `7-4-review-findings-raw.md`, `cafef-chat-subagent-diff.txt`, `review-diff-*.txt` ×5, `run-targeted-mutation.py` → `archive-v6/implementation-artifacts/`; README/project-context.md giữ; artifact dirs (audit-artifacts, cross-repo-requests, design-artifacts, operations-artifacts, party-mode, review, review-artifacts, reviews, specs, test-artifacts) giữ nguyên.
5. Ticket tree: envelope R1-R171; `tickets/tickets.toml` 45 `[[epic]]`; 45 epic files + tickets.toml; 286 entries; 281 plans.
6. `backlog/`, `archive/`, `migration-v6-v7/`.
7. `active_initiative = "initiative-nowing"` trong `_bmad/custom/config.user.toml` `[core]`.
8. Verify: `tickets.py status initiative-nowing` exit 0 — 286 tickets (281 done, 5 planned = epic 46 skeleton), 44/45 epics done (epic 46 chưa start — đúng).

## Fixups sau apply (gen_tree bugs)

- **slug rebind bug**: loop sprint-resolve gán `slug = <sprint-key-tail>` ghi đè initiative slug → envelope ghi sai tên `projects-persistent-workspace-modular-skills-hub.md` + `parent:`/References trong 45 epic files sai. Đã sửa gen_tree.py (rename `key_slug`) + repair: rename envelope → `initiative-nowing.md`, sed `parent`/References trong epic-*.md.
- **ID_RE hyphen**: tickets.py `_id()` chỉ nhận `[0-9A-Za-z]+` → 6 entry id `-followup` invalid (`8c/8d/8h-followup` epic 4, `7-followup` epic 3, `6-followup` epic 9, `11-followup` epic 8). Đã strip hyphen → `8cfollowup`…; plan files rename + fm `ticket` tương ứng; `v6_key` giữ nguyên sprint key gốc.

## Checklist

- [x] Mọi file nguồn dưới initiative / archive-v6 / left-in-place (artifact dirs, README, project-context.md).
- [x] Document folders đặt tên `<type>-<project>-<date>` (PA grouping vốn đã folder hóa; không cần folderize thêm).
- [x] Không dated versions song song; draft stub PRD-2026-10-14 giữ folder riêng.
- [x] `tickets.py status` exit 0; 286 stories khớp 281 sprint keys + 5 epic-46 planned; epic statuses khớp sprint-status.
- [x] 281 plans (278 từ records + 3 minimal: 33-1, 33-3, 36-6 done; 46-1..5 không plan — state planned).
- [x] Status mapping theo sprint-status.yaml (tất cả done trừ epic 46).
- [x] Epic covers ⊆ envelope Requirements; entry covers ⊆ epic covers (fallback epic-level).
- [x] Live paths resolve; archive-v6 giữ path gốc.
- [x] `config.user.toml` có `active_initiative`.
- [x] Store trong repo; backup không commit.
- [x] Backup đầy đủ (1946 files).
- [x] Plan ghi mọi quyết định; file này là record.

## Lưu ý

- Duplicate story 3.18 → entry ids `18` và `18b`; sprint keys phân biệt bằng title slug (difflib ≥0.4); records partition bằng slug ratio ≥0.5.
- `spec-36-6a/b` là sub-specs của story 36.6 → archive-v6 (không map an toàn); 36.6 có minimal plan done.
- Stories 33-1, 33-3 không có build record nào trong v6 (sprint done) → minimal plans.
- FR Coverage Map `=` assignments (vd `FR-8.1 = E2.10`) không parse — minor loss; story 3.18 unresolved FR refs → epic-level covers.
- Epics 30–46 phần lớn không có FR mapping v6 → covers rỗng/fallback, refine khi adopt.
- ~265 leftovers → archive-v6/implementation-artifacts/ (evidence, review diffs, specs không gắn story, archive/epic-13 records).
- Sprint-status.yaml.bak.2026-09-02 đi cùng archive-v6.
- Khôi phục an toàn: backup `.v6-v7-migration-backup-20261130-1636/` (user's to delete).
