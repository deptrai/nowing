"""REST routes for Lead Intelligence Panel and Company Graph (Story 21.4)."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth.context import AuthContext
from app.db import (
    CompanyDecisionMaker,
    Lead,
    LinkedinJob,
    Permission,
    VerifiedContact,
    WorkspaceMembership,
    get_async_session,
)
from app.dependencies.auth import RequirePatScope, RequirePermission
from app.lead_intelligence.reverse_icp import ReverseIcpService
from app.lead_intelligence.schemas import (
    CompanyGraphRead,
    DecisionMakerRead,
    HiringSignalRead,
    InvalidContactRefundResponse,
    InvalidPhoneReportRequest,
    LeadListResponse,
    LeadRead,
    LeadStatusUpdate,
    LegalEntityRead,
    PhoneRefundResponse,
    PhoneResolutionRequest,
    PhoneResolutionResponse,
    PhoneVerificationResultRequest,
    ReverseIcpRequest,
    ReverseIcpResponse,
    TenderSummaryRead,
)
from app.proprietary.platforms.crawler.fast_crawler import (
    FastCrawlerTimeoutError,
    SSRFProtectionError,
)
from app.services.billing_service import BillingService
from app.services.phone_waterfall_service import PhoneWaterfallService
from app.tasks.phone_waterfall_worker import resolve_phone_waterfall_task
from app.tenant_context import set_request_tenant_context
from app.users import get_auth_context, require_superuser
from app.utils.rbac import (
    _enforce_api_access_gate,
    get_user_membership,
    get_user_permissions,
    has_permission,
)

logger = logging.getLogger(__name__)

router = APIRouter()


def _escape_ilike_term(term: str) -> str:
    """Escape special SQL ILIKE pattern characters (%, _, !)."""
    return term.replace("!", "!!").replace("%", "!%").replace("_", "!_")


def _can_view_all_leads(membership: WorkspaceMembership | None) -> bool:
    """Owners and members with lead-management permissions may view all leads."""
    if not membership:
        return False
    if membership.is_owner:
        return True
    if membership.role and membership.role.permissions:
        perms = membership.role.permissions
        return has_permission(perms, Permission.LEADS_WRITE.value) or has_permission(
            perms, Permission.CRM_WRITE.value
        )
    return False


async def _set_lead_tenant_context(
    session: AsyncSession,
    workspace_id: int,
    membership: WorkspaceMembership,
) -> None:
    """Set RLS GUCs including the calling user's lead visibility."""
    user_id = str(membership.user_id) if membership and membership.user_id else None
    is_lead_admin = "true" if _can_view_all_leads(membership) else "false"
    await set_request_tenant_context(
        session,
        workspace_id=workspace_id,
        user_id=user_id,
        is_lead_admin=is_lead_admin,
    )


async def _require_lead_visible(
    session: AsyncSession,
    workspace_id: int,
    lead_id: UUID,
    membership: WorkspaceMembership,
) -> Lead:
    """Fetch a lead and fail closed if the caller may not view it."""
    lead = await session.get(
        Lead,
        (lead_id, workspace_id),
        options=[selectinload(Lead.verified_contacts)],
    )
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    user_id = membership.user_id if membership else None
    if not _can_view_all_leads(membership) and lead.assigned_to_user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    return lead


