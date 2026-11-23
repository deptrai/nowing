"""Long-lived external chat inbox processing.

This module owns the agent-turn execution path for external chat surfaces.
FastAPI calls into it after webhook and BYO long-poll intake persist inbox rows.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config import config
from app.db import (
    ExternalChatAccount,
    ExternalChatAccountMode,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatEventStatus,
    ExternalChatInboundEvent,
    ExternalChatPeerKind,
    ExternalChatPlatform,
    NewChatThread,
    Workspace,
    async_session_maker,
)
from app.db.tenant_scope import set_tenant_scope
from app.gateway.agent_invoke import call_agent_for_gateway
from app.gateway.base.commands import command_name
from app.gateway.bindings import get_or_create_thread_for_binding
from app.gateway.dm_provision import provision_dm_user
from app.gateway.entitlement import check_and_consume, refund_consume
from app.gateway.registry import resolve_platform_bundle
from app.gateway.telegram.commands import INVALID_PAIRING_CODE_TEXT
from app.observability.metrics import record_gateway_inbox_processed
from app.services.inbound_debounce_service import InboundDebounceService
from app.tenant_context import set_request_tenant_context

logger = logging.getLogger(__name__)

SessionMaker = async_sessionmaker[AsyncSession] | Callable[[], AsyncSession]


def _dashboard_url() -> str:
    return config.NEXT_FRONTEND_URL or "/dashboard"


def _active_whatsapp_account_mode() -> ExternalChatAccountMode | None:
    if config.GATEWAY_WHATSAPP_INTAKE_MODE == "cloud":
        return ExternalChatAccountMode.CLOUD_SHARED
    if config.GATEWAY_WHATSAPP_INTAKE_MODE == "baileys":
        return ExternalChatAccountMode.SELF_HOST_BYO
    return None


def _is_inactive_whatsapp_account(account: ExternalChatAccount) -> bool:
    return (
        account.platform == ExternalChatPlatform.WHATSAPP
        and account.mode != _active_whatsapp_account_mode()
    )


async def claim_next_inbound_event(
    session_maker: SessionMaker = async_session_maker,
) -> int | None:
    """Claim the oldest received inbox event for processing."""

    async with session_maker() as session:
        result = await session.execute(
            select(ExternalChatInboundEvent)
            .where(ExternalChatInboundEvent.status == ExternalChatEventStatus.RECEIVED)
            .order_by(ExternalChatInboundEvent.received_at.asc())
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        event = result.scalars().first()
        if event is None:
            return None
        event.status = ExternalChatEventStatus.PROCESSING
        event.attempt_count += 1
        await session.commit()
        return int(event.id)


async def process_inbound_event(
    inbox_id: int,
    session_maker: SessionMaker = async_session_maker,
) -> None:
    """Process one external chat inbox row and mark its terminal status."""

    async with session_maker() as session:
        result = await session.execute(
            select(ExternalChatInboundEvent)
            .where(ExternalChatInboundEvent.id == inbox_id)
            .with_for_update(skip_locked=True)
        )
        event = result.scalars().first()
        if event is None or event.status in {
            ExternalChatEventStatus.PROCESSED,
            ExternalChatEventStatus.IGNORED,
        }:
            return
        if event.status == ExternalChatEventStatus.RECEIVED:
            event.status = ExternalChatEventStatus.PROCESSING
            event.attempt_count += 1
            await session.commit()

    try:
        await _dispatch_inbound_event(inbox_id, session_maker)
    except RuntimeError as exc:
        if str(exc) == "gateway_thread_busy":
            async with session_maker() as session:
                await session.execute(
                    update(ExternalChatInboundEvent)
                    .where(ExternalChatInboundEvent.id == inbox_id)
                    .values(
                        status=ExternalChatEventStatus.RECEIVED,
                        last_error="gateway_thread_busy",
                    )
                )
                await session.commit()
            raise
        await _mark_failed(inbox_id, str(exc), session_maker)
        raise
    except (
        Exception
    ) as exc:  # webhook delivery/processing error; mark event failed and re-raise
        await _mark_failed(inbox_id, str(exc), session_maker)
        raise

    async with session_maker() as session:
        event = await session.get(ExternalChatInboundEvent, inbox_id)
        if event is not None and event.status == ExternalChatEventStatus.PROCESSING:
            event.status = ExternalChatEventStatus.PROCESSED
            event.processed_at = datetime.now(UTC)
            await session.commit()
            record_gateway_inbox_processed(
                platform=event.platform.value, status="processed"
            )


async def _mark_failed(
    inbox_id: int,
    error: str,
    session_maker: SessionMaker,
) -> None:
    async with session_maker() as session:
        await session.execute(
            update(ExternalChatInboundEvent)
            .where(ExternalChatInboundEvent.id == inbox_id)
            .values(status=ExternalChatEventStatus.FAILED, last_error=error)
        )
        await session.commit()


_DM_PROVISION_WELCOME = (
    "\U0001f44b Welcome! You can now chat with Hermes — "
    "send any question about a token or project.\n\n"
    "⚠️ AI analysis is for research only — not financial advice."
)


def _start_args(text: str | None) -> str:
    """Argument portion of a /start command ("" when bare)."""
    parts = (text or "").split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""


# Deep-link payload minted by the drew miniapp trending list
# (``t.me/<bot>?start=ca_<token address>``). Pinned to a full EVM address —
# a loose ``ca_\S+`` could swallow a real 8-char pairing code that happens
# to start with ``ca_`` (token_urlsafe charset allows it).
_CA_DEEPLINK_RE = re.compile(r"^ca_(0x[0-9a-fA-F]{40})$")

# Natural-language stand-in delivered to the agent in place of the raw
# ``/start ca_*`` payload — same pipeline as any DM message (DM gate,
# auto-reply buffer, thread handling all apply unchanged).
_CA_DEEPLINK_TEMPLATE = (
    "[Trending] The user tapped 'Ask the bot' on the DREW trending list "
    "for token contract {ca}. Give a brief analysis of this token."
)


def _ca_deeplink_address(arg: str) -> str | None:
    """Return the token address for a ``ca_*`` /start payload, else None."""
    match = _CA_DEEPLINK_RE.match(arg)
    return match.group(1) if match else None


def _should_auto_provision_dm(account: ExternalChatAccount, parsed) -> bool:
    """True when this inbound event may trigger DM auto-provisioning.

    Deliberately narrow: BYO (non-system) telegram accounts, direct chats,
    genuine ``message`` events carrying text — edited/system/callback/media
    events never create accounts.
    """
    return (
        config.HERMES_DM_AUTO_PROVISION
        and account.platform == ExternalChatPlatform.TELEGRAM
        and not account.is_system_account
        and parsed.event_kind == "message"
        and parsed.external_peer_kind == ExternalChatPeerKind.DIRECT.value
        and bool(parsed.external_peer_id)
        and bool(parsed.text and parsed.text.strip())
    )


def _should_gate_dm_message(account: ExternalChatAccount, parsed) -> bool:
    """True when this inbound event must pass the DM usage gate.

    Same narrow scope as :func:`_should_auto_provision_dm` minus the text
    check — the gate sits after the ``if not parsed.text`` early-return, so
    commands, callbacks and group events never reach it. Edited DM messages
    DO consume a slot: an edit that reaches the agent is a full agent turn,
    and leaving it ungated would hand out unlimited free turns.
    """
    return (
        config.HERMES_DM_GATE_ENABLED
        and account.platform == ExternalChatPlatform.TELEGRAM
        and not account.is_system_account
        and parsed.event_kind in {"message", "edited_message"}
        and parsed.external_peer_kind == ExternalChatPeerKind.DIRECT.value
        and bool(parsed.external_peer_id)
    )


async def _try_provision_dm_user(
    session: AsyncSession,
    account: ExternalChatAccount,
    parsed,
) -> ExternalChatBinding | None:
    """Race-safe DM auto-provision.

    Returns the (new or re-resolved) binding, or ``None`` when the peer
    already has any binding row for this account — revoked/pending rows
    must not be silently replaced. Concurrent first-DM events race on the
    unique ``(account_id, external_peer_id)`` partial index: the loser hits
    :class:`IntegrityError` at flush inside a savepoint and re-resolves the
    winner's committed binding.
    """
    try:
        async with session.begin_nested():
            binding = await provision_dm_user(
                session, account, parsed.external_peer_id, parsed=parsed
            )
    except IntegrityError:
        binding = await _resolve_binding_for_event(session, account, parsed)
    return binding


async def _resolve_binding_for_event(
    session: AsyncSession,
    account: ExternalChatAccount,
    parsed,
) -> ExternalChatBinding | None:
    if account.platform == ExternalChatPlatform.SLACK:
        return await _resolve_slack_thread_binding(session, account, parsed)
    if account.platform == ExternalChatPlatform.DISCORD:
        return await _resolve_discord_thread_binding(session, account, parsed)

    result = await session.execute(
        select(ExternalChatBinding).where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == parsed.external_peer_id,
            ExternalChatBinding.state.in_(
                [ExternalChatBindingState.BOUND, ExternalChatBindingState.SUSPENDED]
            ),
        )
    )
    return result.scalars().first()


async def _resolve_slack_thread_binding(
    session: AsyncSession,
    account: ExternalChatAccount,
    parsed,
) -> ExternalChatBinding | None:
    user_peer_id = parsed.metadata.get("slack_user_peer_id")
    thread_peer_id = (
        parsed.metadata.get("slack_thread_peer_id") or parsed.external_peer_id
    )
    if not user_peer_id or not thread_peer_id:
        return None

    user_result = await session.execute(
        select(ExternalChatBinding).where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == user_peer_id,
            ExternalChatBinding.state.in_(
                [ExternalChatBindingState.BOUND, ExternalChatBindingState.SUSPENDED]
            ),
        )
    )
    user_binding = user_result.scalars().first()
    if user_binding is None:
        return None

    thread_result = await session.execute(
        select(ExternalChatBinding).where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == thread_peer_id,
            ExternalChatBinding.state.in_(
                [ExternalChatBindingState.BOUND, ExternalChatBindingState.SUSPENDED]
            ),
        )
    )
    thread_binding = thread_result.scalars().first()
    if thread_binding is not None:
        return thread_binding

    thread_binding = ExternalChatBinding(
        account_id=account.id,
        user_id=user_binding.user_id,
        workspace_id=user_binding.workspace_id,
        state=ExternalChatBindingState.BOUND,
        external_peer_id=thread_peer_id,
        external_peer_kind=ExternalChatPeerKind.CHANNEL,
        external_thread_id=parsed.metadata.get("thread_ts"),
        external_display_name=parsed.metadata.get("channel_id"),
        external_username=parsed.external_user_id,
        external_metadata={
            "kind": "slack_thread",
            "team_id": parsed.metadata.get("team_id"),
            "channel_id": parsed.metadata.get("channel_id"),
            "thread_ts": parsed.metadata.get("thread_ts"),
            "slack_user_id": parsed.metadata.get("slack_user_id"),
            "user_binding_id": user_binding.id,
        },
    )
    session.add(thread_binding)
    await session.flush()
    return thread_binding


async def _resolve_discord_thread_binding(
    session: AsyncSession,
    account: ExternalChatAccount,
    parsed,
) -> ExternalChatBinding | None:
    user_peer_id = parsed.metadata.get("discord_user_peer_id")
    thread_peer_id = (
        parsed.metadata.get("discord_thread_peer_id") or parsed.external_peer_id
    )
    if not user_peer_id or not thread_peer_id:
        return None

    user_result = await session.execute(
        select(ExternalChatBinding).where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == user_peer_id,
            ExternalChatBinding.state.in_(
                [ExternalChatBindingState.BOUND, ExternalChatBindingState.SUSPENDED]
            ),
        )
    )
    user_binding = user_result.scalars().first()
    if user_binding is None:
        return None

    thread_result = await session.execute(
        select(ExternalChatBinding).where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == thread_peer_id,
            ExternalChatBinding.state.in_(
                [ExternalChatBindingState.BOUND, ExternalChatBindingState.SUSPENDED]
            ),
        )
    )
    thread_binding = thread_result.scalars().first()
    if thread_binding is not None:
        return thread_binding

    thread_binding = ExternalChatBinding(
        account_id=account.id,
        user_id=user_binding.user_id,
        workspace_id=user_binding.workspace_id,
        state=ExternalChatBindingState.BOUND,
        external_peer_id=thread_peer_id,
        external_peer_kind=ExternalChatPeerKind.CHANNEL,
        external_thread_id=parsed.metadata.get("thread_key"),
        external_display_name=parsed.metadata.get("channel_id"),
        external_username=parsed.external_user_id,
        external_metadata={
            "kind": "discord_thread",
            "guild_id": parsed.metadata.get("guild_id"),
            "channel_id": parsed.metadata.get("channel_id"),
            "thread_key": parsed.metadata.get("thread_key"),
            "discord_user_id": parsed.metadata.get("discord_user_id"),
            "user_binding_id": user_binding.id,
        },
    )
    session.add(thread_binding)
    await session.flush()
    return thread_binding


def _reply_target(parsed) -> tuple[str | None, str | None]:
    if parsed.platform == "slack":
        return parsed.metadata.get("channel_id"), parsed.metadata.get("thread_ts")
    if parsed.platform == "discord":
        return parsed.metadata.get("channel_id"), parsed.metadata.get("message_id")
    return parsed.external_peer_id, None


async def _dispatch_inbound_event(
    inbox_id: int,
    session_maker: SessionMaker,
) -> None:
    async with session_maker() as session:
        event = await session.get(ExternalChatInboundEvent, inbox_id)
        if event is None:
            return
        account = await session.get(ExternalChatAccount, event.account_id)
        if account is None:
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "account_missing"
            await session.commit()
            return
        if _is_inactive_whatsapp_account(account):
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "inactive_whatsapp_mode"
            await session.commit()
            return

        try:
            bundle = resolve_platform_bundle(account)
        except RuntimeError as exc:
            event.status = ExternalChatEventStatus.FAILED
            event.last_error = str(exc)
            await session.commit()
            return

        adapter = bundle.adapter
        parsed = adapter.parse_inbound(event.raw_payload or {})
        if parsed.external_peer_id is None:
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "missing_external_peer_id"
            await session.commit()
            return

        _update_account_cursor(account, parsed.metadata.get("update_id"))

        binding = await _resolve_binding_for_event(session, account, parsed)

        if (
            account.platform
            not in {ExternalChatPlatform.SLACK, ExternalChatPlatform.DISCORD}
            and parsed.external_peer_kind != ExternalChatPeerKind.DIRECT.value
            and parsed.event_kind != "callback_query"
        ):
            if hasattr(adapter, "leave_chat"):
                await adapter.leave_chat(external_peer_id=parsed.external_peer_id)
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "group_rejected"
            await session.commit()
            return

        if binding is not None and binding.state == ExternalChatBindingState.SUSPENDED:
            if parsed.event_kind == "callback_query":
                callback_query_id = (parsed.metadata or {}).get("callback_query_id")
                if callback_query_id and hasattr(adapter, "answer_callback_query"):
                    try:
                        await adapter.answer_callback_query(
                            callback_query_id=callback_query_id,
                            text="This chat is suspended.",
                            show_alert=True,
                        )
                    except (
                        Exception
                    ):  # best-effort callback query ack on suspended binding
                        logger.warning(
                            "Failed to answer callback query %s",
                            callback_query_id,
                            exc_info=True,
                        )
            elif parsed.external_peer_id:
                try:
                    await adapter.send_message(
                        external_peer_id=parsed.external_peer_id,
                        text="This chat is suspended.",
                    )
                except (
                    Exception
                ):  # channel adapter failure sending suspended notice; log and drop
                    logger.exception(
                        "Failed to send suspended notice to %s",
                        parsed.external_peer_id,
                    )
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "suspended_binding"
            await session.commit()
            return

        cmd = command_name(parsed.text)
        if cmd == "/start":
            # Bare /start on an unbound BYO-telegram DM auto-provisions
            # instead of answering with pairing instructions; a /start
            # carrying a code keeps the pairing intent and redeems it.
            if (
                binding is None
                and not _start_args(parsed.text)
                and _should_auto_provision_dm(account, parsed)
            ):
                provisioned = await _try_provision_dm_user(session, account, parsed)
                if provisioned is not None:
                    try:
                        await adapter.send_message(
                            external_peer_id=parsed.external_peer_id,
                            text=_DM_PROVISION_WELCOME,
                        )
                    except Exception:  # welcome is best-effort; binding stands
                        logger.exception(
                            "Failed to send DM provision welcome to %s",
                            parsed.external_peer_id,
                        )
                    event.external_chat_binding_id = provisioned.id
                    event.status = ExternalChatEventStatus.PROCESSED
                    event.last_error = None
                    await session.commit()
                    return

            # Story 6.5: ``/start ca_<addr>`` is the trending-list DM
            # deep link (t.me/<bot>?start=ca_<addr>), NOT a pairing code.
            # BYO-telegram DMs only: provision when possible (same path as
            # a bare /start), then rewrite the payload to a natural-language
            # token-context message and fall through to the normal DM
            # pipeline — the usage gate still consumes a slot. Everything
            # else (pairing codes, system accounts, other platforms)
            # keeps the existing handle_start_command behaviour.
            ca_address = (
                _ca_deeplink_address(_start_args(parsed.text))
                if account.platform == ExternalChatPlatform.TELEGRAM
                and not account.is_system_account
                and parsed.external_peer_kind == ExternalChatPeerKind.DIRECT.value
                else None
            )
            if ca_address is not None and parsed.event_kind != "message":
                # Edited/callback re-delivery of the deep link — swallow
                # it silently: the original message event already ran this
                # path, and ``ca_*`` must never reach redeem_pairing_code.
                handled = True
            elif ca_address is not None:
                if binding is None and _should_auto_provision_dm(account, parsed):
                    provisioned = await _try_provision_dm_user(
                        session, account, parsed
                    )
                    if provisioned is not None:
                        try:
                            await adapter.send_message(
                                external_peer_id=parsed.external_peer_id,
                                text=_DM_PROVISION_WELCOME,
                            )
                        except Exception:  # welcome is best-effort; binding stands
                            logger.exception(
                                "Failed to send DM provision welcome to %s",
                                parsed.external_peer_id,
                            )
                        binding = provisioned
                if binding is not None:
                    # Rewritten to a token-context message — skip the pairing
                    # handler entirely and continue the normal DM pipeline.
                    parsed = replace(
                        parsed,
                        text=_CA_DEEPLINK_TEMPLATE.format(ca=ca_address),
                    )
                    handled = False
                else:
                    # ``ca_*`` is a deep-link payload, never a pairing code —
                    # keep it out of redeem_pairing_code. Provision is off or
                    # unavailable: send the same invalid-code reply the
                    # pairing path would (DM_DEEPLINK_PROVISION_OFF UX).
                    await adapter.send_message(
                        external_peer_id=parsed.external_peer_id,
                        text=INVALID_PAIRING_CODE_TEXT,
                    )
                    handled = True
            else:
                handled = await bundle.commands.handle_start_command(
                    session=session, adapter=adapter, event=parsed
                )
            await session.commit()
            if handled:
                return

        if binding is None:
            if parsed.event_kind == "callback_query":
                callback_query_id = (parsed.metadata or {}).get("callback_query_id")
                if callback_query_id and hasattr(adapter, "answer_callback_query"):
                    try:
                        await adapter.answer_callback_query(
                            callback_query_id=callback_query_id
                        )
                    except (
                        Exception
                    ):  # best-effort callback query ack on unbound callback
                        logger.warning(
                            "Failed to answer callback query %s",
                            callback_query_id,
                            exc_info=True,
                        )
                event.status = ExternalChatEventStatus.PROCESSED
                event.last_error = "unbound_callback"
                await session.commit()
                return

            if (
                bundle.auto_bind_owner
                and account.owner_user_id
                and account.owner_workspace_id
            ):
                binding = ExternalChatBinding(
                    account_id=account.id,
                    user_id=account.owner_user_id,
                    workspace_id=account.owner_workspace_id,
                    state=ExternalChatBindingState.BOUND,
                    external_peer_id=parsed.external_peer_id,
                    external_peer_kind=parsed.external_peer_kind,
                    external_display_name=parsed.display_name,
                    external_username=parsed.username,
                    external_metadata=parsed.metadata,
                )
                session.add(binding)
                await session.flush()
            else:
                if _should_auto_provision_dm(account, parsed):
                    binding = await _try_provision_dm_user(session, account, parsed)
                if binding is None:
                    await bundle.commands.send_unbound_onboarding(
                        adapter=adapter,
                        event=parsed,
                        dashboard_url=_dashboard_url(),
                    )
                    event.status = ExternalChatEventStatus.IGNORED
                    event.last_error = "unbound_chat"
                    await session.commit()
                    return

        event.external_chat_binding_id = binding.id

        # Seed tenant GUCs for the rest of dispatch (NewChatThread lookups).
        # set_tenant_scope re-seeds every later transaction (commits reset
        # transaction-local GUCs); set_request_tenant_context covers the
        # current transaction immediately.
        set_tenant_scope(
            workspace_id=binding.workspace_id,
            current_user_id=str(binding.user_id),
        )
        await set_request_tenant_context(
            session,
            workspace_id=binding.workspace_id,
            user_id=str(binding.user_id),
        )

        # Story 24.7: Interrupt active outreach sequences for this Telegram peer.
        if binding and parsed.event_kind == "message":
            from app.services.sequencer_service import SequencerService

            await SequencerService().handle_inbound_interruption(
                workspace_id=binding.workspace_id,
                session=session,
                telegram_chat_id=parsed.external_peer_id,
                text=parsed.text,
                channel="telegram",
                reason="telegram_inbound",
            )

        if parsed.event_kind == "callback_query":
            handler = getattr(bundle.commands, "handle_callback_query", None)
            if handler is not None:
                callback_query_id = (parsed.metadata or {}).get("callback_query_id")
                handler_failed = False
                try:
                    await handler(
                        session=session,
                        adapter=adapter,
                        event=parsed,
                        binding=binding,
                    )
                except (
                    Exception
                ):  # callback query handler execution error; re-raise to fail event
                    handler_failed = True
                    raise
                finally:
                    if (
                        handler_failed
                        and callback_query_id
                        and hasattr(adapter, "answer_callback_query")
                    ):
                        try:
                            await adapter.answer_callback_query(
                                callback_query_id=callback_query_id
                            )
                        except (
                            Exception
                        ):  # best-effort callback query ack after handler failure
                            logger.warning(
                                "Failed to answer callback query %s",
                                callback_query_id,
                                exc_info=True,
                            )
            elif hasattr(adapter, "answer_callback_query"):
                callback_query_id = (parsed.metadata or {}).get("callback_query_id")
                if callback_query_id:
                    try:
                        await adapter.answer_callback_query(
                            callback_query_id=callback_query_id
                        )
                    except (
                        Exception
                    ):  # best-effort callback query ack for unhandled callback
                        logger.warning(
                            "Failed to answer callback query %s",
                            callback_query_id,
                            exc_info=True,
                        )
            event.status = ExternalChatEventStatus.PROCESSED
            await session.commit()
            return

        if cmd == "/help":
            handled = await bundle.commands.handle_help_command(
                adapter=adapter, event=parsed
            )
            if handled:
                event.status = ExternalChatEventStatus.PROCESSED
                await session.commit()
                return
        if cmd == "/new":
            binding.new_chat_thread_id = None
            reply_peer_id, reply_message_id = _reply_target(parsed)
            if reply_peer_id:
                await adapter.send_message(
                    external_peer_id=reply_peer_id,
                    text="Started a new Nowing conversation.",
                    reply_to_message_id=reply_message_id,
                )
            event.status = ExternalChatEventStatus.PROCESSED
            await session.commit()
            return

        if cmd == "/status":
            handled = await bundle.commands.handle_status_command(
                session=session,
                adapter=adapter,
                event=parsed,
                binding=binding,
            )
            if handled:
                event.status = ExternalChatEventStatus.PROCESSED
                await session.commit()
                return

        if cmd == "/run":
            handled = await bundle.commands.handle_run_command(
                session=session,
                adapter=adapter,
                event=parsed,
                binding=binding,
            )
            if handled:
                event.status = ExternalChatEventStatus.PROCESSED
                await session.commit()
                return

        if not (parsed.text or "").strip():
            event.status = ExternalChatEventStatus.IGNORED
            event.last_error = "empty_message"
            await session.commit()
            return

        # Story 24.6: Buffer inbound direct message for auto-reply if the workspace has it enabled.
        workspace = await session.get(Workspace, binding.workspace_id)
        if (
            workspace is not None
            and workspace.auto_reply_enabled
            and parsed.event_kind != "callback_query"
        ):
            try:
                debounce = InboundDebounceService()
                await debounce.buffer_inbound_message(
                    channel=bundle.platform_label,
                    sender_id=parsed.external_user_id or parsed.external_peer_id,
                    text=parsed.text,
                    payload={
                        "workspace_id": workspace.id,
                        "thread_id": str(binding.id),
                        "account_id": account.id,
                        "binding_id": binding.id,
                    },
                )
                event.status = ExternalChatEventStatus.PROCESSED
                event.last_error = "auto_reply_buffered"
                await session.commit()
                return
            except (
                Exception
            ) as e:  # auto-reply buffer failure; fall through to normal agent dispatch
                logger.error("Failed to buffer inbound message for auto-reply: %s", e)
                # Fall through to the normal chat-agent path on buffer failure.

        # Usage gate (story 6.3): reserve one DM slot before any agent work,
        # AFTER the auto-reply buffer — a message that only gets buffered
        # must not burn a slot (auto-reply replies are unmetered by design).
        # The reservation is atomic inside check_and_consume; anything that
        # fails after it refunds the slot on a FRESH session below. Denials
        # are user-visible outcomes — mark PROCESSED, not FAILED, so
        # reconcile does not retry them.
        consumed = False
        decision = None
        try:
            if _should_gate_dm_message(account, parsed):
                try:
                    decision = await check_and_consume(session, binding)
                except Exception:
                    logger.exception(
                        "DM gate check_and_consume failed for inbox %s", inbox_id
                    )
                    # A failed check may have aborted this transaction —
                    # roll it back so the denial commit below succeeds.
                    await session.rollback()
                    decision = None
                if decision is None or not decision.allowed:
                    deny_reason = (
                        "gate_error"
                        if decision is None
                        else (decision.reason or "quota_exhausted")
                    )
                    try:
                        await adapter.send_message(
                            external_peer_id=parsed.external_peer_id,
                            # Only a genuine quota denial pitches the top-up
                            # link — transient/infra failures get a retry
                            # message instead of a paywall.
                            text=(
                                f"{config.HERMES_DM_DENY_TEXT}\n\n"
                                f"{config.HERMES_DM_TOPUP_URL}"
                                if deny_reason == "quota_exhausted"
                                else config.HERMES_DM_ERROR_TEXT
                            ),
                        )
                    except Exception:  # denial reply is best-effort; event still closes
                        logger.exception(
                            "Failed to send DM gate denial to %s",
                            parsed.external_peer_id,
                        )
                    event.status = ExternalChatEventStatus.PROCESSED
                    event.last_error = deny_reason
                    await session.commit()
                    return
                consumed = True
                await session.commit()  # persist the reservation before agent work

            # Story 6.3: one-time research disclaimer before the first agent
            # reply of a DM session — derived from whether get_or_create
            # actually creates a new thread, so an archived thread pointer
            # still counts as a new session.
            old_thread_id = binding.new_chat_thread_id
            thread = await get_or_create_thread_for_binding(session, binding)
            await session.commit()

            if consumed and thread.id != old_thread_id:
                try:
                    await adapter.send_message(
                        external_peer_id=parsed.external_peer_id,
                        text=config.HERMES_DM_DISCLAIMER_TEXT,
                    )
                    await session.commit()
                except Exception:
                    logger.exception("DM disclaimer send failed for inbox %s", inbox_id)

            translator = bundle.translator_factory(adapter, parsed)
            await call_agent_for_gateway(
                session=session,
                binding=binding,
                user_text=parsed.text,
                translator=translator,
                platform_label=bundle.platform_label,
                request_id=event.request_id or f"gateway:{inbox_id}",
            )

            thread = await session.get(NewChatThread, thread.id)
            if thread is not None:
                thread.source = bundle.platform_label
            await session.commit()
        except Exception:
            if consumed and decision is not None:
                try:
                    # The dispatch session may sit in an aborted transaction —
                    # refund on a fresh one so the slot actually comes back.
                    async with session_maker() as refund_session:
                        await refund_consume(
                            refund_session,
                            entitlement_id=decision.entitlement_id,
                            consume_mode=decision.consume_mode,
                            consume_date=decision.consume_date,
                        )
                        await refund_session.commit()
                except Exception:
                    logger.exception(
                        "DM gate refund_consume failed for inbox %s", inbox_id
                    )
            raise


def _update_account_cursor(account: ExternalChatAccount, update_id: object) -> None:
    if update_id is None:
        return
    account.cursor_state = {
        **(account.cursor_state or {}),
        "last_update_id": max(
            int((account.cursor_state or {}).get("last_update_id", 0)),
            int(update_id),
        ),
    }
