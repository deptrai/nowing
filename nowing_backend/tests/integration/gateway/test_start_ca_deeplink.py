"""Story 6.5: ``/start ca_<addr>`` DM deep link from the trending list.

The drew miniapp mints ``t.me/<bot>?start=ca_<token>`` links. On the
nowing side the ``ca_*`` payload must NOT go through pairing-code
redemption: bound BYO-telegram DMs get the payload rewritten to a
token-context message and continue through the normal gated DM pipeline,
unbound auto-provisionable DMs get provisioned first, and everything
else (provision off, system accounts, non-``ca_`` payloads) keeps the
existing ``handle_start_command`` behaviour.
"""

from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db import (
    ExternalChatAccount,
    ExternalChatAccountMode,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEntitlement,
    ExternalChatEventKind,
    ExternalChatEventStatus,
    ExternalChatInboundEvent,
    ExternalChatPeerKind,
    ExternalChatPlatform,
)
from app.gateway.base.adapter import ParsedInboundEvent
from app.gateway.entitlement import ensure_entitlement
from app.gateway.inbox_processor import process_inbound_event
from app.gateway.registry import PlatformBundle
from app.gateway.telegram.commands import TelegramGatewayCommands

pytestmark = pytest.mark.integration

FREE_ALLOWANCE = 3
PEER_ID = "7770001"
TOKEN_CA = "0x" + "ab" * 20  # 42-char EVM address
START_TEXT = f"/start ca_{TOKEN_CA}"
REWRITTEN_MARKER = "[Trending]"