def _map_lead_to_read(lead: Lead) -> LeadRead:
    """Map DB Lead entity to Pydantic LeadRead model.

    Never decrypt PII in list responses unless the first verified contact is
    unlocked. Encrypted values are redacted by the mask helpers for locked
    contacts. Contact metadata (contact_id, is_unlocked, is_valid,
    consent_status) is exposed so the UI can render unlock/DNC affordances.
    """
    raw_contacts = []
    if getattr(lead, "verified_contacts", None):
        raw_contacts = [
            c
            for c in lead.verified_contacts
            if getattr(c, "phone", None) or getattr(c, "email", None)
        ]
    first_contact = next(
        (c for c in raw_contacts if getattr(c, "is_unlocked", False)),
        raw_contacts[0] if raw_contacts else None,
    )

    from app.services.pii.mask import mask_email, mask_name, mask_phone
    from app.services.pii.verified_contact_encryption import VerifiedContactEncryption

    enc = VerifiedContactEncryption()

    def _decrypt_pii(value: str | None) -> str | None:
        if not value:
            return None
        if enc.is_encrypted(value):
            try:
                return enc.decrypt(value)
            except Exception:  # decryption failure → return None fallback
                return None
        return value

    raw_phone = (
        getattr(first_contact, "phone", None)
        if first_contact
        else getattr(lead, "phone", None)
    )
    raw_email = getattr(first_contact, "email", None) if first_contact else None
    raw_name = getattr(first_contact, "name", None) if first_contact else None

    is_unlocked = bool(getattr(first_contact, "is_unlocked", False))
    plain_phone = _decrypt_pii(raw_phone)
    plain_email = _decrypt_pii(raw_email)
    plain_name = _decrypt_pii(raw_name)
    if is_unlocked:
        first_phone = plain_phone
        first_email = plain_email
        first_name = plain_name
    else:
        first_phone = mask_phone(plain_phone) if plain_phone else None
        first_email = mask_email(plain_email) if plain_email else None
        first_name = mask_name(plain_name) if plain_name else None

    # Derive intent and snippet from available metadata or source
    derived_intent = getattr(lead, "intent", None)
    if not derived_intent:
        source_lower = (lead.source or "").lower()
        if source_lower in {
            "batdongsan",
            "chotot",
            "muaban_bds",
            "facebook",
            "social",
            "community",
        }:
            derived_intent = "BÁN"
        elif source_lower in {"topcv", "itviec", "vietnamworks", "jobs"}:
            derived_intent = "TUYỂN DỤNG"
        elif source_lower in {"muasamcong", "tender"}:
            derived_intent = "ĐẤU THẦU"
        elif source_lower in {"shopee", "tiktok_shop", "ecommerce"}:
            derived_intent = "MUA"
        else:
            derived_intent = "BÁN"

    content_snippet = getattr(lead, "content_snippet", None)
    if not content_snippet:
        content_snippet = f"Lead tiềm năng từ {lead.source.capitalize() if lead.source else 'Hệ thống'} - {lead.company_name}"

    raw_tech = getattr(lead, "tech_stack", [])
    tech_stack = [str(t) for t in raw_tech] if isinstance(raw_tech, list) else []

    return LeadRead(
        id=lead.id,
        workspace_id=lead.workspace_id,
        client_id=getattr(lead, "client_id", None),
        source=lead.source or "unknown",
        source_url=getattr(lead, "source_url", None),
        company_name=lead.company_name,
        domain=getattr(lead, "domain", None),
        industry=getattr(lead, "industry", None),
        company_size=getattr(lead, "company_size", None),
        location=getattr(lead, "location", None),
        tech_stack=tech_stack,
        fit_score=float(lead.fit_score) if lead.fit_score is not None else None,
        intent_score=float(lead.intent_score)
        if lead.intent_score is not None
        else None,
        composite_score=float(lead.composite_score)
        if lead.composite_score is not None
        else None,
        status=lead.status or "new",
        intent=derived_intent,
        name=first_name,
        email=first_email,
        phone=first_phone,
        price_estimate=getattr(lead, "price_estimate", None),
        content_snippet=content_snippet,
        author=getattr(lead, "author", None),
        enriched=getattr(lead, "enriched", False),
        created_at=getattr(lead, "created_at", None) or datetime.now(UTC),
        updated_at=getattr(lead, "updated_at", None),
        tax_id=getattr(lead, "tax_id", None),
        legal_representative=getattr(lead, "legal_representative", None),
        charter_capital_vnd=int(_ccv)
        if isinstance(_ccv := getattr(lead, "charter_capital_vnd", None), (int, float))
        and not isinstance(_ccv, bool)
        else None,
        company_status=getattr(lead, "company_status", None),
        is_zalo_active=getattr(lead, "is_zalo_active", False),
        contact_id=getattr(first_contact, "id", None),
        is_unlocked=is_unlocked,
        is_valid=getattr(first_contact, "is_valid", None),
        consent_status=getattr(first_contact, "consent_status", None),
        extra_metadata=getattr(lead, "extra_metadata", None),
    )


