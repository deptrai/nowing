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
import logging
import re
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db import (
    DmTopupTransaction,
    ExternalChatAccount,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatPlatform,
    get_async_session,
)
from app.gateway.entitlement import _mark_internal, daily_allowance_for_tier

logger = logging.getLogger(__name__)

router = APIRouter(tags=["hermes-internal"])

_PEER_ID_RE = re.compile(r"^[0-9]+$")
_TX_HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
_PACK_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
_MAX_AMOUNT_MICROS = 9_000_000_000_000_000_000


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


async def _resolve_bound_entitlement(
    session: AsyncSession,
    peer_id: str,
    bot_username: str | None,
) -> tuple[ExternalChatBinding, ExternalChatEntitlement] | None:
    """Resolve (binding, entitlement) for a peer.

    Returns None when there is no account, no BOUND binding, or no
    entitlement row — callers map that to their own not-found shape
    (GET -> not-activated payload, POST -> 404 no_entitlement).
    """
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
        return None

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
        return None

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
        return None
    return binding, ent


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

    resolved = await _resolve_bound_entitlement(
        session, peer_id, bot_username
    )
    if resolved is None:
        return _not_activated_payload()
    _, ent = resolved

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


class DmTopupRequest(BaseModel):
    """Body of ``POST /v1/hermes/topup`` (Story 6.6).

    drew has already verified the BSC USDT Transfer on-chain; this
    endpoint is the credit journal + second idempotency layer. Field
    shape mirrors the spec contract; FastAPI returns 422 for a missing
    body and the route raises 400 ``bad_request`` for malformed values.
    """

    peer_id: str
    tx_hash: str
    pack_id: str
    amount_micros: int = Field(gt=0, le=_MAX_AMOUNT_MICROS)
    usdt_amount: str | Decimal
    bot_username: str | None = None


class DmTopupResponse(BaseModel):
    ok: bool
    credited: bool
    already: bool
    balance: int


def _parse_usdt_amount(raw: str | Decimal) -> Decimal | None:
    """Normalize ``usdt_amount`` to a positive Decimal, or None."""
    try:
        value = Decimal(str(raw).strip())
    except (InvalidOperation, ValueError):
        return None
    if not value.is_finite() or value <= 0:
        return None
    # Numeric(30,18) column: >12 integer digits overflows — reject.
    if value.adjusted() > 11:
        return None
    return value


@router.post("/hermes/topup", response_model=DmTopupResponse)
async def post_hermes_topup(
    body: DmTopupRequest,
    _: None = Depends(hermes_auth_dependency),
    session: AsyncSession = Depends(get_async_session),
) -> DmTopupResponse:
    """Credit a verified USDT top-up into the peer's DM wallet.

    drew performs all on-chain verification (Transfer log to the
    treasury, value >= pack price, success receipt, >=3 confirmations)
    before calling here; this endpoint trusts that verdict but keeps
    its own idempotency: ``tx_hash`` UNIQUE + ``ON CONFLICT DO NOTHING``
    means a replay never double-credits.
    """
    # --- field validation (400 bad_request; FastAPI 422 covers shape) ---
    peer_id = (body.peer_id or "").strip()
    if not _PEER_ID_RE.fullmatch(peer_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="bad_peer_id"
        )
    tx_hash = (body.tx_hash or "").strip()
    if not _TX_HASH_RE.fullmatch(tx_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="bad_tx_hash"
        )
    # UNIQUE(tx_hash) is case-sensitive — normalize so 0xAB… and 0xab… dedupe.
    tx_hash = tx_hash.lower()
    pack_id = (body.pack_id or "").strip()
    if not _PACK_ID_RE.fullmatch(pack_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="bad_pack_id"
        )
    try:
        amount_micros = int(body.amount_micros)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bad_amount_micros",
        ) from None
    if amount_micros <= 0 or amount_micros > _MAX_AMOUNT_MICROS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bad_amount_micros",
        )
    usdt_amount = _parse_usdt_amount(body.usdt_amount)
    if usdt_amount is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bad_usdt_amount",
        )

    # --- resolve peer -> binding -> entitlement (never auto-provision) ---
    resolved = await _resolve_bound_entitlement(
        session, peer_id, body.bot_username
    )
    if resolved is None:
        # No bound BOUND peer: never credit an unknown/unbound wallet.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="no_entitlement"
        )
    binding, ent = resolved

    # --- claim tx_hash FIRST: INSERT ... ON CONFLICT DO NOTHING is the
    # atomic idempotency gate. No RETURNING row means another request (or
    # an earlier call) already recorded this hash — report the replay and
    # never touch the balance. Postgres blocks a concurrent same-hash
    # insert until the winner commits, so no double-credit window exists.
    # balance_after stays NULL until the atomic credit below fills it.
    claim = await session.execute(
        pg_insert(DmTopupTransaction.__table__)
        .values(
            binding_id=binding.id,
            workspace_id=ent.workspace_id,
            peer_id=peer_id,
            tx_hash=tx_hash,
            pack_id=pack_id,
            amount_micros=amount_micros,
            usdt_amount=usdt_amount,
        )
        .on_conflict_do_nothing(index_elements=["tx_hash"])
        .returning(DmTopupTransaction.id)
    )
    if claim.scalar_one_or_none() is None:
        existing = (
            (
                await session.execute(
                    select(DmTopupTransaction).where(
                        DmTopupTransaction.tx_hash == tx_hash
                    )
                )
            )
            .scalars()
            .first()
        )
        # tx_hash is globally unique; a hash recorded for a different
        # peer is still a replay — report truthfully, not 409. The
        # recorded balance_after belongs to the original claimer, so it
        # is only returned to that same peer; anyone else gets their own
        # current balance (never leak another peer's balance).
        balance = (
            existing.balance_after
            if existing is not None
            and existing.peer_id == peer_id
            and existing.balance_after is not None
            else ent.credit_micros_balance
        )
        return DmTopupResponse(
            ok=True, credited=False, already=True, balance=balance
        )

    # --- we hold the claim: atomic credit via UPDATE ... RETURNING so a
    # concurrent topup for the same peer serializes on the row lock
    # instead of lost-updating a stale read. Same transaction as the
    # journal row — either both land or neither does.
    new_balance = (
        await session.execute(
            update(ExternalChatEntitlement)
            .where(ExternalChatEntitlement.id == ent.id)
            .values(
                credit_micros_balance=(
                    ExternalChatEntitlement.credit_micros_balance
                    + amount_micros
                ),
                updated_at=datetime.now(UTC),
            )
            .returning(ExternalChatEntitlement.credit_micros_balance)
        )
    ).scalar_one()
    await session.execute(
        update(DmTopupTransaction)
        .where(DmTopupTransaction.tx_hash == tx_hash)
        .values(balance_after=new_balance)
    )
    await session.commit()

    logger.info(
        "hermes topup credited peer=%s tx=%s pack=%s micros=%s",
        peer_id,
        tx_hash,
        pack_id,
        amount_micros,
    )
    return DmTopupResponse(
        ok=True,
        credited=True,
        already=False,
        balance=new_balance,
    )
