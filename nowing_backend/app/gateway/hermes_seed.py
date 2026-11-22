"""Seed client for drew's internal cred-tier endpoint (Story 6.2).

GET ``{DREW_BASE_URL}/api/hermes/cred-tier?tgUserId=<id>`` with
``Authorization: Bearer <NOWING_INTERNAL_TOKEN>``. Any transport or
contract failure raises :class:`SeedUnavailable` — callers fail closed.
"""

from __future__ import annotations

import logging

import httpx

from app.config import config

logger = logging.getLogger(__name__)

_SEED_TIMEOUT_SECONDS = 5.0
_VALID_TIERS = frozenset({"FREE", "BRONZE", "SILVER"})


class SeedUnavailable(Exception):  # noqa: N818 -- spec-mandated name (Story 6.2)
    """drew cred-tier seed could not be fetched or parsed."""


async def fetch_cred_tier(tg_user_id: str) -> str:
    """Return the drew cred tier (``FREE``/``BRONZE``/``SILVER``).

    Raises :class:`SeedUnavailable` on missing config, HTTP error,
    timeout, or a malformed response.
    """
    base_url = config.DREW_BASE_URL
    token = config.NOWING_INTERNAL_TOKEN
    if not base_url or not token:
        raise SeedUnavailable("drew seed not configured")

    url = f"{base_url}/api/hermes/cred-tier"
    try:
        async with httpx.AsyncClient(timeout=_SEED_TIMEOUT_SECONDS) as client:
            response = await client.get(
                url,
                params={"tgUserId": tg_user_id},
                headers={"Authorization": f"Bearer {token}"},
            )
    except httpx.HTTPError as exc:
        raise SeedUnavailable(f"drew seed request failed: {exc}") from exc

    if response.status_code != 200:
        raise SeedUnavailable(f"drew seed HTTP {response.status_code}")

    try:
        payload = response.json()
    except ValueError as exc:
        raise SeedUnavailable("drew seed returned non-JSON") from exc

    if not isinstance(payload, dict):
        raise SeedUnavailable(f"drew seed non-object payload: {payload!r}")
    tier = payload.get("tier")
    if payload.get("ok") is not True or tier not in _VALID_TIERS:
        raise SeedUnavailable(f"drew seed bad payload: {payload!r}")
    return str(tier)
