"""Auto-provision DM users for BYO telegram accounts (Story 6.2).

When ``HERMES_DM_AUTO_PROVISION`` is on and a direct telegram message
arrives with no binding, the inbox processor calls
:func:`provision_dm_user` to create, in a single transaction:

* a synthetic ``User`` (``tg<peer>@dm.hermes.local`` — reused by email if
  the same peer already exists, e.g. DMing a second BYO account);
* a ``Workspace`` named ``dm-<peer>`` with default Owner/Editor/Viewer
  roles + owner membership (satisfies the binding auth invariant);
* a ``BOUND`` :class:`ExternalChatBinding` for ``(account, peer)``;
* an :class:`ExternalChatEntitlement` row with ``tier=NULL`` — the tier is
  seeded lazily on first consume via the drew cred-tier endpoint.
"""

from __future__ import annotations

import logging
import re
import secrets
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import (
    ExternalChatAccount,
    ExternalChatBinding,
    ExternalChatBindingState,
    ExternalChatPeerKind,
    User,
    Workspace,
)
from app.gateway.base.adapter import ParsedInboundEvent
from app.gateway.entitlement import ensure_entitlement

logger = logging.getLogger(__name__)

_DM_EMAIL_DOMAIN = "dm.hermes.local"


def _dm_email(peer_id: str) -> str:
    local = re.sub(r"[^A-Za-z0-9._-]", "", peer_id) or "unknown"
    return f"tg{local}@{_DM_EMAIL_DOMAIN}"


async def provision_dm_user(
    session: AsyncSession,
    account: ExternalChatAccount,
    peer_id: str,
    *,
    parsed: ParsedInboundEvent | None = None,
) -> ExternalChatBinding | None:
    """Provision user + workspace + binding + entitlement; return the binding.

    Returns None when the peer already has ANY binding row for this account —
    revoked/pending bindings must not be silently re-provisioned (revoke would
    be meaningless, and a pending pairing must stay redeemable via /start).
    """
    # Lazy import: app.routes.workspaces.core pulls in the route layer, which
    # is heavy and could cycle back into gateway imports at module load time.
    from app.routes.workspaces.core import create_default_roles_and_membership

    existing_binding_id = await session.scalar(
        select(ExternalChatBinding.id)
        .where(
            ExternalChatBinding.account_id == account.id,
            ExternalChatBinding.external_peer_id == peer_id,
        )
        .limit(1)
    )
    if existing_binding_id is not None:
        return None

    email = _dm_email(peer_id)
    user = (
        await session.execute(select(User).where(User.email == email))
    ).scalars().first()
    if user is None:
        user = User(
            id=uuid.uuid4(),
            email=email,
            # Unusable-password marker ('!' prefix): DM users can never log in.
            hashed_password=f"!unusable:{secrets.token_hex(16)}",
            is_active=True,
            is_superuser=False,
            is_verified=False,
            display_name=(
                parsed.display_name
                if parsed is not None and parsed.display_name
                else None
            ),
        )
        session.add(user)
        await session.flush()

    workspace = Workspace(name=f"dm-{peer_id}"[:100], user_id=user.id)
    session.add(workspace)
    await session.flush()
    await create_default_roles_and_membership(session, workspace.id, user.id)

    binding = ExternalChatBinding(
        account_id=account.id,
        user_id=user.id,
        workspace_id=workspace.id,
        state=ExternalChatBindingState.BOUND,
        external_peer_id=peer_id,
        external_peer_kind=ExternalChatPeerKind.DIRECT,
        external_display_name=parsed.display_name if parsed is not None else None,
        external_username=parsed.username if parsed is not None else None,
        external_metadata=(
            dict(parsed.metadata)
            if parsed is not None and parsed.metadata
            else {}
        ),
    )
    session.add(binding)
    await session.flush()

    await ensure_entitlement(session, binding)
    logger.info(
        "provisioned DM user for account %s peer %s -> user %s workspace %s",
        account.id,
        peer_id,
        user.id,
        workspace.id,
    )
    return binding