@router.get(
    "/workspaces/{workspace_id}/leads",
    response_model=LeadListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_workspace_leads(
    workspace_id: int,
    client_id: str | None = Query(
        None, description="Multi-vertical client namespace (AD-31)"
    ),
    source: str | None = Query(None, description="Filter by scraper platform source"),
    intent: str | None = Query(None, description="Filter by intent tag"),
    min_score: float | None = Query(None, description="Minimum fit or composite score"),
    status_filter: str | None = Query(
        None, alias="status", description="Filter by CRM pipeline status"
    ),
    search: str | None = Query(
        None, description="Search term for company, location, or industry"
    ),
    sort: str = Query(
        "-created_at", description="Sort field: created_at, fit_score, score"
    ),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_READ.value,
            "You don't have permission to view leads in this workspace",
        )
    ),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_READ.value)),
) -> LeadListResponse:
    """List multi-domain leads with filtering and pagination (Widget U3 / AC-5)."""
    # Postgres rejects NUL bytes in text parameters -> fail fast with 422
    # instead of surfacing a 500 from asyncpg.
    for raw in (client_id, source, intent, status_filter, search):
        if raw and "\x00" in raw:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Filter contains invalid characters",
            )

    await _set_lead_tenant_context(session, workspace_id, membership)

    # Base query for active workspace
    stmt = (
        select(Lead)
        .where(Lead.workspace_id == workspace_id)
        .options(selectinload(Lead.verified_contacts))
    )
    if membership and not _can_view_all_leads(membership):
        stmt = stmt.where(Lead.assigned_to_user_id == membership.user_id)

    if client_id is not None:
        stmt = stmt.where(Lead.client_id == client_id)
    if source:
        escaped = _escape_ilike_term(source)
        stmt = stmt.where(Lead.source.ilike(f"%{escaped}%", escape="!"))
    if intent:
        intent_clean = intent.strip().upper()
        if "THẦU" in intent_clean or "TENDER" in intent_clean:
            stmt = stmt.where(Lead.source.in_(["muasamcong", "tender"]))
        elif "TUYỂN" in intent_clean or "JOB" in intent_clean:
            stmt = stmt.where(
                Lead.source.in_(["topcv", "itviec", "vietnamworks", "jobs"])
            )
        elif "MUA" in intent_clean:
            stmt = stmt.where(
                Lead.source.in_(["shopee", "tiktok_shop", "ecommerce", "facebook"])
            )
        elif "BÁN" in intent_clean:
            stmt = stmt.where(
                Lead.source.in_(["batdongsan", "chotot", "muaban_bds", "facebook"])
            )
    if status_filter:
        stmt = stmt.where(Lead.status == status_filter)
    if min_score is not None:
        stmt = stmt.where(
            or_(
                Lead.fit_score >= min_score,
                Lead.composite_score >= min_score,
            )
        )
    if search:
        escaped = _escape_ilike_term(search)
        term = f"%{escaped}%"
        stmt = stmt.where(
            or_(
                Lead.company_name.ilike(term, escape="!"),
                Lead.location.ilike(term, escape="!"),
                Lead.industry.ilike(term, escape="!"),
            )
        )

    # Count query
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await session.execute(count_stmt)
    total = total_result.scalar_one()

    # Sorting
    if sort in {"-created_at", "-createdAt"}:
        stmt = stmt.order_by(desc(Lead.created_at))
    elif sort in {"created_at", "createdAt"}:
        stmt = stmt.order_by(Lead.created_at)
    elif sort in {"-fit_score", "-fitScore"}:
        stmt = stmt.order_by(desc(Lead.fit_score).nullslast())
    elif sort in {"fit_score", "fitScore"}:
        stmt = stmt.order_by(Lead.fit_score.nullslast())
    elif sort in {"-score", "-composite_score"}:
        stmt = stmt.order_by(desc(Lead.composite_score).nullslast())
    elif sort in {"score", "composite_score"}:
        stmt = stmt.order_by(Lead.composite_score.nullslast())
    else:
        stmt = stmt.order_by(desc(Lead.created_at))

    # Pagination
    stmt = stmt.limit(limit).offset(offset)
    result = await session.execute(stmt)
    leads = result.scalars().all()

    items = [_map_lead_to_read(lead) for lead in leads]
    return LeadListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/workspaces/{workspace_id}/leads/reverse-icp",
    response_model=ReverseIcpResponse,
    status_code=status.HTTP_200_OK,
)
async def reverse_icp_endpoint(
    workspace_id: int,
    body: ReverseIcpRequest,
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    _membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_READ.value,
            "You don't have permission to access lead intelligence in this workspace",
        )
    ),
    # AI-42.5 (scope-theo-cost): endpoint này chạy LLM — gác bằng
    # leads:enrich (cost-bearing) thay leads:read.
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_ENRICH.value)),
) -> ReverseIcpResponse:
    """Analyze a website or landing page URL to generate ICP, buyer personas, and filter presets (Story 21.10)."""

    # Rate limiting: Max 10 requests / minute per workspace
    try:
        import redis.asyncio as aioredis

        from app.config import config

        redis_client = aioredis.from_url(config.REDIS_APP_URL, decode_responses=True)
        rl_key = f"rate_limit:reverse_icp:{workspace_id}"
        req_count = await redis_client.incr(rl_key)
        if req_count == 1:
            await redis_client.expire(rl_key, 60)
        await redis_client.aclose()

        if req_count > 10:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded: maximum 10 Reverse-ICP requests per minute per workspace.",
            )
    except HTTPException:
        raise
    except Exception as rl_exc:  # best-effort rate limit check; continue on error
        logger.debug("[ReverseIcpRoute] Rate limiter check skipped: %s", rl_exc)

    service = ReverseIcpService()
    try:
        result = await service.analyze_url(
            url=body.url,
            custom_instructions=body.custom_instructions,
        )
        return result
    except SSRFProtectionError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"URL rejected by security policy: {exc}",
        ) from exc
    except FastCrawlerTimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Crawl connection timed out: {exc}",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:  # upstream failure → surface as typed HTTP error
        logger.exception(
            "[ReverseIcpRoute] Unexpected error analyzing URL %s: %s", body.url, exc
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze URL due to an internal server error.",
        ) from exc


