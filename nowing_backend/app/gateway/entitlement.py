"""DM entitlement engine for external chat bindings (Story 6.2).

One ``external_chat_entitlements`` row per binding holds:

* ``tier``/``seeded_at`` — cache of the drew cred tier (FREE/BRONZE/SILVER)
  fetched via :mod:`app.gateway.hermes_seed`;
* ``used_today``/``daily_allowance``/``reset_date`` — the daily free DM
  quota, consumed by a single atomic ``UPDATE ... WHERE`` statement so
  concurrent events cannot overspend;
* ``credit_micros_balance`` — the DM-quota wallet (NOT
  ``User.credit_micros_balance``, which is the LLM wallet), debited by
  ``DM_MESSAGE_COST_MICROS`` once the daily allowance is exhausted.

Fail-closed contract: when the tier is unseeded or stale and the drew
seed is unavailable, :func:`check_and_consume` denies with
``reason="seed_unavailable"`` and writes nothing.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, date, datetime

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db import (
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
)
from app.gateway.hermes_seed import SeedUnavailable, fetch_cred_tier

logger = logging.getLogger(__name__)


@dataclass
class EntitlementDecision:
    allowed: bool
    remaining_today: int
    credit_balance_micros: int
    reason: str | None = None
    # Which ledger was debited on an allowed decision ("daily"/"credit"),
    # None on denials — refund_consume uses it to restore symmetrically.
    consume_mode: str | None = None
    # The entitlement row the decision ran against; refund_consume targets
    # it directly instead of re-resolving the binding.
    entitlement_id: int | None = None
    # The ``reset_date`` stamped by a daily consume — refund_consume only
    # refunds when the row still carries it, so a refund arriving after a
    # midnight rollover cannot erase the new day's counter.
    consume_date: date | None = None


def _utc_today() -> date:
    return datetime.now(UTC).date()


def daily_allowance_for_tier(tier: str | None) -> int:
    """Free daily DM allowance for a seeded tier; unknown/None → FREE."""
    if tier == "SILVER":
        return config.DM_DAILY_ALLOWANCE_SILVER
    if tier == "BRONZE":
        return config.DM_DAILY_ALLOWANCE_BRONZE
    return config.DM_DAILY_ALLOWANCE_FREE


async def _mark_internal(session: AsyncSession) -> None:
    """Mark the current transaction as internal-service for RLS.

    Gateway inbox processing is cross-tenant; mirrors the established
    ``set_config('app.internal_service', 'true', true)`` pattern used by
    tasks/routes that touch RLS-protected tables mid-transaction.
    """
    await session.execute(
        text("SELECT set_config('app.internal_service', 'true', true)")
    )


async def ensure_entitlement(
    session: AsyncSession, binding: ExternalChatBinding
) -> ExternalChatEntitlement:
    """Get-or-create the entitlement row for a binding (idempotent)."""
    await _mark_internal(session)
    await session.execute(
        pg_insert(ExternalChatEntitlement.__table__)
        .values(
            binding_id=binding.id,
            workspace_id=binding.workspace_id,
            tier=None,
            seeded_at=None,
            used_today=0,
            daily_allowance=0,
            reset_date=_utc_today(),
            credit_micros_balance=0,
        )
        .on_conflict_do_nothing(index_elements=["binding_id"])
    )
    result = await session.execute(
        select(ExternalChatEntitlement).where(
            ExternalChatEntitlement.binding_id == binding.id
        )
    )
    entitlement = result.scalars().first()
    if entitlement is None:  # pragma: no cover - insert-then-select cannot miss
        raise RuntimeError("entitlement row missing after ensure")
    return entitlement


async def refresh_tier_if_stale(
    session: AsyncSession,
    entitlement: ExternalChatEntitlement,
    tg_user_id: str,
) -> bool:
    """Re-seed the drew tier when missing or older than the cache TTL.

    Returns ``True`` when the stored tier is fresh (HTTP skipped) or was
    successfully refreshed; ``False`` when a refresh was needed but the
    seed failed — callers must fail closed in that case.
    """
    now = datetime.now(UTC)
    seeded_at = entitlement.seeded_at
    if seeded_at is not None and seeded_at.tzinfo is None:
        seeded_at = seeded_at.replace(tzinfo=UTC)
    if (
        entitlement.tier is not None
        and seeded_at is not None
        # A seeded_at in the future yields a negative age — counts as stale,
        # never fresh (clock skew must not pin the tier).
        and 0
        <= (now - seeded_at).total_seconds()
        < config.HERMES_TIER_CACHE_TTL_SECONDS
    ):
        return True

    try:
        tier = await fetch_cred_tier(tg_user_id)
    except SeedUnavailable as exc:
        logger.warning(
            "hermes cred-tier seed unavailable for entitlement %s: %s",
            entitlement.id,
            exc,
        )
        return False

    new_allowance = daily_allowance_for_tier(tier)
    if entitlement.reset_date == _utc_today():
        # Mid-day tier changes must not shrink this day's already-promised
        # allowance — the new allowance takes effect on the next rollover.
        new_allowance = max(new_allowance, entitlement.daily_allowance)
    entitlement.tier = tier
    entitlement.daily_allowance = new_allowance
    entitlement.seeded_at = now
    await session.flush()
    return True


async def _credit_balance(session: AsyncSession, entitlement_id: int) -> int:
    result = await session.execute(
        select(ExternalChatEntitlement.credit_micros_balance).where(
            ExternalChatEntitlement.id == entitlement_id
        )
    )
    return int(result.scalar_one())


async def check_and_consume(
    session: AsyncSession, binding: ExternalChatBinding
) -> EntitlementDecision:
    """Check DM entitlement and atomically consume one message slot.

    Single-statement ``UPDATE ... WHERE used_today < daily_allowance
    RETURNING`` — Postgres serializes concurrent updates, so racing events
    cannot both pass the check. Falls back to debiting
    ``credit_micros_balance`` by ``DM_MESSAGE_COST_MICROS`` when the daily
    allowance is exhausted. Writes nothing on denial.
    """
    await _mark_internal(session)
    entitlement = await ensure_entitlement(session, binding)

    if binding.state != ExternalChatBindingState.BOUND:
        return EntitlementDecision(
            allowed=False,
            remaining_today=max(
                0, entitlement.daily_allowance - entitlement.used_today
            ),
            credit_balance_micros=entitlement.credit_micros_balance,
            reason="binding_inactive",
            entitlement_id=entitlement.id,
        )

    tg_user_id = binding.external_peer_id or ""
    if not tg_user_id:
        return EntitlementDecision(
            allowed=False,
            remaining_today=max(
                0, entitlement.daily_allowance - entitlement.used_today
            ),
            credit_balance_micros=entitlement.credit_micros_balance,
            reason="missing_peer",
            entitlement_id=entitlement.id,
        )
    if not await refresh_tier_if_stale(session, entitlement, tg_user_id):
        return EntitlementDecision(
            allowed=False,
            remaining_today=0,
            credit_balance_micros=await _credit_balance(session, entitlement.id),
            reason="seed_unavailable",
            entitlement_id=entitlement.id,
        )

    today = _utc_today()
    result = await session.execute(
        text(
            """
            UPDATE external_chat_entitlements
            SET used_today = CASE
                    WHEN reset_date < :today THEN 1
                    ELSE used_today + 1
                END,
                reset_date = :today,
                -- Re-sync the allowance on day rollover so a preserved
                -- mid-day allowance never leaks into the new day.
                daily_allowance = CASE
                    WHEN reset_date < :today THEN :rollover_allowance
                    ELSE daily_allowance
                END,
                updated_at = (now() AT TIME ZONE 'utc')
            WHERE id = :id
              -- Guard zero-allowance rows (never seeded / explicit 0):
              -- without this the reset branch would grant a free consume.
              AND daily_allowance > 0
              AND (reset_date < :today OR used_today < daily_allowance)
            RETURNING used_today, daily_allowance, credit_micros_balance
            """
        ),
        {
            "id": entitlement.id,
            "today": today,
            "rollover_allowance": daily_allowance_for_tier(entitlement.tier),
        },
    )
    row = result.first()
    if row is not None:
        used_today, daily_allowance, credit_balance = row
        return EntitlementDecision(
            allowed=True,
            remaining_today=max(0, int(daily_allowance) - int(used_today)),
            credit_balance_micros=int(credit_balance),
            consume_mode="daily",
            entitlement_id=entitlement.id,
            consume_date=today,
        )

    # Daily allowance exhausted — try the credit wallet.
    cost = config.DM_MESSAGE_COST_MICROS
    result = await session.execute(
        text(
            """
            UPDATE external_chat_entitlements
            SET credit_micros_balance = credit_micros_balance - :cost,
                updated_at = (now() AT TIME ZONE 'utc')
            WHERE id = :id
              AND credit_micros_balance >= :cost
            RETURNING credit_micros_balance
            """
        ),
        {"id": entitlement.id, "cost": cost},
    )
    row = result.first()
    if row is not None:
        return EntitlementDecision(
            allowed=True,
            remaining_today=0,
            credit_balance_micros=int(row[0]),
            consume_mode="credit",
            entitlement_id=entitlement.id,
        )

    return EntitlementDecision(
        allowed=False,
        remaining_today=0,
        credit_balance_micros=await _credit_balance(session, entitlement.id),
        reason="quota_exhausted",
        entitlement_id=entitlement.id,
    )


async def refund_consume(
    session: AsyncSession,
    *,
    entitlement_id: int,
    consume_mode: str,
    consume_date: date | None = None,
) -> None:
    """Restore one message slot consumed by :func:`check_and_consume`.

    Called when the agent call fails after a reservation was taken. The
    UPDATEs mirror the consume statements symmetrically; ``GREATEST`` keeps
    ``used_today`` from going negative if the row drifted between consume
    and refund. A ``daily`` refund only applies when the row's
    ``reset_date`` still equals the consume's stamped date — after a
    midnight rollover decrementing would erase the new day's legitimate
    consumes. Unknown ``consume_mode`` is a no-op.
    """
    await _mark_internal(session)
    if consume_mode == "daily":
        if consume_date is None:
            logger.warning(
                "refund_consume: daily refund for entitlement %s has no "
                "consume_date — refusing to guess the day",
                entitlement_id,
            )
            return
        await session.execute(
            text(
                """
                UPDATE external_chat_entitlements
                SET used_today = GREATEST(used_today - 1, 0),
                    updated_at = (now() AT TIME ZONE 'utc')
                WHERE id = :id
                  AND reset_date = :consume_date
                """
            ),
            {"id": entitlement_id, "consume_date": consume_date},
        )
    elif consume_mode == "credit":
        await session.execute(
            text(
                """
                UPDATE external_chat_entitlements
                SET credit_micros_balance = credit_micros_balance + :cost,
                    updated_at = (now() AT TIME ZONE 'utc')
                WHERE id = :id
                """
            ),
            {"id": entitlement_id, "cost": config.DM_MESSAGE_COST_MICROS},
        )
    else:
        logger.warning(
            "refund_consume: unknown consume_mode %r for entitlement %s",
            consume_mode,
            entitlement_id,
        )
