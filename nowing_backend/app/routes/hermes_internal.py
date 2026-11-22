"""Internal read endpoint for drew's Hermes DM quota card (Story 6.4).

``GET /v1/hermes/dm-quota?peer_id=<tg_user_id>`` is a service-to-service
read authenticated with ``Authorization: Bearer <NOWING_INTERNAL_TOKEN>``.

Strictly read-only: plain SELECTs on the BYO Telegram account(s), their
bindings and entitlement rows. It NEVER calls ``ensure_entitlement``
(that inserts a row) or ``refresh_tier_if_stale`` (that performs HTTP +
writes) — this endpoint exists precisely so drew's miniapp can render a
quota snapshot without mutating state. The only side effect is
``_mark_internal`` so RLS treats the caller as a trusted internal service.
"""

from __future__ import annotations

import hmac
import re
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db import (
    ExternalChatAccount,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatPlatform,
    get_async_session,
)
from app.gateway.entitlement import _mark_internal, daily_allowance_for_tier

router = APIRouter(tags=["hermes-internal"])

_PEER_ID_RE = re.compile(r"^[0-9]+$")


def hermes_auth_dependency(request: Request) -> None:
    """Bearer auth against ``config.NOWING_INTERNAL_TOKEN``; fails closed."""
    expected = (config.NOWING_INTERNAL_TOKEN or "").strip()
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="service_unavailable",
        )
    scheme, _, credential = (
        request.headers.get("authorization") or ""
    ).partition(" ")
    credential = credential.strip()
    if (
        scheme.lower() != "bearer"
        or not credential
        or not hmac.compare_digest(
            credential.encode("utf-8"), expected.encode("utf-8")
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="unauthorized",
        )


def _not_activated_payload() -> dict:
    """Uniform payload when there is no binding/entitlement to report."""
    return {
        "ok": True,
        "has_entitlement": False,
        "tier": None,
        "remaining_today": 0,
        "daily_allowance": 0,
        "used_today": 0,
        "credit_micros_balance": 0,
    }


@router.get("/hermes/dm-quota")
async def get_hermes_dm_quota(
    peer_id: str = Query(...),
    bot_username: str | None = Query(default=None),
    _: None = Depends(hermes_auth_dependency),
    session: AsyncSession = Depends(get_async_session),
) -> dict:
    """Read-only DM quota snapshot for drew's miniapp quota card.

    ``peer_id`` is the Telegram user id (tg_user_id) drew passes through
    from its own session — there is no separate ``tg_user_id`` param.
    ``bot_username`` (optional, ``@`` optional) disambiguates when more
    than one BYO Telegram account exists; without it the binding is
    resolved across all candidate accounts.
    """
    if not _PEER_ID_RE.fullmatch(peer_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bad_peer_id",
        )

    await _mark_internal(session)

    accounts_query = (
        select(ExternalChatAccount)
        .where(
            ExternalChatAccount.platform == ExternalChatPlatform.TELEGRAM,
            ExternalChatAccount.is_system_account.is_(False),
        )
        .order_by(ExternalChatAccount.id)
    )
    accounts = list((await session.execute(accounts_query)).scalars().all())

    if bot_username:
        wanted = bot_username.strip().lstrip("@").lower()
        if not wanted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="unknown_account",
            )
        accounts = [
            account
            for account in accounts
            if (account.bot_username or "").strip().lstrip("@").lower()
            == wanted
        ]
        if not accounts:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="unknown_account",
            )

    if not accounts:
        return _not_activated_payload()

    account_ids = [account.id for account in accounts]
    binding = (
        (
            await session.execute(
                select(ExternalChatBinding)
                .where(
                    ExternalChatBinding.account_id.in_(account_ids),
                    ExternalChatBinding.external_peer_id == peer_id,
                    # BOUND only: check_and_consume denies SUSPENDED
                    # bindings (binding_inactive), so reporting their
                    # quota would show a CTA that can never succeed.
                    ExternalChatBinding.state
                    == ExternalChatBindingState.BOUND,
                )
                .order_by(ExternalChatBinding.id)
            )
        )
        .scalars()
        .first()
    )
    if binding is None:
        return _not_activated_payload()

    ent = (
        (
            await session.execute(
                select(ExternalChatEntitlement).where(
                    ExternalChatEntitlement.binding_id == binding.id
                )
            )
        )
        .scalars()
        .first()
    )
    if ent is None:
        return _not_activated_payload()

    # Mirror of check_and_consume's rollover math (read-only): when the
    # stored reset_date is before today, the consume path would have
    # reset the counters, so report effective values instead. The row
    # itself is left untouched — this endpoint never writes.
    today = datetime.now(UTC).date()
    if ent.reset_date < today:
        used_today = 0
        daily_allowance = daily_allowance_for_tier(ent.tier)
    else:
        used_today = ent.used_today
        daily_allowance = ent.daily_allowance

    return {
        "ok": True,
        "has_entitlement": True,
        "tier": ent.tier,
        "remaining_today": max(0, daily_allowance - used_today),
        "daily_allowance": daily_allowance,
        "used_today": used_today,
        "credit_micros_balance": ent.credit_micros_balance,
    }