@router.get(
    "/workspaces/{workspace_id}/leads/{lead_id}",
    response_model=LeadRead,
    status_code=status.HTTP_200_OK,
)
async def get_lead(
    workspace_id: int,
    lead_id: UUID,
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_READ.value,
            "You don't have permission to view leads in this workspace",
        )
    ),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_READ.value)),
) -> LeadRead:
    """Get single lead details with verified contacts."""
    await _set_lead_tenant_context(session, workspace_id, membership)

    lead = await _require_lead_visible(session, workspace_id, lead_id, membership)
    return _map_lead_to_read(lead)


@router.patch(
    "/workspaces/{workspace_id}/leads/{lead_id}/status",
    response_model=LeadRead,
    status_code=status.HTTP_200_OK,
)
async def update_lead_status(
    workspace_id: int,
    lead_id: UUID,
    body: LeadStatusUpdate,
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_WRITE.value,
            "You don't have permission to update leads in this workspace",
        )
    ),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_WRITE.value)),
) -> LeadRead:
    """Update CRM pipeline status for a lead (AC-4)."""
    await _set_lead_tenant_context(session, workspace_id, membership)

    lead = await _require_lead_visible(session, workspace_id, lead_id, membership)
    lead.status = body.status
    lead.updated_at = datetime.now(UTC)
    session.add(lead)
    await session.commit()

    return _map_lead_to_read(lead)


