"""Story 6.6: hermes internal USDT top-up credit endpoint tests.

Covers the auth ladder (unconfigured -> 503, missing/wrong bearer -> 401,
malformed fields -> 400/422), the no-binding / no-entitlement 404 shape,
the happy-path credit (entitlement balance + journal row + balance_after),
and the tx_hash replay contract (credited:false, balance unchanged).
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
import pytest_asyncio
from sqlalchemy import func, select

from app.config import config
from app.db import (
    DmTopupTransaction,
    ExternalChatAccount,
    ExternalChatAccountMode,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatPeerKind,
    ExternalChatPlatform,
)

pytestmark = pytest.mark.integration

INTERNAL_TOKEN = "test-hermes-internal-token-6-6"
PEER_ID = "5550200"
TX_HASH = "0x" + "ab" * 32
TOPUP_URL = "/v1/hermes/topup"

AUTH = {"Authorization": f"Bearer {INTERNAL_TOKEN}"}


@pytest.fixture(autouse=True)
def _hermes_config(monkeypatch):
    monkeypatch.setattr(config, "NOWING_INTERNAL_TOKEN", INTERNAL_TOKEN)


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


def _body(**overrides) -> dict:
    body = {
        "peer_id": PEER_ID,
        "tx_hash": TX_HASH,
        "pack_id": "pack_5",
        "amount_micros": 5_000_000,
        "usdt_amount": "5.0",
    }
    body.update(overrides)
    return body


async def _post(client, body=None, **kwargs):
    return await client.post(
        TOPUP_URL, json=body if body is not None else _body(), headers=AUTH, **kwargs
    )


# ── Auth ladder ──────────────────────────────────────────────────────


async def test_rejects_when_token_unset(client, monkeypatch):
    monkeypatch.setattr(config, "NOWING_INTERNAL_TOKEN", "")
    res = await _post(client)
    assert res.status_code == 503


async def test_rejects_missing_bearer(client):
    res = await client.post(TOPUP_URL, json=_body())
    assert res.status_code == 401


async def test_rejects_wrong_token(client):
    res = await client.post(
        TOPUP_URL,
        json=_body(),
        headers={"Authorization": "Bearer wrong-token"},
    )
    assert res.status_code == 401


# ── Field validation ─────────────────────────────────────────────────


async def test_rejects_bad_peer_id(client):
    res = await _post(client, body=_body(peer_id="abc"))
    assert res.status_code == 400
    assert res.json()["detail"] == "bad_peer_id"


async def test_rejects_bad_tx_hash(client):
    res = await _post(client, body=_body(tx_hash="not-a-hash"))
    assert res.status_code == 400
    assert res.json()["detail"] == "bad_tx_hash"


async def test_rejects_bad_pack_id(client):
    res = await _post(client, body=_body(pack_id="bad pack!"))
    assert res.status_code == 400
    assert res.json()["detail"] == "bad_pack_id"


async def test_rejects_non_positive_amount_micros(client):
    res = await _post(client, body=_body(amount_micros=0))
    # pydantic Field(gt=0) rejects before the handler -> 422
    assert res.status_code == 422


async def test_rejects_bad_usdt_amount(client):
    res = await _post(client, body=_body(usdt_amount="not-a-number"))
    assert res.status_code == 400
    assert res.json()["detail"] == "bad_usdt_amount"


async def test_rejects_usdt_amount_overflow(client):
    # 1e30 overflows Numeric(30,18) — must 400, not 500.
    res = await _post(client, body=_body(usdt_amount="1e30"))
    assert res.status_code == 400
    assert res.json()["detail"] == "bad_usdt_amount"


# ── No entitlement → 404 no_entitlement ───────────────────────────────


async def test_no_account_returns_404(client):
    res = await _post(client)
    assert res.status_code == 404
    assert res.json()["detail"] == "no_entitlement"


async def test_binding_without_entitlement_returns_404(
    client, db_session, byo_account, db_user, db_workspace
):
    await _binding(db_session, byo_account, db_user, db_workspace)
    res = await _post(client)
    assert res.status_code == 404
    assert res.json()["detail"] == "no_entitlement"


async def test_suspended_binding_returns_404(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(
        db_session,
        byo_account,
        db_user,
        db_workspace,
        state=ExternalChatBindingState.SUSPENDED,
    )
    await _entitlement(db_session, binding)
    res = await _post(client)
    assert res.status_code == 404
    assert res.json()["detail"] == "no_entitlement"


async def test_unknown_bot_username_returns_404(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    await _entitlement(db_session, binding)
    res = await _post(client, body=_body(bot_username="no_such_bot"))
    assert res.status_code == 404
    # drew maps detail != "no_entitlement" to upstream_unavailable — pin it.
    assert res.json()["detail"] == "unknown_account"


# ── Happy path + replay ──────────────────────────────────────────────


async def test_topup_credits_entitlement_and_journals(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    ent = await _entitlement(
        db_session, binding, credit_micros_balance=2_000_000
    )

    res = await _post(client)
    assert res.status_code == 200
    body = res.json()
    assert body == {
        "ok": True,
        "credited": True,
        "already": False,
        "balance": 7_000_000,
    }

    # Journal row exists with the claimed hash and the post-credit balance.
    row = (
        await db_session.execute(
            select(DmTopupTransaction).where(
                DmTopupTransaction.tx_hash == TX_HASH
            )
        )
    ).scalar_one()
    assert row.binding_id == binding.id
    assert row.workspace_id == binding.workspace_id
    assert row.peer_id == PEER_ID
    assert row.pack_id == "pack_5"
    assert row.amount_micros == 5_000_000
    assert row.balance_after == 7_000_000

    await db_session.refresh(ent)
    assert ent.credit_micros_balance == 7_000_000


async def test_replay_same_tx_hash_does_not_double_credit(
    client, db_session, byo_account, db_user, db_workspace
):
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    ent = await _entitlement(db_session, binding)

    first = await _post(client)
    assert first.status_code == 200
    assert first.json()["credited"] is True
    assert first.json()["balance"] == 5_000_000

    second = await _post(client)
    assert second.status_code == 200
    body = second.json()
    assert body["ok"] is True
    assert body["credited"] is False
    assert body["already"] is True
    assert body["balance"] == 5_000_000

    await db_session.refresh(ent)
    assert ent.credit_micros_balance == 5_000_000

    count = (
        await db_session.execute(
            select(func.count())
            .select_from(DmTopupTransaction)
            .where(DmTopupTransaction.tx_hash == TX_HASH)
        )
    ).scalar_one()
    assert count == 1


async def test_mixed_case_tx_hash_dedupes(
    client, db_session, byo_account, db_user, db_workspace
):
    # UNIQUE(tx_hash) is case-sensitive — the endpoint lowercases before
    # claim so 0xAB… and 0xab… are the same payment.
    binding = await _binding(db_session, byo_account, db_user, db_workspace)
    ent = await _entitlement(db_session, binding)

    mixed = "0x" + "".join(
        c.upper() if i % 2 == 0 else c for i, c in enumerate("ab" * 32)
    )
    assert mixed != TX_HASH

    first = await _post(client, body=_body(tx_hash=mixed))
    assert first.status_code == 200
    assert first.json()["credited"] is True

    second = await _post(client)
    assert second.status_code == 200
    body = second.json()
    assert body["ok"] is True
    assert body["credited"] is False
    assert body["already"] is True

    await db_session.refresh(ent)
    assert ent.credit_micros_balance == 5_000_000

    count = (
        await db_session.execute(
            select(func.count())
            .select_from(DmTopupTransaction)
            .where(DmTopupTransaction.tx_hash == TX_HASH)
        )
    ).scalar_one()
    assert count == 1


async def test_same_hash_different_peer_reports_replay_not_credit(
    client, db_session, byo_account, db_user, db_workspace
):
    # tx_hash is globally unique: a hash recorded for peer A replayed by
    # peer B must not credit B (and reports the recorded balance).
    binding_a = await _binding(
        db_session, byo_account, db_user, db_workspace, peer_id="111"
    )
    await _entitlement(db_session, binding_a)
    first = await _post(client, body=_body(peer_id="111"))
    assert first.status_code == 200
    assert first.json()["credited"] is True

    binding_b = await _binding(
        db_session, byo_account, db_user, db_workspace, peer_id="222"
    )
    ent_b = await _entitlement(db_session, binding_b)

    second = await _post(client, body=_body(peer_id="222"))
    assert second.status_code == 200
    body = second.json()
    assert body["credited"] is False
    assert body["already"] is True
    # Cross-peer replay must NOT leak peer A's balance_after — peer B
    # gets its own (still-zero) entitlement balance.
    assert body["balance"] == 0

    await db_session.refresh(ent_b)
    assert ent_b.credit_micros_balance == 0
