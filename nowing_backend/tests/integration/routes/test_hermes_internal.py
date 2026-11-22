"""Story 6.4: hermes internal DM-quota read endpoint tests.

Covers the auth ladder (unconfigured -> 503, missing/wrong bearer -> 401,
bad peer_id -> 400), the no-binding / no-entitlement shapes, the happy
path, the rollover read-math, and the read-only guarantee (no entitlement
row is ever created by this endpoint).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
import pytest_asyncio
from sqlalchemy import func, select

from app.config import config
from app.db import (
    ExternalChatAccount,
    ExternalChatAccountMode,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatPeerKind,
    ExternalChatPlatform,
)

pytestmark = pytest.mark.integration

INTERNAL_TOKEN = "test-hermes-internal-token-6-4"
PEER_ID = "5550100"
AUTH = {"Authorization": f"Bearer {INTERNAL_TOKEN}"}
QUOTA_URL = "/v1/hermes/dm-quota"


@pytest.fixture(autouse=True)
def _hermes_config(monkeypatch):
    monkeypatch.setattr(config, "NOWING_INTERNAL_TOKEN", INTERNAL_TOKEN)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_FREE", 3)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_BRONZE", 15)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_SILVER", 50)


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
    db_session,
    account,
    user,
    workspace,
    peer_id: str = PEER_ID,
    state: ExternalChatBindingState = ExternalChatBindingState.BOUND,
) -> ExternalChatBinding:
    binding = ExternalChatBinding(
        account_id=account.id,
        user_id=user.id,
        workspace_id=workspace.id,
        state=state,
        external_peer_id=peer_id,
        external_peer_kind=ExternalChatPeerKind.DIRECT,
    )
    db_session.add(binding)
    await db_session.flush()
    return binding


async def _entitlement(db_session, binding, **overrides) -> ExternalChatEntitlement:
    fields = {
        "binding_id": binding.id,
        "workspace_id": binding.workspace_id,
        "tier": "FREE",
        "used_today": 0,
        "daily_allowance": 3,
        "reset_date": datetime.now(UTC).date(),
        "credit_micros_balance": 0,
    }
    fields.update(overrides)
    ent = ExternalChatEntitlement(**fields)
    db_session.add(ent)
    await db_session.flush()
    return ent


async def _get(client, **kwargs):
    params = {"peer_id": PEER_ID}
    params.update(kwargs.pop("params", {}))
    return await client.get(QUOTA_URL, params=params, headers=AUTH, **kwargs)


# ── Auth ladder ──────────────────────────────────────────────────────


async def test_rejects_when_token_unset(client, monkeypatch):
    monkeypatch.setattr(config, "NOWING_INTERNAL_TOKEN", "")
    res = await _get(client)
    assert res.status_code == 503


async def test_rejects_missing_bearer(client):
    res = await client.get(QUOTA_URL, params={"peer_id": PEER_ID})
    assert res.status_code == 401


async def test_rejects_wrong_token(client):
    res = await client.get(
        QUOTA_URL,
        params={"peer_id": PEER_ID},
        headers={"Authorization": "Bearer wrong-token"},
    )
    assert res.status_code == 401


async def test_rejects_non_numeric_peer_id(client):
    res = await _get(client, params={"peer_id": "abc"})
    assert res.status_code == 400


# ── No-binding / not-activated shapes ────────────────────────────────


async def test_no_account_returns_not_activated(client):
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["has_entitlement"] is False
    assert body["tier"] is None
    assert body["remaining_today"] == 0
    assert body["credit_micros_balance"] == 0


async def test_account_without_binding_returns_not_activated(
    client, byo_account
):
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["has_entitlement"] is False
    assert body["tier"] is None


async def test_unknown_bot_username_returns_404(client, byo_account):
    res = await _get(client, params={"bot_username": "no_such_bot"})
    assert res.status_code == 404


async def test_matching_bot_username_resolves(client, db_session, byo_account, db_user, db_workspace):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    await _entitlement(db_session, binding, used_today=1)
    res = await _get(client, params={"bot_username": "@BYO_HERMES_BOT"})
    assert res.status_code == 200
    body = res.json()
    assert body["has_entitlement"] is True
    assert body["remaining_today"] == 2


# ── Happy path + rollover math ───────────────────────────────────────


async def test_happy_path(client, db_session, byo_account, db_user, db_workspace):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    await _entitlement(
        db_session,
        binding,
        tier="FREE",
        used_today=1,
        daily_allowance=3,
        credit_micros_balance=0,
    )
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body == {
        "ok": True,
        "has_entitlement": True,
        "tier": "FREE",
        "remaining_today": 2,
        "daily_allowance": 3,
        "used_today": 1,
        "credit_micros_balance": 0,
    }


async def test_rollover_derives_daily_allowance_without_write(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    yesterday = datetime.now(UTC).date() - timedelta(days=1)
    ent = await _entitlement(
        db_session,
        binding,
        tier="BRONZE",
        used_today=3,
        daily_allowance=3,
        reset_date=yesterday,
        credit_micros_balance=2_000_000,
    )
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["has_entitlement"] is True
    assert body["tier"] == "BRONZE"
    assert body["used_today"] == 0
    assert body["daily_allowance"] == 15
    assert body["remaining_today"] == 15
    assert body["credit_micros_balance"] == 2_000_000

    # Read-only: the stored row must be untouched.
    await db_session.refresh(ent)
    assert ent.used_today == 3
    assert ent.reset_date == yesterday
    assert ent.daily_allowance == 3


async def test_suspended_binding_reports_not_activated(
    client, db_session, byo_account, db_user, db_workspace
):
    # check_and_consume denies SUSPENDED bindings (binding_inactive), so
    # the read must not advertise quota the member cannot consume.
    binding = await _binding(
        db_session,
        byo_account,
        db_user,
        db_workspace,
        state=ExternalChatBindingState.SUSPENDED,
    )
    await _entitlement(db_session, binding, used_today=2)
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["has_entitlement"] is False
    assert body["tier"] is None


async def test_unseeded_entitlement_reports_null_tier(
    client, db_session, byo_account, db_user, db_workspace
):
    # ensure_entitlement can leave a row with tier=None/daily_allowance=0
    # before a successful seed. Same-day it must surface tier:null so the
    # card can tell pending-seed apart from real exhaustion.
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    await _entitlement(
        db_session,
        binding,
        tier=None,
        used_today=0,
        daily_allowance=0,
        credit_micros_balance=0,
    )
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["has_entitlement"] is True
    assert body["tier"] is None
    assert body["remaining_today"] == 0
    assert body["daily_allowance"] == 0


async def test_binding_without_entitlement_does_not_create_row(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    res = await _get(client)
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["has_entitlement"] is False

    count = (
        await db_session.execute(
            select(func.count())
            .select_from(ExternalChatEntitlement)
            .where(ExternalChatEntitlement.binding_id == binding.id)
        )
    ).scalar_one()
    assert count == 0