@router.get(
    "/workspaces/{workspace_id}/companies/{company_name:path}/graph",
    response_model=CompanyGraphRead,
    status_code=status.HTTP_200_OK,
)
async def get_company_graph(
    workspace_id: int,
    company_name: str,
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_READ.value,
            "You don't have permission to view company graph in this workspace",
        )
    ),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_READ.value)),
) -> CompanyGraphRead:
    """Get aggregated relationship graph for enterprise/company (AC-3 / Widget U4 / Story 21.9)."""
    await _set_lead_tenant_context(session, workspace_id, membership)

    clean_name = company_name.strip()
    if not clean_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company name must not be empty",
        )

    # For fuzzy search across names like "Tập đoàn Gelex (Gelex Group / Viglacera)"
    first_token = clean_name.split("(")[0].strip()
    escaped_name = _escape_ilike_term(first_token or clean_name)
    ilike_pattern = f"%{escaped_name}%"

    # Query verified contacts from database for this company (Story 21.3)
    contacts_stmt = (
        select(VerifiedContact)
        .join(Lead, VerifiedContact.lead_id == Lead.id)
        .where(
            Lead.workspace_id == workspace_id,
            Lead.company_name.ilike(ilike_pattern, escape="!"),
        )
        .distinct()
    )
    if membership and not _can_view_all_leads(membership):
        contacts_stmt = contacts_stmt.where(
            Lead.assigned_to_user_id == membership.user_id
        )
    contacts_result = await session.execute(contacts_stmt)
    db_contacts = contacts_result.scalars().all()

    decision_makers: list[DecisionMakerRead] = []
    seen_names: set[str] = set()

    from app.services.pii.mask import mask_email, mask_name, mask_phone
    from app.services.pii.verified_contact_encryption import VerifiedContactEncryption

    enc = VerifiedContactEncryption()

    def _decrypt_pii(value: str | None) -> str | None:
        if not value:
            return None
        if enc.is_encrypted(value):
            try:
                return enc.decrypt(value)
            except Exception:  # decryption failure → return None fallback
                return None
        return value

    for c in db_contacts:
        plain_name = _decrypt_pii(c.name)
        if not plain_name or plain_name in seen_names:
            continue
        seen_names.add(plain_name)
        decision_makers.append(
            DecisionMakerRead(
                name=mask_name(plain_name),
                title=mask_name(_decrypt_pii(c.title) or "Executive"),
                linkedin_url=None,
                email=mask_email(_decrypt_pii(c.email)),
                phone=mask_phone(_decrypt_pii(c.phone)),
                confidence=c.confidence if c.confidence is not None else 0.95,
            )
        )

    # Query CompanyDecisionMaker from DB (Story 21.9)
    try:
        dm_stmt = (
            select(CompanyDecisionMaker)
            .where(
                CompanyDecisionMaker.company_name.ilike(ilike_pattern, escape="!"),
            )
            .limit(10)
        )
        async with session.begin_nested():
            dm_result = await session.execute(dm_stmt)
            for dm in dm_result.scalars().all():
                if dm.full_name not in seen_names:
                    seen_names.add(dm.full_name)
                    decision_makers.append(
                        DecisionMakerRead(
                            name=dm.full_name,
                            title=dm.title or "Executive",
                            linkedin_url=dm.linkedin_url
                            or (
                                f"https://linkedin.com/in/{dm.linkedin_slug}"
                                if dm.linkedin_slug
                                else None
                            ),
                            email=dm.email_prediction,
                            phone=None,
                            confidence=dm.confidence_score or 0.85,
                        )
                    )
    except Exception as exc:  # best-effort decision maker parsing
        logger.debug("Suppressed %r", exc)

    # Query LinkedIn job postings for this company safely with nested savepoint
    db_jobs = []
    try:
        thirty_days_ago = datetime.now(UTC) - timedelta(days=30)
        jobs_stmt = (
            select(LinkedinJob)
            .where(
                LinkedinJob.company_name.ilike(ilike_pattern, escape="!"),
            )
            .order_by(LinkedinJob.posted_at.desc().nullslast())
            .limit(20)
        )
        async with session.begin_nested():
            jobs_result = await session.execute(jobs_stmt)
            db_jobs = jobs_result.scalars().all()
    except Exception:  # best-effort linkedin jobs query; fallback to empty list
        db_jobs = []

    active_jobs = [j for j in db_jobs if j.posted_at and j.posted_at >= thirty_days_ago]
    active_jobs_count = len(active_jobs)
    hiring_velocity_pct: float | None = None
    if len(db_jobs) > 0:
        hiring_velocity_pct = round((active_jobs_count / len(db_jobs)) * 100, 1)

    hiring_signals = [
        HiringSignalRead(
            title=j.title,
            department=j.workplace_type or j.employment_type or None,
            platform="LinkedIn",
            posted_date=j.posted_at,
            url=None,
        )
        for j in db_jobs
    ]

    # Query Lead for legal entity and industry details
    lead_stmt = (
        select(Lead)
        .where(
            Lead.workspace_id == workspace_id,
            Lead.company_name.ilike(ilike_pattern, escape="!"),
        )
        .limit(1)
    )
    if membership and not _can_view_all_leads(membership):
        lead_stmt = lead_stmt.where(Lead.assigned_to_user_id == membership.user_id)
    lead_res = await session.execute(lead_stmt)
    lead_obj = lead_res.scalar_one_or_none()

    legal_entity: LegalEntityRead | None = None
    tenders: list[TenderSummaryRead] = []

    if lead_obj:
        rep_name = (
            lead_obj.legal_representative
            or (mask_name(db_contacts[0].name) if db_contacts else None)
        )
        legal_entity = LegalEntityRead(
            legal_name=lead_obj.company_name,
            tax_id=lead_obj.tax_id,
            representative=rep_name,
            charter_capital=(
                f"{lead_obj.charter_capital_vnd:,.0f} VND"
                if lead_obj.charter_capital_vnd is not None
                else None
            ),
            founding_date=None,
            headquarters=lead_obj.location or None,
            status=lead_obj.company_status or "active",
        )

    return CompanyGraphRead(
        company_name=clean_name,
        legal_entity=legal_entity,
        decision_makers=decision_makers,
        tenders=tenders,
        hiring_signals=hiring_signals,
        hiring_velocity_pct=hiring_velocity_pct,
        active_jobs_count=active_jobs_count,
    )