class _TestSessionContext:
    """Context manager that yields an existing test session without closing it."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def __aenter__(self) -> AsyncSession:
        return self._session

    async def __aexit__(self, *args: object) -> None:
        return None


def _session_maker(session: AsyncSession):
    return _TestSessionContext(session)


def _message_payload(*, text: str, peer_id: str = PEER_ID) -> dict[str, Any]:
    return {
        "update_id": 1,
        "message": {
            "message_id": 1,
            "chat": {"id": int(peer_id), "type": "private"},
            "from": {"id": 111, "first_name": "Test", "username": "testuser"},
            "text": text,
        },
    }


def _parsed_message(
    *, text: str, peer_id: str = PEER_ID, event_kind: str = "message"
) -> ParsedInboundEvent:
    return ParsedInboundEvent(
        platform="telegram",
        event_kind=event_kind,
        external_peer_id=peer_id,
        external_peer_kind="direct",
        external_message_id="1",
        external_user_id="111",
        text=text,
        raw_payload={},
        display_name="Test",
        username="testuser",
        metadata={"update_id": 1, "chat_type": "private"},
    )


@pytest.fixture
def gate_config(monkeypatch):
    """Enable the DM gate with deterministic quota knobs."""
    monkeypatch.setattr(config, "HERMES_DM_GATE_ENABLED", True)
    monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", False)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_FREE", FREE_ALLOWANCE)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_BRONZE", 15)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_SILVER", 50)
    monkeypatch.setattr(config, "DM_MESSAGE_COST_MICROS", 1_000_000)
    monkeypatch.setattr(config, "HERMES_TIER_CACHE_TTL_SECONDS", 3600)
    monkeypatch.setattr(config, "HERMES_DM_TOPUP_URL", "https://t.me/topup")
    monkeypatch.setattr(config, "HERMES_DM_DENY_TEXT", "Bạn đã hết lượt hôm nay.")
    monkeypatch.setattr(config, "HERMES_DM_ERROR_TEXT", "Hermes đang bận.")
    monkeypatch.setattr(
        config,
        "HERMES_DM_DISCLAIMER_TEXT",
        "⚠️ Phân tích AI chỉ mang tính tham khảo.",
    )


@pytest.fixture
def telegram_bundle(mocker):
    """Platform bundle with a mocked adapter and real telegram commands."""
    adapter = MagicMock()
    adapter.send_message = AsyncMock()
    adapter.edit_message = AsyncMock()
    adapter.answer_callback_query = AsyncMock()
    adapter.parse_inbound = MagicMock()

    bundle = PlatformBundle(
        adapter=adapter,
        commands=TelegramGatewayCommands(),
        platform_label="telegram",
        translator_factory=lambda _adapter, _event: MagicMock(),
        auto_bind_owner=False,
    )
    mocker.patch(
        "app.gateway.inbox_processor.resolve_platform_bundle", return_value=bundle
    )
    agent_mock = mocker.patch(
        "app.gateway.inbox_processor.call_agent_for_gateway",
        new=AsyncMock(),
    )
    # ca_* must never reach pairing redemption; spy on the real import site
    # inside telegram/commands.py.
    redeem_spy = mocker.patch(
        "app.gateway.telegram.commands.redeem_pairing_code",
        new=AsyncMock(return_value=None),
    )
    return SimpleNamespace(
        adapter=adapter, bundle=bundle, agent_mock=agent_mock, redeem_spy=redeem_spy
    )


async def _byo_account(
    db_session: AsyncSession, user, workspace
) -> ExternalChatAccount:
    account = ExternalChatAccount(
        platform=ExternalChatPlatform.TELEGRAM,
        mode=ExternalChatAccountMode.SELF_HOST_BYO,
        is_system_account=False,
        owner_user_id=user.id,
        owner_workspace_id=workspace.id,
        bot_username="byo_hermes_bot",
        encrypted_credentials="enc",
        cursor_state={},
    )
    db_session.add(account)
    await db_session.flush()
    return account


async def _system_account(db_session: AsyncSession) -> ExternalChatAccount:
    account = ExternalChatAccount(
        platform=ExternalChatPlatform.TELEGRAM,
        mode=ExternalChatAccountMode.CLOUD_SHARED,
        is_system_account=True,
        bot_username="nowing_bot",
        webhook_secret="secret",
        cursor_state={},
    )
    db_session.add(account)
    await db_session.flush()
    return account


async def _bound_binding(
    db_session: AsyncSession,
    account: ExternalChatAccount,
    user,
    workspace,
    *,
    peer_id: str = PEER_ID,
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


async def _seeded_entitlement(
    db_session: AsyncSession, binding: ExternalChatBinding, *, tier: str = "FREE"
) -> ExternalChatEntitlement:
    ent = await ensure_entitlement(db_session, binding)
    ent.tier = tier
    ent.daily_allowance = FREE_ALLOWANCE
    ent.used_today = 0
    ent.reset_date = datetime.now(UTC).date()
    ent.seeded_at = datetime.now(UTC)
    await db_session.flush()
    return ent


async def _inbound_event(
    db_session: AsyncSession,
    account: ExternalChatAccount,
    raw_payload: dict[str, Any],
) -> ExternalChatInboundEvent:
    event = ExternalChatInboundEvent(
        account_id=account.id,
        platform=ExternalChatPlatform.TELEGRAM,
        event_dedupe_key=f"test-{uuid4()}",
        external_event_id="1",
        external_message_id="1",
        event_kind=ExternalChatEventKind.MESSAGE,
        raw_payload=raw_payload,
        status=ExternalChatEventStatus.RECEIVED,
    )
    db_session.add(event)
    await db_session.commit()
    return event


async def _dispatch(db_session: AsyncSession, event: ExternalChatInboundEvent) -> None:
    await process_inbound_event(
        event.id, session_maker=lambda: _session_maker(db_session)
    )


def _agent_user_text(agent_mock) -> str:
    return agent_mock.await_args.kwargs["user_text"]


def _sent_texts(adapter) -> list[str]:
    return [c.kwargs.get("text") for c in adapter.send_message.call_args_list]


@pytest.mark.asyncio
async def test_ca_deeplink_bound_rewrites_and_reaches_agent(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """Bound BYO DM: /start ca_* → token-context message through the gate."""
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    ent = await _seeded_entitlement(db_session, binding)

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT
    )
    event = await _inbound_event(db_session, account, _message_payload(text=START_TEXT))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.agent_mock.assert_awaited_once()

    user_text = _agent_user_text(telegram_bundle.agent_mock)
    assert REWRITTEN_MARKER in user_text
    assert TOKEN_CA in user_text
    assert not user_text.startswith("/start")

    # Never touched pairing redemption, never sent the invalid-code reply.
    telegram_bundle.redeem_spy.assert_not_awaited()
    assert not any("pairing code is invalid" in (t or "") for t in _sent_texts(telegram_bundle.adapter))

    # The rewritten message is a normal DM turn → gate consumed a slot.
    ent = (
        await db_session.execute(
            select(ExternalChatEntitlement)
            .where(ExternalChatEntitlement.binding_id == binding.id)
            .execution_options(populate_existing=True)
        )
    ).scalars().first()
    assert ent.used_today == 1


@pytest.mark.asyncio
async def test_ca_deeplink_unbound_provisions_then_reaches_agent(
    db_session, db_user, db_workspace, telegram_bundle, gate_config, monkeypatch, mocker
):
    """Unbound BYO DM + auto-provision on: provision → welcome → context."""
    monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", True)
    # Provisioned entitlements seed lazily via the drew cred-tier endpoint —
    # stub it so the gate can consume without HTTP.
    mocker.patch(
        "app.gateway.entitlement.fetch_cred_tier",
        new=AsyncMock(return_value="FREE"),
    )

    account = await _byo_account(db_session, db_user, db_workspace)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT
    )
    event = await _inbound_event(db_session, account, _message_payload(text=START_TEXT))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED

    binding = (
        await db_session.execute(
            select(ExternalChatBinding).where(
                ExternalChatBinding.account_id == account.id,
                ExternalChatBinding.external_peer_id == PEER_ID,
            )
        )
    ).scalars().first()
    assert binding is not None
    assert binding.state == ExternalChatBindingState.BOUND

    texts = _sent_texts(telegram_bundle.adapter)
    assert any("Welcome" in (t or "") for t in texts)

    telegram_bundle.agent_mock.assert_awaited_once()
    user_text = _agent_user_text(telegram_bundle.agent_mock)
    assert REWRITTEN_MARKER in user_text
    assert TOKEN_CA in user_text
    telegram_bundle.redeem_spy.assert_not_awaited()


@pytest.mark.asyncio
async def test_ca_deeplink_provision_off_replies_invalid_code(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """Unbound BYO DM + provision off: invalid-code reply, no redeem call."""
    account = await _byo_account(db_session, db_user, db_workspace)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT
    )
    event = await _inbound_event(db_session, account, _message_payload(text=START_TEXT))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.agent_mock.assert_not_awaited()
    # ``ca_*`` never reaches pairing redemption — the dispatcher replies
    # with the same invalid-code text directly (spec Always clause; matrix
    # DM_DEEPLINK_PROVISION_OFF keeps the same user-visible UX).
    telegram_bundle.redeem_spy.assert_not_awaited()
    assert any(
        "pairing code is invalid" in (t or "") for t in _sent_texts(telegram_bundle.adapter)
    )


@pytest.mark.asyncio
async def test_ca_deeplink_bound_quota_exhausted_denies(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """Bound BYO DM with exhausted quota: rewritten message hits the gate's
    deny path like any DM — no agent call, no pairing redeem, deny text."""
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    ent = await _seeded_entitlement(db_session, binding)
    ent.used_today = FREE_ALLOWANCE  # daily allowance exhausted, no credits
    ent.credit_micros_balance = 0
    await db_session.flush()

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT
    )
    event = await _inbound_event(db_session, account, _message_payload(text=START_TEXT))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    assert event.last_error == "quota_exhausted"
    telegram_bundle.agent_mock.assert_not_awaited()
    telegram_bundle.redeem_spy.assert_not_awaited()

    telegram_bundle.adapter.send_message.assert_awaited_once()
    kwargs = telegram_bundle.adapter.send_message.call_args.kwargs
    assert config.HERMES_DM_DENY_TEXT in kwargs["text"]

    ent = (
        await db_session.execute(
            select(ExternalChatEntitlement)
            .where(ExternalChatEntitlement.binding_id == binding.id)
            .execution_options(populate_existing=True)
        )
    ).scalars().first()
    assert ent.used_today == FREE_ALLOWANCE  # nothing consumed


@pytest.mark.asyncio
async def test_ca_prefix_pairing_code_takes_pairing_path(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """Regression: a real pairing code that happens to start with ``ca_``
    (8-char urlsafe) must still reach redeem_pairing_code — it is not a
    deep-link address and must not be rewritten/provisioned."""
    account = await _byo_account(db_session, db_user, db_workspace)
    await _bound_binding(db_session, account, db_user, db_workspace)

    code = "ca_AbC12z"  # pairing-code-shaped, not a 0x address
    start = f"/start {code}"
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(text=start)
    event = await _inbound_event(db_session, account, _message_payload(text=start))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.redeem_spy.assert_awaited_once()
    assert telegram_bundle.redeem_spy.await_args.kwargs["code"] == code
    telegram_bundle.agent_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_ca_deeplink_system_account_keeps_pairing_path(
    db_session, telegram_bundle, gate_config
):
    """System-account chats are out of scope — /start ca_* stays pairing."""
    account = await _system_account(db_session)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT, peer_id="5550001"
    )
    event = await _inbound_event(
        db_session,
        account,
        _message_payload(text=START_TEXT, peer_id="5550001"),
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    telegram_bundle.agent_mock.assert_not_awaited()
    telegram_bundle.redeem_spy.assert_awaited_once()


@pytest.mark.asyncio
async def test_pairing_code_payload_unchanged(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """Regression: /start <pairing code> still redeems via redeem_pairing_code."""
    account = await _byo_account(db_session, db_user, db_workspace)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="/start abc123XY"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="/start abc123XY")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    telegram_bundle.redeem_spy.assert_awaited_once()
    assert telegram_bundle.redeem_spy.await_args.kwargs["code"] == "abc123XY"
    telegram_bundle.agent_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_ca_deeplink_edited_message_swallowed(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """edited_message /start ca_* is swallowed: no redeem, no agent, no reply."""
    account = await _byo_account(db_session, db_user, db_workspace)
    await _bound_binding(db_session, account, db_user, db_workspace)

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text=START_TEXT, event_kind="edited_message"
    )
    event = await _inbound_event(db_session, account, _message_payload(text=START_TEXT))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.redeem_spy.assert_not_awaited()
    telegram_bundle.agent_mock.assert_not_awaited()
    telegram_bundle.adapter.send_message.assert_not_awaited()
