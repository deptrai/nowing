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
HERMES_DM_AUTO_PROVISION = os.getenv("HERMES_DM_AUTO_PROVISION", "FALSE").upper() == "TRUE"
# How long a seeded tier is trusted before re-fetching from drew.
HERMES_TIER_CACHE_TTL_SECONDS = int(
    os.getenv("HERMES_TIER_CACHE_TTL_SECONDS", "3600")
)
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
    "HERMES_TIER_CACHE_TTL_SECONDS",
    "NOWING_INTERNAL_TOKEN",
]