@router.post(
    "/workspaces/{workspace_id}/leads/{lead_id}/resolve-phone",
    response_model=PhoneResolutionResponse,
    status_code=status.HTTP_200_OK,
)
async def resolve_lead_phone_endpoint(
    workspace_id: int,
    lead_id: UUID,
    body: PhoneResolutionRequest = PhoneResolutionRequest(),
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_ENRICH.value)),
) -> PhoneResolutionResponse:
    """Resolve and verify Vietnam mobile phone for a lead via 3-Tier Waterfall (Story 21.3 / AD-36).

    Tier 1: Batdongsan Token Pool & Phone Reveal
    Tier 2: Chợ Tốt Mobile API & Device Spoofing
    Tier 3: Passive Carrier Prefix Validation & HLR / Zalo Lookup
    Debits 1.5 credits (1,500,000 micros) via BillingEvent only upon success.
    """
    # RBAC: Enforce LEADS_ENRICH or LEADS_WRITE (Viewer LEADS_READ alone cannot trigger paid mutations)
    perms = await get_user_permissions(session, auth.user.id, workspace_id)
    has_enrich = has_permission(perms, Permission.LEADS_ENRICH.value)
    has_write = has_permission(perms, Permission.LEADS_WRITE.value)
    if not (has_enrich or has_write):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to resolve lead contacts in this workspace (requires LEADS_ENRICH or LEADS_WRITE)",
        )

    # PAT phải qua api-access gate như mọi endpoint swept khác (get_user_permissions không chạy gate).
    await _enforce_api_access_gate(session, auth, workspace_id)

    # Per-lead visibility: members scoped to their own assignments must not
    # resolve phones on other members' leads (paid op + PII).
    membership = await get_user_membership(
        session, auth.user.id, workspace_id
    )
    await _require_lead_visible(session, workspace_id, lead_id, membership)

    client_id = getattr(auth, "current_client_id", None) or session.info.get(
        "current_client_id"
    )

    if body.async_mode:
        task = resolve_phone_waterfall_task.delay(
            workspace_id=workspace_id,
            client_id=client_id,
            lead_id=str(lead_id),
            user_id=str(auth.user_id) if auth.user_id else None,
            source_url=body.source_url,
            raw_text=body.raw_text,
            force_refresh=body.force_refresh,
        )
        return PhoneResolutionResponse(
            lead_id=lead_id,
            phone_masked="",
            phone=None,
            tier_reached=0,
            provider_used="async_celery_worker",
            status="pending",
            cost_credits=1.5,
            cost_micros=1500000,
            confidence=0.0,
            carrier="Unknown",
            is_cached=False,
            task_id=str(task.id),
        )

    service = PhoneWaterfallService(session)
    res = await service.resolve_lead_phone(
        workspace_id=workspace_id,
        client_id=client_id,
        lead_id=lead_id,
        user_id=auth.user_id,
        source_url=body.source_url,
        raw_text=body.raw_text,
        force_refresh=body.force_refresh,
    )

    # Check if caller is authorized to view plaintext PII (AD-25 / AD-49)
    can_read_contacts = has_permission(perms, Permission.CONTACTS_READ.value)
    if not can_read_contacts:
        can_read_contacts = has_enrich or has_write

    revealed_phone = res.phone if can_read_contacts else None

    return PhoneResolutionResponse(
        lead_id=res.lead_id,
        phone_masked=res.phone_masked,
        phone=revealed_phone,
        tier_reached=res.tier_reached,
        provider_used=res.provider_used,
        status=res.status,
        cost_credits=res.cost_micros / 1_000_000,
        cost_micros=res.cost_micros,
        confidence=res.confidence,
        carrier=res.carrier,
        is_cached=res.is_cached,
        contact_id=res.contact_id,
        degraded=res.degraded,
        degradation_reason=res.degradation_reason,
        refund_status=res.refund_status,
    )


