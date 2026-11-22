"""Story 6.3: DM usage gate in the gateway inbox processor.

Covers the reserve-before-agent-call contract: allowed DMs consume one
slot, denials reply politely and close PROCESSED, gate errors fail closed,
agent failures refund the reservation, and non-message events stay free.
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
    ChatVisibility,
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
    NewChatThread,
)
from app.gateway.base.adapter import ParsedInboundEvent
from app.gateway.entitlement import ensure_entitlement
from app.gateway.inbox_processor import process_inbound_event
from app.gateway.registry import PlatformBundle
from app.gateway.telegram.commands import TelegramGatewayCommands

pytestmark = pytest.mark.integration

FREE_ALLOWANCE = 3
COST_MICROS = 1_000_000
PEER_ID = "7770001"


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
    """Enable the gate and pin quota knobs for deterministic tests."""
    monkeypatch.setattr(config, "HERMES_DM_GATE_ENABLED", True)
    monkeypatch.setattr(config, "HERMES_DM_AUTO_PROVISION", False)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_FREE", FREE_ALLOWANCE)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_BRONZE", 15)
    monkeypatch.setattr(config, "DM_DAILY_ALLOWANCE_SILVER", 50)
    monkeypatch.setattr(config, "DM_MESSAGE_COST_MICROS", COST_MICROS)
    monkeypatch.setattr(config, "HERMES_TIER_CACHE_TTL_SECONDS", 3600)
    monkeypatch.setattr(
        config,
        "HERMES_DM_TOPUP_URL",
        "https://t.me/drew_meme_fun_reward_bot",
    )
    monkeypatch.setattr(
        config,
        "HERMES_DM_DENY_TEXT",
        "Bạn đã hết lượt phân tích miễn phí hôm nay.",
    )
    monkeypatch.setattr(
        config,
        "HERMES_DM_ERROR_TEXT",
        "Hermes đang bận — bạn thử lại sau vài phút nhé.",
    )
    monkeypatch.setattr(
        config,
        "HERMES_DM_DISCLAIMER_TEXT",
        "⚠️ Phân tích AI chỉ mang tính tham khảo — không phải lời khuyên tài chính.",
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
    return SimpleNamespace(adapter=adapter, bundle=bundle, agent_mock=agent_mock)


async def _byo_account(
    db_session: AsyncSession, user, workspace
) -> ExternalChatAccount:
    """Non-system telegram account — the only kind the gate applies to."""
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
    """Entitlement row with a fresh seed so no drew HTTP call is needed."""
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
    *,
    kind: ExternalChatEventKind = ExternalChatEventKind.MESSAGE,
    peer_id: str = PEER_ID,
) -> ExternalChatInboundEvent:
    event = ExternalChatInboundEvent(
        account_id=account.id,
        platform=ExternalChatPlatform.TELEGRAM,
        event_dedupe_key=f"test-{uuid4()}",
        external_event_id="1",
        external_message_id="1",
        event_kind=kind,
        raw_payload=raw_payload,
        status=ExternalChatEventStatus.RECEIVED,
    )
    db_session.add(event)
    await db_session.commit()
    return event


async def _entitlement_for(
    db_session: AsyncSession, binding_id: int
) -> ExternalChatEntitlement | None:
    # populate_existing: consume/refund run as raw UPDATE ... statements
    # that bypass the ORM identity map — force a fresh read.
    result = await db_session.execute(
        select(ExternalChatEntitlement)
        .where(ExternalChatEntitlement.binding_id == binding_id)
        .execution_options(populate_existing=True)
    )
    return result.scalars().first()


async def _dispatch(db_session: AsyncSession, event: ExternalChatInboundEvent) -> None:
    await process_inbound_event(
        event.id, session_maker=lambda: _session_maker(db_session)
    )


@pytest.mark.asyncio
async def test_allowed_dm_consumes_slot_and_calls_agent(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    ent = await _seeded_entitlement(db_session, binding)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích token XYZ"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="phân tích token XYZ")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.agent_mock.assert_awaited_once()

    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 1
    assert ent.daily_allowance == FREE_ALLOWANCE


@pytest.mark.asyncio
async def test_denied_quota_sends_denial_and_skips_agent(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    ent = await _seeded_entitlement(db_session, binding)
    ent.used_today = FREE_ALLOWANCE  # daily allowance exhausted, no credits
    ent.credit_micros_balance = 0
    await db_session.flush()

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="tiếp tục phân tích"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="tiếp tục phân tích")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    assert event.last_error == "quota_exhausted"
    telegram_bundle.agent_mock.assert_not_awaited()

    telegram_bundle.adapter.send_message.assert_awaited_once()
    kwargs = telegram_bundle.adapter.send_message.call_args.kwargs
    assert kwargs["external_peer_id"] == PEER_ID
    assert config.HERMES_DM_DENY_TEXT in kwargs["text"]
    assert config.HERMES_DM_TOPUP_URL in kwargs["text"]

    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == FREE_ALLOWANCE  # nothing consumed


@pytest.mark.asyncio
async def test_gate_error_denies_fail_closed(
    db_session, db_user, db_workspace, telegram_bundle, gate_config, mocker
):
    """check_and_consume raising must still deny — never a free pass."""
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    mocker.patch(
        "app.gateway.inbox_processor.check_and_consume",
        new=AsyncMock(side_effect=RuntimeError("db down")),
    )

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích token XYZ"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="phân tích token XYZ")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    assert event.last_error == "gate_error"
    telegram_bundle.agent_mock.assert_not_awaited()
    telegram_bundle.adapter.send_message.assert_awaited_once()
    kwargs = telegram_bundle.adapter.send_message.call_args.kwargs
    # Transient gate failure gets the retry text, not the paywall pitch.
    assert kwargs["text"] == config.HERMES_DM_ERROR_TEXT
    assert config.HERMES_DM_TOPUP_URL not in kwargs["text"]


@pytest.mark.asyncio
async def test_agent_failure_refunds_consumed_slot(
    db_session, db_user, db_workspace, telegram_bundle, gate_config, mocker
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    telegram_bundle.agent_mock.side_effect = RuntimeError("agent exploded")

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích token XYZ"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="phân tích token XYZ")
    )

    # process_inbound_event marks the event FAILED then re-raises.
    with pytest.raises(RuntimeError, match="agent exploded"):
        await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.FAILED
    telegram_bundle.agent_mock.assert_awaited_once()

    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 0  # reservation refunded


@pytest.mark.asyncio
async def test_flag_off_skips_gate_entirely(
    db_session, db_user, db_workspace, telegram_bundle, monkeypatch
):
    monkeypatch.setattr(config, "HERMES_DM_GATE_ENABLED", False)
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    # No entitlement row seeded — flag OFF must not even look one up.

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích token XYZ"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="phân tích token XYZ")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.agent_mock.assert_awaited_once()
    assert await _entitlement_for(db_session, binding.id) is None


@pytest.mark.asyncio
async def test_status_command_is_free_no_consume(
    db_session, db_user, db_workspace, telegram_bundle, gate_config, mocker
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    consume_spy = mocker.patch(
        "app.gateway.inbox_processor.check_and_consume",
        new=AsyncMock(),
    )

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(text="/status")
    event = await _inbound_event(db_session, account, _message_payload(text="/status"))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    consume_spy.assert_not_awaited()
    telegram_bundle.agent_mock.assert_not_awaited()

    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 0


@pytest.mark.asyncio
async def test_first_dm_sends_disclaimer_once(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="hello hermes"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="hello hermes")
    )

    await _dispatch(db_session, event)

    texts = [
        c.kwargs.get("text")
        for c in telegram_bundle.adapter.send_message.call_args_list
    ]
    assert config.HERMES_DM_DISCLAIMER_TEXT in texts

    # Second message on the same binding: thread exists → no disclaimer.
    telegram_bundle.adapter.send_message.reset_mock()
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="and another question"
    )
    event2 = await _inbound_event(
        db_session,
        account,
        _message_payload(text="and another question"),
    )
    await _dispatch(db_session, event2)

    texts2 = [
        c.kwargs.get("text")
        for c in telegram_bundle.adapter.send_message.call_args_list
    ]
    assert config.HERMES_DM_DISCLAIMER_TEXT not in texts2


@pytest.mark.asyncio
async def test_edited_message_consumes_slot(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """An edited DM reaches the agent = a full turn → it must consume."""
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích lại token XYZ", event_kind="edited_message"
    )
    event = await _inbound_event(
        db_session,
        account,
        _message_payload(text="phân tích lại token XYZ"),
        kind=ExternalChatEventKind.EDITED_MESSAGE,
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    telegram_bundle.agent_mock.assert_awaited_once()
    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 1


@pytest.mark.asyncio
async def test_whitespace_text_ignored_no_consume(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(text="   ")
    event = await _inbound_event(db_session, account, _message_payload(text="   "))

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.IGNORED
    assert event.last_error == "empty_message"
    telegram_bundle.agent_mock.assert_not_awaited()
    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 0


@pytest.mark.asyncio
async def test_auto_reply_buffered_dm_not_consumed(
    db_session, db_user, db_workspace, telegram_bundle, gate_config, mocker
):
    """Gate sits AFTER the auto-reply buffer — buffered messages stay free."""
    db_workspace.auto_reply_enabled = True
    await db_session.flush()
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    debounce_cls = mocker.patch("app.gateway.inbox_processor.InboundDebounceService")
    debounce_cls.return_value.buffer_inbound_message = AsyncMock()
    consume_spy = mocker.patch(
        "app.gateway.inbox_processor.check_and_consume",
        new=AsyncMock(),
    )
    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="phân tích token XYZ"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="phân tích token XYZ")
    )

    await _dispatch(db_session, event)

    await db_session.refresh(event)
    assert event.status == ExternalChatEventStatus.PROCESSED
    assert event.last_error == "auto_reply_buffered"
    consume_spy.assert_not_awaited()
    telegram_bundle.agent_mock.assert_not_awaited()
    ent = await _entitlement_for(db_session, binding.id)
    assert ent.used_today == 0


@pytest.mark.asyncio
async def test_disclaimer_resent_when_thread_pointer_archived(
    db_session, db_user, db_workspace, telegram_bundle, gate_config
):
    """A stale non-NULL pointer that resolves to a NEW thread still counts
    as a new session → disclaimer must fire again."""
    account = await _byo_account(db_session, db_user, db_workspace)
    binding = await _bound_binding(db_session, account, db_user, db_workspace)
    await _seeded_entitlement(db_session, binding)
    # A real archived thread the binding still points at — get_or_create
    # will mint a fresh one, so the session counts as new.
    old_thread = NewChatThread(
        title="old",
        workspace_id=db_workspace.id,
        visibility=ChatVisibility.PRIVATE,
        source="telegram",
        archived=True,
    )
    db_session.add(old_thread)
    await db_session.flush()
    binding.new_chat_thread_id = old_thread.id
    await db_session.flush()

    telegram_bundle.adapter.parse_inbound.return_value = _parsed_message(
        text="quay lại sau archive"
    )
    event = await _inbound_event(
        db_session, account, _message_payload(text="quay lại sau archive")
    )

    await _dispatch(db_session, event)

    texts = [
        c.kwargs.get("text")
        for c in telegram_bundle.adapter.send_message.call_args_list
    ]
    assert config.HERMES_DM_DISCLAIMER_TEXT in texts
    telegram_bundle.agent_mock.assert_awaited_once()
