"""Story 6.2: DM entitlement engine + DM auto-provision tests."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db import (
    ExternalChatAccount,
    ExternalChatAccountMode,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatPeerKind,
    ExternalChatPlatform,
    User,
    Workspace,
    WorkspaceMembership,
)
from app.gateway import entitlement as entitlement_mod, hermes_seed
from app.gateway.dm_provision import provision_dm_user
from app.gateway.entitlement import (
    check_and_consume,
    daily_allowance_for_tier,
    ensure_entitlement,
    refresh_tier_if_stale,
    refund_consume,
)
from app.gateway.hermes_seed import SeedUnavailable
from app.gateway.inbox_processor import _should_auto_provision_dm

FREE_ALLOWANCE = 3
BRONZE_ALLOWANCE = 15
SILVER_ALLOWANCE = 50
COST_MICROS = 1_000_000


@pytest.fixture(autouse=True)
def _entitlement_config(monkeypatch):
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_FREE", FREE_ALLOWANCE)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_BRONZE", BRONZE_ALLOWANCE)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_SILVER", SILVER_ALLOWANCE)
    monkeypatch.setattr(config, "DM_MESSAGE_COST_MICROS", COST_MICROS)
    monkeypatch.setattr(config, "HERMES_TIER_CACHE_TTL_SECONDS", 3600)


@pytest_asyncio.fixture
async def byo_account(db_session, db_user, db_workspace) -> ExternalChatAccount:
    account = ExternalChatAccount(
        platform=ExternalChatPlatform.TELEGRAM,
        mode=ExternalChatAccountMode.SELF_HOST_BYO,
        is_system_account=False,
        owner_user_id=db_user.id,
        owner_workspace_id=db_workspace.id,
        bot_username="byo_hermes_bot",
        encrypted_credentials="enc",
        cursor_state={},
    )
    db_session.add(account)
    await db_session.flush()
    return account


async def _binding(
    db_session, account, user, workspace, *, peer_id: str = "5550001"
) -> ExternalChatBinding:
    binding = ExternalChatBinding(
        account_id=account.id,
        user_id=user.id,
        workspace_id=workspace.id,
        state=ExternalChatBindingState.BOUND,
        external_peer_id=peer_id,
        external_peer_kind=ExternalChatPeerKind.DIRECT,
    )
    db_session.add(binding)
    await db_session.flush()
    return binding


async def _entitlement(db_session, binding) -> ExternalChatEntitlement:
    ent = await ensure_entitlement(db_session, binding)
    await db_session.flush()
    return ent


async def _reload_entitlement(db_session, ent_id: int) -> ExternalChatEntitlement:
    # populate_existing: entitlement rows are mutated by raw UPDATE ...
    # RETURNING statements that bypass the ORM identity map.
    return (
        (
            await db_session.execute(
                select(ExternalChatEntitlement)
                .where(ExternalChatEntitlement.id == ent_id)
                .execution_options(populate_existing=True)
            )
        )
        .scalars()
        .one()
    )


@pytest.fixture
def seed_mock(monkeypatch):
    mock = AsyncMock(return_value="FREE")
    monkeypatch.setattr(entitlement_mod, "fetch_cred_tier", mock)
    return mock


class TestDailyAllowanceForTier:
    def test_tier_mapping(self):
        assert daily_allowance_for_tier("FREE") == FREE_ALLOWANCE
        assert daily_allowance_for_tier("BRONZE") == BRONZE_ALLOWANCE
        assert daily_allowance_for_tier("SILVER") == SILVER_ALLOWANCE
        assert daily_allowance_for_tier(None) == FREE_ALLOWANCE
        assert daily_allowance_for_tier("WEIRD") == FREE_ALLOWANCE


class TestEnsureEntitlement:
    async def test_creates_row_with_null_tier(
        self, db_session, byo_account, db_user, db_workspace
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        assert ent.binding_id == binding.id
        assert ent.workspace_id == binding.workspace_id
        assert ent.tier is None
        assert ent.used_today == 0
        assert ent.credit_micros_balance == 0

    async def test_idempotent_same_row(
        self, db_session, byo_account, db_user, db_workspace
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        first = await ensure_entitlement(db_session, binding)
        second = await ensure_entitlement(db_session, binding)
        assert first.id == second.id


class TestCheckAndConsume:
    async def test_free_tier_consumes_one_slot(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == FREE_ALLOWANCE - 1
        assert decision.consume_mode == "daily"
        assert decision.entitlement_id is not None
        seed_mock.assert_awaited_once_with(binding.external_peer_id)

        ent = await _reload_entitlement(
            db_session, (await ensure_entitlement(db_session, binding)).id
        )
        assert ent.tier == "FREE"
        assert ent.used_today == 1
        assert ent.daily_allowance == FREE_ALLOWANCE

    @pytest.mark.parametrize(
        "tier,expected_allowance",
        [("BRONZE", BRONZE_ALLOWANCE), ("SILVER", SILVER_ALLOWANCE)],
    )
    async def test_tier_drives_daily_allowance(
        self,
        db_session,
        byo_account,
        db_user,
        db_workspace,
        seed_mock,
        tier,
        expected_allowance,
    ):
        seed_mock.return_value = tier
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == expected_allowance - 1

    async def test_daily_counter_resets_on_new_day(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = FREE_ALLOWANCE
        ent.reset_date = (datetime.now(UTC) - timedelta(days=1)).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == FREE_ALLOWANCE - 1

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.used_today == 1
        assert ent.reset_date == datetime.now(UTC).date()

    async def test_exhausted_allowance_falls_back_to_credit(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = FREE_ALLOWANCE
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        ent.credit_micros_balance = COST_MICROS * 2
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == 0
        assert decision.credit_balance_micros == COST_MICROS
        assert decision.consume_mode == "credit"
        assert decision.entitlement_id is not None

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.credit_micros_balance == COST_MICROS
        assert ent.used_today == FREE_ALLOWANCE  # daily counter untouched

    async def test_denied_when_credit_insufficient(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = FREE_ALLOWANCE
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        ent.credit_micros_balance = COST_MICROS - 1
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is False
        assert decision.remaining_today == 0
        assert decision.credit_balance_micros == COST_MICROS - 1
        assert decision.consume_mode is None
        assert decision.reason == "quota_exhausted"

        # Nothing written on denial.
        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.used_today == FREE_ALLOWANCE
        assert ent.credit_micros_balance == COST_MICROS - 1

    async def test_seed_failure_fails_closed(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.side_effect = SeedUnavailable("drew down")
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is False
        assert decision.reason == "seed_unavailable"

        ent = await _reload_entitlement(
            db_session,
            (await ensure_entitlement(db_session, binding)).id,
        )
        assert ent.tier is None
        assert ent.used_today == 0

    async def test_fresh_cache_skips_http(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "SILVER"
        ent.daily_allowance = SILVER_ALLOWANCE
        ent.seeded_at = datetime.now(UTC)
        ent.reset_date = datetime.now(UTC).date()
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        seed_mock.assert_not_awaited()

    async def test_stale_cache_refreshes(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "BRONZE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.seeded_at = datetime.now(UTC) - timedelta(hours=2)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == BRONZE_ALLOWANCE - 1
        seed_mock.assert_awaited_once()

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.tier == "BRONZE"
        assert ent.daily_allowance == BRONZE_ALLOWANCE

    async def test_denies_non_bound_binding(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        binding.state = ExternalChatBindingState.SUSPENDED
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is False
        assert decision.reason == "binding_inactive"
        seed_mock.assert_not_awaited()

    async def test_denies_missing_peer(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        binding.external_peer_id = None
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is False
        assert decision.reason == "missing_peer"
        seed_mock.assert_not_awaited()

    async def test_zero_allowance_stale_reset_denies(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        """A daily_allowance=0 row must not get a free consume on day rollover."""
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = 0
        ent.used_today = 0
        ent.reset_date = (datetime.now(UTC) - timedelta(days=1)).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is False
        assert decision.reason == "quota_exhausted"

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.used_today == 0  # nothing consumed

    async def test_future_seeded_at_triggers_refetch(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        """A seeded_at in the future must not be treated as a fresh cache."""
        seed_mock.return_value = "BRONZE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.seeded_at = datetime.now(UTC) + timedelta(hours=1)
        ent.reset_date = datetime.now(UTC).date()
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        seed_mock.assert_awaited_once()

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.tier == "BRONZE"

    async def test_midday_downgrade_preserves_allowance(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        """A mid-day tier downgrade must not shrink today's promised quota."""
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "SILVER"
        ent.daily_allowance = SILVER_ALLOWANCE
        ent.used_today = 10
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC) - timedelta(hours=2)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.tier == "FREE"
        # Today's allowance stays at the promised SILVER amount; the FREE
        # allowance only takes effect on the next rollover.
        assert ent.daily_allowance == SILVER_ALLOWANCE
        assert ent.used_today == 11

    async def test_rollover_resyncs_allowance_to_tier(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        """On day rollover the stored allowance re-syncs to the current tier."""
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = SILVER_ALLOWANCE  # preserved from a stale seed
        ent.used_today = SILVER_ALLOWANCE - 1
        ent.reset_date = (datetime.now(UTC) - timedelta(days=1)).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.allowed is True
        assert decision.remaining_today == FREE_ALLOWANCE - 1

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.daily_allowance == FREE_ALLOWANCE
        assert ent.used_today == 1


class TestRefundConsume:
    async def test_daily_refund_restores_used_today(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = 2
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.consume_mode == "daily"
        assert (await _reload_entitlement(db_session, ent.id)).used_today == 3

        await refund_consume(
            db_session,
            entitlement_id=decision.entitlement_id,
            consume_mode=decision.consume_mode,
            consume_date=decision.consume_date,
        )
        await db_session.flush()

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.used_today == 2
        assert ent.credit_micros_balance == 0

    async def test_daily_refund_never_goes_negative(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = 0
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        await refund_consume(
            db_session,
            entitlement_id=ent.id,
            consume_mode="daily",
            consume_date=datetime.now(UTC).date(),
        )
        await db_session.flush()

        assert (await _reload_entitlement(db_session, ent.id)).used_today == 0

    async def test_daily_refund_after_rollover_does_not_erase_new_day(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        """Consume stamped day D, midnight rollover resets the row to D+1;
        the late refund for D's consume must NOT erase the new day's
        counter — it only applies while reset_date still equals the
        consume's stamped date."""
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        # Post-rollover state: reset_date is today, used_today=1 is the new
        # day's first legitimate consume.
        ent.used_today = 1
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        yesterday = datetime.now(UTC).date() - timedelta(days=1)

        # Stale refund for yesterday's consume → guard blocks it, no-op.
        await refund_consume(
            db_session,
            entitlement_id=ent.id,
            consume_mode="daily",
            consume_date=yesterday,
        )
        await db_session.flush()
        assert (await _reload_entitlement(db_session, ent.id)).used_today == 1

        # Same-day refund for today's consume still applies.
        await refund_consume(
            db_session,
            entitlement_id=ent.id,
            consume_mode="daily",
            consume_date=datetime.now(UTC).date(),
        )
        await db_session.flush()
        assert (await _reload_entitlement(db_session, ent.id)).used_today == 0

    async def test_credit_refund_restores_balance(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.return_value = "FREE"
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = FREE_ALLOWANCE
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        ent.credit_micros_balance = COST_MICROS * 2
        await db_session.flush()

        decision = await check_and_consume(db_session, binding)
        assert decision.consume_mode == "credit"
        assert (
            await _reload_entitlement(db_session, ent.id)
        ).credit_micros_balance == COST_MICROS

        await refund_consume(
            db_session,
            entitlement_id=decision.entitlement_id,
            consume_mode=decision.consume_mode,
        )
        await db_session.flush()

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.credit_micros_balance == COST_MICROS * 2
        assert ent.used_today == FREE_ALLOWANCE  # daily counter untouched

    async def test_unknown_mode_is_noop(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.daily_allowance = FREE_ALLOWANCE
        ent.used_today = 1
        ent.reset_date = datetime.now(UTC).date()
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()

        await refund_consume(db_session, entitlement_id=ent.id, consume_mode="bogus")
        await db_session.flush()

        ent = await _reload_entitlement(db_session, ent.id)
        assert ent.used_today == 1
        assert ent.credit_micros_balance == 0


class TestRefreshTierIfStale:
    async def test_returns_true_without_http_when_fresh(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "FREE"
        ent.seeded_at = datetime.now(UTC)
        await db_session.flush()
        assert await refresh_tier_if_stale(db_session, ent, "123") is True
        seed_mock.assert_not_awaited()

    async def test_returns_false_on_seed_failure_keeps_tier(
        self, db_session, byo_account, db_user, db_workspace, seed_mock
    ):
        seed_mock.side_effect = SeedUnavailable("timeout")
        binding = await _binding(db_session, byo_account, db_user, db_workspace)
        ent = await _entitlement(db_session, binding)
        ent.tier = "SILVER"
        ent.seeded_at = datetime.now(UTC) - timedelta(hours=2)
        await db_session.flush()
        assert await refresh_tier_if_stale(db_session, ent, "123") is False
        assert ent.tier == "SILVER"  # not updated on failure


class TestProvisionDmUser:
    async def test_provisions_user_workspace_binding_entitlement(
        self, db_session, byo_account
    ):
        binding = await provision_dm_user(
            db_session, byo_account, "7770001", parsed=None
        )
        assert binding.state == ExternalChatBindingState.BOUND
        assert binding.external_peer_id == "7770001"
        assert binding.external_peer_kind == ExternalChatPeerKind.DIRECT

        user = (
            (await db_session.execute(select(User).where(User.id == binding.user_id)))
            .scalars()
            .one()
        )
        assert user.email == "tg7770001@dm.hermes.local"
        assert user.is_active is True

        workspace = (
            (
                await db_session.execute(
                    select(Workspace).where(Workspace.id == binding.workspace_id)
                )
            )
            .scalars()
            .one()
        )
        assert workspace.name == "dm-7770001"

        membership = (
            (
                await db_session.execute(
                    select(WorkspaceMembership).where(
                        WorkspaceMembership.user_id == user.id,
                        WorkspaceMembership.workspace_id == workspace.id,
                    )
                )
            )
            .scalars()
            .one()
        )
        assert membership.is_owner is True

        ent = await _reload_entitlement(
            db_session,
            (
                await db_session.execute(
                    select(ExternalChatEntitlement).where(
                        ExternalChatEntitlement.binding_id == binding.id
                    )
                )
            )
            .scalars()
            .one()
            .id,
        )
        assert ent.tier is None
        assert ent.workspace_id == workspace.id

    async def test_reuses_existing_user_for_same_peer(self, db_session, byo_account):
        existing = User(
            id=uuid.uuid4(),
            email="tg8880002@dm.hermes.local",
            hashed_password="x",
            is_active=True,
            is_superuser=False,
            is_verified=True,
        )
        db_session.add(existing)
        await db_session.flush()

        binding = await provision_dm_user(
            db_session, byo_account, "8880002", parsed=None
        )
        assert binding.user_id == existing.id

    async def test_returns_none_when_binding_exists(
        self, db_session, byo_account, db_user, db_workspace
    ):
        """A peer with ANY existing binding row must not be re-provisioned —
        revoked/pending rows would otherwise be silently replaced."""
        existing = ExternalChatBinding(
            account_id=byo_account.id,
            user_id=db_user.id,
            workspace_id=db_workspace.id,
            state=ExternalChatBindingState.REVOKED,
            external_peer_id="7770001",
            external_peer_kind=ExternalChatPeerKind.DIRECT,
        )
        db_session.add(existing)
        await db_session.flush()

        assert (
            await provision_dm_user(db_session, byo_account, "7770001", parsed=None)
            is None
        )

    async def test_provisioned_user_cannot_log_in(self, db_session, byo_account):
        binding = await provision_dm_user(
            db_session, byo_account, "7770009", parsed=None
        )
        user = (
            (await db_session.execute(select(User).where(User.id == binding.user_id)))
            .scalars()
            .one()
        )
        assert user.is_verified is False
        assert user.hashed_password.startswith("!unusable:")


class TestFetchCredTierContract:
    """fetch_cred_tier must fail closed on any malformed drew payload."""

    @pytest.fixture(autouse=True)
    def _seed_env(self, monkeypatch):
        monkeypatch.setattr(config, "DREW_BASE_URL", "https://drew.test")
        monkeypatch.setattr(config, "NOWING_INTERNAL_TOKEN", "tok")

    @staticmethod
    def _patch_client(monkeypatch, handler):
        # hermes_seed.httpx IS the httpx module — capture the real class
        # before patching or the lambda would call the patched stub.
        real_client = hermes_seed.httpx.AsyncClient
        monkeypatch.setattr(
            hermes_seed.httpx,
            "AsyncClient",
            lambda *a, **kw: real_client(transport=httpx.MockTransport(handler)),
        )

    @pytest.mark.parametrize(
        "payload",
        [
            ["not", "a", "dict"],
            "just-a-string",
            {"ok": False, "tier": "FREE"},
            {"ok": True, "tier": "GOLD"},
            {"ok": True, "tier": "free"},  # case-sensitive
            {"tier": "FREE"},  # missing ok
        ],
    )
    async def test_malformed_payloads_fail_closed(self, monkeypatch, payload):
        self._patch_client(monkeypatch, lambda req: httpx.Response(200, json=payload))
        with pytest.raises(SeedUnavailable):
            await hermes_seed.fetch_cred_tier("123")


class TestShouldAutoProvisionDm:
    def _account(self, **kw):
        base = {
            "platform": ExternalChatPlatform.TELEGRAM,
            "is_system_account": False,
        }
        base.update(kw)
        return SimpleNamespace(**base)

    def _parsed(self, **kw):
        base = {
            "event_kind": "message",
            "external_peer_kind": ExternalChatPeerKind.DIRECT.value,
            "external_peer_id": "123",
            "text": "hi",
        }
        base.update(kw)
        return SimpleNamespace(**base)

    def test_allows_byo_telegram_dm_message(self, monkeypatch):
        monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", True)
        assert _should_auto_provision_dm(self._account(), self._parsed())

    def test_rejects_system_account(self, monkeypatch):
        monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", True)
        assert not _should_auto_provision_dm(
            self._account(is_system_account=True), self._parsed()
        )

    def test_rejects_non_message_events(self, monkeypatch):
        monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", True)
        for kind in ("edited_message", "callback_query", "channel_post"):
            assert not _should_auto_provision_dm(
                self._account(), self._parsed(event_kind=kind)
            )

    def test_rejects_empty_text(self, monkeypatch):
        monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", True)
        assert not _should_auto_provision_dm(self._account(), self._parsed(text="  "))
        assert not _should_auto_provision_dm(self._account(), self._parsed(text=None))

    def test_rejects_when_flag_off(self, monkeypatch):
        monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", False)
        assert not _should_auto_provision_dm(self._account(), self._parsed())


class TestConcurrentConsume:
    async def test_concurrent_consume_is_atomic(self, async_engine):
        """Two racing events against allowance=1 — exactly one wins.

        Uses real committed rows (the db_session outer transaction would
        hide them from a second connection) and cleans up afterwards.
        """
        setup_ids: dict[str, int | str] = {}
        async with AsyncSession(async_engine) as setup:
            user = User(
                id=uuid.uuid4(),
                email=f"conc-{uuid.uuid4().hex[:8]}@dm.hermes.local",
                hashed_password="x",
                is_active=True,
                is_superuser=False,
                is_verified=False,
            )
            setup.add(user)
            await setup.flush()
            workspace = Workspace(
                name=f"dm-conc-{uuid.uuid4().hex[:8]}", user_id=user.id
            )
            setup.add(workspace)
            await setup.flush()
            account = ExternalChatAccount(
                platform=ExternalChatPlatform.TELEGRAM,
                mode=ExternalChatAccountMode.SELF_HOST_BYO,
                is_system_account=False,
                owner_user_id=user.id,
                owner_workspace_id=workspace.id,
                bot_username=f"conc_bot_{uuid.uuid4().hex[:10]}",
                encrypted_credentials="enc",
                cursor_state={},
            )
            setup.add(account)
            await setup.flush()
            binding = ExternalChatBinding(
                account_id=account.id,
                user_id=user.id,
                workspace_id=workspace.id,
                state=ExternalChatBindingState.BOUND,
                external_peer_id=str(9_000_000_000 + uuid.uuid4().int % 10**6),
                external_peer_kind=ExternalChatPeerKind.DIRECT,
            )
            setup.add(binding)
            await setup.flush()
            ent = await ensure_entitlement(setup, binding)
            ent.tier = "FREE"
            ent.daily_allowance = 1
            ent.used_today = 0
            ent.reset_date = datetime.now(UTC).date()
            ent.seeded_at = datetime.now(UTC)
            await setup.flush()
            # Capture ids before commit — expire_on_commit would expire
            # attributes and any lazy reload dies on the closed txn.
            setup_ids = {
                "binding": binding.id,
                "account": account.id,
                "workspace": workspace.id,
                "user": str(user.id),
            }
            await setup.commit()

        try:

            async def _consume():
                async with AsyncSession(async_engine) as session:
                    b = await session.get(ExternalChatBinding, setup_ids["binding"])
                    decision = await check_and_consume(session, b)
                    await session.commit()
                    return decision

            d1, d2 = await asyncio.gather(_consume(), _consume())
            assert sorted([d1.allowed, d2.allowed]) == [False, True]
            denied = d1 if not d1.allowed else d2
            assert denied.reason == "quota_exhausted"
        finally:
            async with AsyncSession(async_engine) as cleanup:
                await cleanup.execute(
                    text(
                        "DELETE FROM external_chat_entitlements WHERE binding_id = :i"
                    ),
                    {"i": setup_ids["binding"]},
                )
                await cleanup.execute(
                    text("DELETE FROM external_chat_bindings WHERE id = :i"),
                    {"i": setup_ids["binding"]},
                )
                await cleanup.execute(
                    text("DELETE FROM external_chat_accounts WHERE id = :i"),
                    {"i": setup_ids["account"]},
                )
                await cleanup.execute(
                    text("DELETE FROM workspaces WHERE id = :i"),
                    {"i": setup_ids["workspace"]},
                )
                await cleanup.execute(
                    text('DELETE FROM "user" WHERE id = :i'),
                    {"i": setup_ids["user"]},
                )
                await cleanup.commit()