@router.post(
    "/workspaces/{workspace_id}/leads/{lead_id}/report-invalid-phone",
    response_model=PhoneRefundResponse,
    status_code=status.HTTP_200_OK,
)
async def report_invalid_phone_endpoint(
    workspace_id: int,
    lead_id: UUID,
    body: InvalidPhoneReportRequest = InvalidPhoneReportRequest(),
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    _membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.LEADS_WRITE.value,
            "You don't have permission to report invalid leads in this workspace",
        )
    ),
    _pat_scope: None = Depends(RequirePatScope(Permission.LEADS_WRITE.value)),
) -> PhoneRefundResponse:
    """Report an unreachable/invalid phone number within 24h SLA for 100% credit auto-refund (Story 21.3)."""

    billing = BillingService(session)
    result = await billing.auto_refund_lead(
        workspace_id=workspace_id,
        lead_id=lead_id,
        user_id=auth.user_id,
        reason=body.reason,
    )

    return PhoneRefundResponse(
        lead_id=UUID(result["lead_id"]),
        refunded=result["refunded"],
        refund_amount_credits=result["refund_credits"],
        refund_micros=result["refund_micros"],
        refunded_at=result["refunded_at"],
        status=result["status"],
        reason=result["reason"],
        message="Auto-refund SLA processed successfully. 100% credits reverted to wallet.",
    )


@router.post(
    "/workspaces/{workspace_id}/leads/{lead_id}/phone-verification-result",
    response_model=InvalidContactRefundResponse,
    status_code=status.HTTP_200_OK,
)
async def phone_verification_result_endpoint(
    workspace_id: int,
    lead_id: UUID,
    body: PhoneVerificationResultRequest,
    session: AsyncSession = Depends(get_async_session),
    # Programmatic-only trigger: ordinary workspace members must not be able
    # to self-assert invalid-contact codes and drain their own refunds.
    auth: AuthContext = Depends(require_superuser),
) -> InvalidContactRefundResponse:
    """Objective technical refund trigger (Story 37.7 / AD-121).

    Called by the programmatic telco/Zalo verification pipeline when an
    unlocked phone number returns ``ZALO_USER_NOT_FOUND`` or
    ``TELCO_NUMBER_UNALLOCATED`` — the deducted credits are refunded
    immediately with a ``credit_refund_invalid_contact`` ledger entry, unless
    the 15% monthly circuit breaker routes it to the Admin Desk (AD-110).
    Other error codes are ignored — manual claims are not eligible.
    """
    from app.services.billing_service import INVALID_CONTACT_ERROR_CODES

    if (body.error_code or "").strip().upper() not in INVALID_CONTACT_ERROR_CODES:
        return InvalidContactRefundResponse(
            lead_id=lead_id,
            refunded=False,
            status="ignored",
            reason=body.error_code,
            message=(
                "error_code is not a programmatic invalid-contact code; "
                "no auto-refund triggered."
            ),
        )

    billing = BillingService(session)
    result = await billing.auto_refund_invalid_contact(
        workspace_id=workspace_id,
        lead_id=lead_id,
        user_id=auth.user_id,
        error_code=body.error_code,
    )

    if result.get("routed_to_admin_desk"):
        message = (
            "Monthly auto-refund cap reached (15% of unlocked leads); "
            "request routed to the Admin Desk for manual review."
        )
    elif result.get("refunded"):
        message = (
            "Invalid-contact auto-refund processed. 100% credits reverted to wallet."
        )
    else:
        message = "Verification result processed."

    return InvalidContactRefundResponse(
        lead_id=UUID(result["lead_id"]),
        refunded=result["refunded"],
        refund_amount_credits=result.get("refund_credits", 0.0),
        refund_micros=result.get("refund_micros", 0),
        refunded_at=result.get("refunded_at"),
        status=result["status"],
        reason=result.get("reason"),
        routed_to_admin_desk=bool(result.get("routed_to_admin_desk")),
        message=message,
    )
