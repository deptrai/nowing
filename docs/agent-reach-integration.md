# Nowing × Agent Reach — Đề xuất tích hợp session-reuse scraping layer

**Ngày tạo:** 2026-11-20 · **Trạng thái:** Proposal (chưa implement)

## 1. Bối cảnh

[Agent Reach](https://github.com/Panniantong/Agent-Reach) (~112K stars) là skill + CLI router read-only cho agent: nó **không tự scrape**, mà điều phối các backend có sẵn — đáng chú ý nhất là **OpenCLI Browser Bridge** (tái dùng session đăng nhập trong Chrome thật của user) và các CLI khác (twitter-cli, bili-cli, rdt-cli, xiaohongshu-mcp, yt-dlp, Jina Reader, `gh`).

Giá trị cốt lõi so với Nowing hiện tại: **các platform chỉ scrape được bằng session đăng nhập** — nơi model "anonymous + proxy + cookie warm-up" của Nowing gặp giới hạn (checkpoint, captcha, account-ban risk).

## 2. Phân tích gap

| Platform | Nowing capability | Agent Reach backend |
|---|---|---|
| Reddit, YouTube, Instagram, TikTok, GMaps, GSearch, Amazon, Web | ✅ `capabilities/<platform>/scrape` (anonymous + proxy) | ✅ |
| **X/Twitter** | ❌ | ✅ twitter-cli (cookie env) / opencli |
| **Facebook** | ❌ | ✅ opencli (reuse Chrome login) |
| **LinkedIn** | ❌ | ✅ linkedin-scraper (mcporter) |
| **小红书 (XHS)** | ❌ | ✅ opencli / xiaohongshu-mcp |
| **Bilibili** | ❌ | ✅ bili-cli (no login) |
| **V2EX, Xueqiu, 小宇宙 podcast** | ❌ | ✅ public API / voice-to-text |

→ Hướng tích hợp duy nhất có giá trị: **đưa session-reuse vào Nowing cho các platform cần login**. Phần overlap (Reddit/YT/IG/TikTok) không cần động đến.

## 3. Infra hiện có trong Nowing (đã xác nhận qua code)

- **Capability contract**: `app/capabilities/core/types.py` — `Capability(name="platform.verb", input_schema, output_schema, executor, billing_unit)`. Registry in-process tại `capabilities/core/store.py`; ~58 verbs import trong `capabilities/__init__.py`.
- **REST door tự sinh**: `capabilities/core/access/rest.py` `build_capabilities_router()` → `POST /workspaces/{id}/scrapers/{platform}/{verb}` + run history + SSE.
- **Tiền lệ session-proxy — Medirus**: `capabilities/core/medirus_proxy.py` `medirus_scrape_or_local()` gọi MCP tool `medirus_scrape` trên daemon ngoài qua `proprietary/platforms/medirus/mcp_client.py` (env `MEDIRUS_MCP_URL` / `MEDIRUS_MCP_API_KEY`). Session nằm phía daemon, Nowing chỉ proxy. **Đây chính là pattern cần copy.**
- **Session-reuse native đã có**: `capabilities/browser_operator/` + `nowing_browser_extension` (Plasmo MV3, `background/cdp-bridge.ts`) — execute navigate/click/fill/extract/screenshot trong tab Chrome đã login của user qua Redis `cdp_stream:{user_id}` + SSE `/dsh/cdp/stream`. `billing_unit=None` (free).
- **External MCP connectors**: `routes/connectors/mcp.py` — `POST /connectors/mcp` mount MCP server ngoài (stdio/http/sse), tools auto-discover → chat agent. Không qua capability/billing pipeline.
- **MCP tools hardcode**: `nowing_mcp/features/scrapers/platforms/*.py` (24 file, `nowing_<platform>_scrape`) + `MCP_TOOL_CATALOG` trong `app/mcp_tools.py`.
- **Billing**: `gate_capability()` + `charge_capability()` (`capabilities/core/billing.py`); `PLATFORM_SCRAPE_BILLING_ENABLED` default FALSE → self-hosted mặc định free.

## 4. Đề xuất 3 giai đoạn

### Phase 0 — Validate demand (~1 ngày, 0 code backend)

Viết **MCP server mini wrap `agent-reach`/`opencli` CLI** — mỗi channel là 1 tool (`ar_x_scrape`, `ar_facebook_scrape`, `ar_linkedin_scrape`, `ar_xiaohongshu_scrape`, `ar_bilibili_scrape`). User cài opencli + login Chrome thật trên máy mình; mount qua `POST /connectors/mcp` có sẵn → chat agent đọc được các platform mới ngay.

- **Mục tiêu**: đo usage thật trước khi xây capability chính thức.
- **Giới hạn đã biết**: tools chỉ vào chat agent, không có REST door/billing/run history; phụ thuộc user tự cài + login opencli.

### Phase 1 — `session_scrape` capability (copy pattern Medirus, ~2–4 ngày)

- Thêm capability mới theo đúng layout `capabilities/session_scrape/{definition.py, executor.py, schemas.py}` — hoặc per-platform (`x.scrape`, `facebook.scrape`, `linkedin.scrape`, `xiaohongshu.scrape`, `bilibili.scrape`) nếu muốn pricing/UI tách riêng.
- Executor = thin proxy sang Agent Reach MCP daemon: copy nguyên `capabilities/core/medirus_proxy.py` + `proprietary/platforms/medirus/mcp_client.py`, env `AGENT_REACH_MCP_URL` / `AGENT_REACH_MCP_API_KEY`.
- Tự động có: REST door, billing (`BillingUnit.SESSION_ITEM` mới — vẫn flag-gated, free trên self-hosted), run history, SSE.
- Thêm tool wrapper hardcode `nowing_x_scrape`… vào `nowing_mcp/features/scrapers/platforms/` + entry `MCP_TOOL_CATALOG` (theo quy ước 24 file hiện có).
- `docs/api-contracts-mcp.md` cập nhật danh sách tool.

### Phase 2 — Native qua browser extension (optional, chỉ platform chạy hot)

Port extractor của 1–2 platform có usage cao nhất sang `browser_operator`: thêm action `extract_<platform>` trong `nowing_browser_extension` (CDP bridge đã có navigate/click/extract) → **bỏ dependency opencli**, dùng extension của chính Nowing. Chỉ đầu tư khi Phase 1 chứng minh demand.

## 5. Quyết định cần chốt trước khi làm

1. **License OpenCLI/Agent Reach** — xác nhận trước khi bundle. Khuyến nghị làm y chang Medirus: daemon là **user-installed**, Nowing chỉ nói qua MCP, không redistribute.
2. **Read-only only** — chỉ expose read. opencli có write actions (follow/like/comment/post); tuyệt đối không đưa vào capability (khớp model "connector" của Nowing, tránh abuse).
3. **Self-hosted only** — session-reuse chạy trên máy user với login của user ⇒ chỉ bật cho self-hosted tier, **không** đẩy lên hosted cloud (tránh custody credentials của user).
4. **Per-platform vs generic verb** — `session_scrape` generic (1 verb, `platform` là param) rẻ hơn nhưng khó pricing/UI tách; per-platform verbs khớp convention `platform.verb` hiện có. Nghiêng per-platform cho các platform có usage thật.

## 6. Rủi ro & open questions

- OpenCLI update nhanh (v1.8.x → v2.0.x tuần này) — adapter per-site có thể vỡ; cần pin version trong docs setup.
- Login session user-side hết hạn → capability trả `AUTH_REQUIRED`; cần error contract rõ (copy error mapping của `medirus_proxy`).
- Open: mount `agent-reach` nguyên CLI hay chỉ `opencli` trực tiếp? — agent-reach chỉ là thin wrapper, direct opencli giảm 1 lớp; quyết ở Phase 0 theo độ ổn định output.
- Open: podcast (小宇宙)/Xueqiu/V2EX demand thấp → để sau, ưu tiên X/FB/LinkedIn/XHS.

## 7. Checklist triển khai Phase 1 (khi approve)

- [ ] `capabilities/session_scrape/` (hoặc per-platform) + register trong `capabilities/__init__.py`
- [ ] `proprietary/platforms/agent_reach/mcp_client.py` (copy `medirus/mcp_client.py`)
- [ ] `BillingUnit.SESSION_ITEM` + giá trong `config/scraper.py`
- [ ] `nowing_mcp/features/scrapers/platforms/{x,facebook,linkedin,xiaohongshu,bilibili}.py` + `MCP_TOOL_CATALOG`
- [ ] Tests: executor unit test + REST door integration test (`vitest`/pytest theo suite hiện có)
- [ ] `docs/api-contracts-mcp.md` + setup guide cho user (cài opencli, login, env vars)
