"""Config domain: Hermes web-analyst entitlement (Story 6.2)."""

from __future__ import annotations

import os

# Drew backend base URL for the internal cred-tier seed endpoint.
DREW_BASE_URL = os.getenv("DREW_BASE_URL", "").rstrip("/")
# Shared secret sent as ``Authorization: Bearer`` to drew. Must match drew's
# ``NOWING_INTERNAL_TOKEN`` env var. Empty = seed client fails closed.
NOWING_INTERNAL_TOKEN = os.getenv("NOWING_INTERNAL_TOKEN", "")
# Fail-closed gate for auto-provisioning DM users/workspaces/bindings on
# first contact with a BYO telegram account. Default OFF.
HERMES_DM_AUTO_PROVISION = (
    os.getenv("HERMES_DM_AUTO_PROVISION", "FALSE").upper() == "TRUE"
)
# Usage-metering gate: reserve one DM slot via check_and_consume before the
# agent call on BYO telegram DMs. Default OFF — flip together with
# HERMES_DM_AUTO_PROVISION post-deploy.
HERMES_DM_GATE_ENABLED = os.getenv("HERMES_DM_GATE_ENABLED", "FALSE").upper() == "TRUE"
# Miniapp/bot link appended to the quota denial reply.
HERMES_DM_TOPUP_URL = os.getenv(
    "HERMES_DM_TOPUP_URL", "https://t.me/drew_meme_fun_reward_bot"
)
# Vietnamese denial reply sent when the DM quota is exhausted. The top-up
# URL is appended at send time.
HERMES_DM_DENY_TEXT = os.getenv(
    "HERMES_DM_DENY_TEXT",
    "Bạn đã hết lượt phân tích miễn phí hôm nay. "
    "Nạp thêm credit để tiếp tục trò chuyện với Hermes.",
)
# Transient-failure reply for gate errors and unreachable tier seed — no
# top-up link: the user did nothing wrong, they should just retry.
HERMES_DM_ERROR_TEXT = os.getenv(
    "HERMES_DM_ERROR_TEXT",
    "Hermes đang bận — bạn thử lại sau vài phút nhé.",
)
# One-time disclaimer sent before the first agent reply of a DM session —
# vi variant of the "research only, not financial advice" line in
# _DM_PROVISION_WELCOME.
HERMES_DM_DISCLAIMER_TEXT = os.getenv(
    "HERMES_DM_DISCLAIMER_TEXT",
    "⚠️ Phân tích AI chỉ mang tính tham khảo — không phải lời khuyên tài chính.",
)
# How long a seeded tier is trusted before re-fetching from drew.
HERMES_TIER_CACHE_TTL_SECONDS = int(os.getenv("HERMES_TIER_CACHE_TTL_SECONDS", "3600"))
# Daily free DM allowance per seeded cred tier.
DM_DAILY_ALLOWANCE_FREE = int(os.getenv("DM_DAILY_ALLOWANCE_FREE", "3"))
DM_DAILY_ALLOWANCE_BRONZE = int(os.getenv("DM_DAILY_ALLOWANCE_BRONZE", "15"))
DM_DAILY_ALLOWANCE_SILVER = int(os.getenv("DM_DAILY_ALLOWANCE_SILVER", "50"))
# Cost of one DM once the daily allowance is exhausted, in micros
# (1_000_000 micros = 1 credit unit). Placeholder pending pricing decision.
DM_MESSAGE_COST_MICROS = int(os.getenv("DM_MESSAGE_COST_MICROS", "1000000"))

__all__ = [
    "DM_DAILY_ALLOWANCE_BRONZE",
    "DM_DAILY_ALLOWANCE_FREE",
    "DM_DAILY_ALLOWANCE_SILVER",
    "DM_MESSAGE_COST_MICROS",
    "DREW_BASE_URL",
    "HERMES_DM_AUTO_PROVISION",
    "HERMES_DM_DENY_TEXT",
    "HERMES_DM_DISCLAIMER_TEXT",
    "HERMES_DM_ERROR_TEXT",
    "HERMES_DM_GATE_ENABLED",
    "HERMES_DM_TOPUP_URL",
    "HERMES_TIER_CACHE_TTL_SECONDS",
    "NOWING_INTERNAL_TOKEN",
]
