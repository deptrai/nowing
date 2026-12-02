"""Unified Multi-Source AI Lead Generation Orchestrator (Story 21.15)."""

from __future__ import annotations

import asyncio
import logging
import re
import time
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.lead_intelligence.adapters.base import (
    LeadSourceAdapter,
    LeadSourceCategory,
    NormalizedLead,
    RawLeadRecord,
)
from app.lead_intelligence.adapters.registry import (
    LeadSourceAdapterRegistry,
    _spec_direction,
)
from app.lead_intelligence.campaign.schemas import CampaignSpec, ICPCriteria
from app.lead_intelligence.confidence import ConfidenceGate
from app.lead_intelligence.services.deduplication_service import (
    EntityDeduplicationService,
)
from app.lead_intelligence.services.micro_extraction_worker import (
    MicroExtractionWorker,
)
from app.services.location_normalize import remove_diacritics, resolve_city_code
from app.services.location_normalize.divisions import (
    PROVINCES_DATA,
    get_districts_by_province,
)

logger = logging.getLogger(__name__)


class SubTaskPlan(BaseModel):
    """Sub-task plan targeting a specific platform adapter."""

    model_config = ConfigDict(from_attributes=True)

    source_name: str
    query: str
    limit: int = 50
    filters: dict[str, Any] = Field(default_factory=dict)
    category: LeadSourceCategory = LeadSourceCategory.GENERAL


class DispatchedScrapeJobResponse(BaseModel):
    """Response of asynchronous non-blocking scraper job dispatch."""

    model_config = ConfigDict(from_attributes=True)

    job_id: str
    workspace_id: int
    status: str = "dispatched"
    dispatched_tasks: list[dict[str, Any]] = Field(default_factory=list)


class LocationMatchMetadata(BaseModel):
    """Aggregated location-match telemetry for a smoke-test or full run."""

    model_config = ConfigDict(from_attributes=True)

    matched_count: int = 0
    outside_count: int = 0
    threshold: float = 65.0
    zero_leads_reason: str | None = None
    zero_leads_diagnostics: list[str] = Field(default_factory=list)


class LeadGenOrchestratorResult(BaseModel):
    """Execution outcome of multi-source lead generation orchestrator."""

    model_config = ConfigDict(from_attributes=True)

    status: str = "completed"  # "completed" | "partial" | "degraded"
    total_discovered: int = 0
    total_deduplicated: int = 0
    leads: list[NormalizedLead] = Field(default_factory=list)
    degraded_sources: list[str] = Field(default_factory=list)
    table_id: str | None = None
    subtask_plans: list[SubTaskPlan] = Field(default_factory=list)
    deduplication_summary: dict[str, Any] = Field(default_factory=dict)
    execution_time_ms: float = 0.0
    source_latency_ms: dict[str, float] = Field(default_factory=dict)
    deduplication_rate: float = 0.0
    location_match_metadata: LocationMatchMetadata | None = None
    # Epic 43.3: counters của supply post-filter tại persist seam (demand để rỗng)
    supply_filter_counters: dict[str, int] = Field(default_factory=dict)
    # Epic 44.1: campaign bookkeeping — chỉ có khi route truyền opt-in campaign.
    campaign_id: UUID | None = None
    campaign_run_id: UUID | None = None


def _apply_supply_post_filter(
    leads: list[NormalizedLead],
    supply_criteria: Any,
) -> tuple[list[NormalizedLead], dict[str, int]]:
    """Epic 43.3: post-filter lead supply ngay trước ``ingest_batch``.

    Chỉ gọi khi ``direction == "supply"``. Trả về ``(kept_leads, counters)``
    với counters: ``filtered_no_tax_id``, ``filtered_min_rating``,
    ``filtered_unverified``, ``filtered_sparse_identity``,
    ``filtered_outside_locations`` và ``unrated_kept`` (rating None được giữ).
    """
    counters: dict[str, int] = {
        "filtered_no_tax_id": 0,
        "filtered_min_rating": 0,
        "filtered_unverified": 0,
        "filtered_sparse_identity": 0,
        "filtered_outside_locations": 0,
        "unrated_kept": 0,
    }

    # Location profiles build một lần; "toàn quốc"/"*" => bỏ guard location.
    loc_profiles: list[dict[str, Any]] | None = []
    for loc in getattr(supply_criteria, "locations", None) or []:
        target = str(loc or "").strip()
        if not target:
            continue
        if target.lower() in ("toàn quốc", "*"):
            loc_profiles = None
            break
        p_code = resolve_city_code(target) or target
        loc_profiles.append({"province_code": p_code, "province_name": target})
    if loc_profiles is not None and not loc_profiles:
        loc_profiles = None

    def _loc_allowed(lead: NormalizedLead) -> bool:
        if loc_profiles is None:
            return True
        # Thiếu cả city lẫn address -> text rỗng -> không match -> drop.
        text = " ".join(
            part for part in (lead.city, lead.address) if part and part.strip()
        )
        return any(
            LeadGenOrchestrator.evaluate_hierarchical_location_match(text, profile)[0]
            for profile in loc_profiles
        )

    min_rating = float(getattr(supply_criteria, "min_rating", 0.0) or 0.0)
    kept: list[NormalizedLead] = []
    for lead in leads:
        # Thứ tự guard cố định: drop đầu tiên gặp mới được tính counter.
        if getattr(supply_criteria, "require_tax_id", False) and not lead.tax_id:
            counters["filtered_no_tax_id"] += 1
            continue
        if min_rating > 0.0:
            if lead.rating is None:
                # D3: fail-open cho unrated — phần lớn adapter chưa emit rating.
                counters["unrated_kept"] += 1
            elif lead.rating < min_rating:
                counters["filtered_min_rating"] += 1
                continue
        if getattr(supply_criteria, "require_verified", False) and lead.verified is not True:
            # D2: strict — None cũng drop.
            counters["filtered_unverified"] += 1
            continue
        if not (lead.company_name and lead.company_name.strip()) and not lead.tax_id:
            # Sparse identity: tránh "Doanh nghiệp" HMAC-merge rác.
            counters["filtered_sparse_identity"] += 1
            continue
        if not _loc_allowed(lead):
            counters["filtered_outside_locations"] += 1
            continue
        kept.append(lead)
    return kept, counters


def _spec_supply_criteria(spec: Any) -> Any:
    """Đọc ``supply_criteria`` cho spec dict lẫn object — cặp với
    ``_spec_direction`` của registry (AI-43.4: một nơi đọc direction duy nhất)."""
    if isinstance(spec, dict):
        return spec.get("supply_criteria")
    return getattr(spec, "supply_criteria", None)


class WorkspaceOwnerNotFound(Exception):
    """A workspace-level pipeline could not resolve an owner to bill against."""


class LeadGenOrchestrator:
    """Orchestrator planning, parallelizing, and aggregating multi-source lead generation."""

    def __init__(
        self,
        registry: LeadSourceAdapterRegistry | None = None,
        deduplication_service: EntityDeduplicationService | None = None,
        db: Any = None,
        redis: Any = None,
    ) -> None:
        self.registry = registry or LeadSourceAdapterRegistry.get_default()
        self.deduplication_service = (
            deduplication_service or EntityDeduplicationService()
        )
        self.db = db
        self.redis = redis
        self._micro_worker: MicroExtractionWorker | None = None
        # Fail-visible: without redis the round-robin assignment silently
        # no-ops, so make the boot state loud in the logs.
        logger.info(
            "LeadGenOrchestrator init redis=%s",
            "connected" if redis is not None else "MISSING",
        )

    async def dispatch_scrape_job(
        self,
        workspace_id: int,
        query: str,
        sources: list[str] | None = None,
        filters: dict[str, Any] | None = None,
        limit: int = 50,
    ) -> DispatchedScrapeJobResponse:
        """
        Non-blocking dispatch of multi-platform scraper tasks to dedicated Celery pool (AC-1).
        Returns job_id and task descriptors in < 100ms without blocking on HTTP calls.
        """
        from app.tasks.lead_scrapers import run_platform_scrape_task

        job_id = f"lead-job-{uuid4()}"
        target_sources = (
            sources
            if sources is not None
            else ["batdongsan", "chotot", "topcv", "masothue"]
        )

        dispatched_tasks: list[dict[str, Any]] = []
        for platform in target_sources:
            try:
                task_res = run_platform_scrape_task.apply_async(
                    args=[workspace_id, platform, query],
                    kwargs={"filters": filters, "limit": limit},
                    queue="nowing.lead_scrapers",
                )
                dispatched_tasks.append(
                    {
                        "platform": platform,
                        "task_id": str(getattr(task_res, "id", uuid4())),
                        "queue": "nowing.lead_scrapers",
                    }
                )
            except Exception as exc:  # lead intelligence operation fallback
                logger.error("Failed to enqueue scrape task for %s: %s", platform, exc)
                dispatched_tasks.append(
                    {
                        "platform": platform,
                        "error": str(exc),
                    }
                )

        return DispatchedScrapeJobResponse(
            job_id=job_id,
            workspace_id=workspace_id,
            status="dispatched",
            dispatched_tasks=dispatched_tasks,
        )

    async def _plan_subtasks_with_llm(self, prompt: str) -> list[dict[str, Any]]:
        """Optional LLM-based subtask decomposition helper."""
        return []

    async def decompose_query(self, prompt: str) -> list[SubTaskPlan]:
        """Decompose user prompt into structured sub-tasks across scraper categories."""
        try:
            llm_plans = await self._plan_subtasks_with_llm(prompt)
            if llm_plans:
                return [
                    SubTaskPlan(
                        source_name=p.get("source_name", "general"),
                        query=p.get("query", prompt),
                        limit=p.get("limit", 50),
                        category=LeadSourceCategory(p.get("category", "GENERAL")),
                    )
                    for p in llm_plans
                ]
        except Exception as exc:  # lead intelligence operation fallback
            logger.debug("LLM subtask decomposition fallback: %s", exc)

        # Heuristic intent matching fallback
        adapters = self.registry.resolve_adapters_for_intent(prompt)
        return [
            SubTaskPlan(
                source_name=a.source_name,
                query=prompt,
                limit=50,
                category=a.category,
            )
            for a in adapters
        ]

    @classmethod
    def _contains_word_boundary_token(cls, text: str, keyword: str) -> bool:
        """Check if keyword appears in text with sanitized word-boundary token matching (AC-3)."""
        clean_kw = remove_diacritics(keyword).lower().strip()
        if not clean_kw:
            return False
        clean_text = remove_diacritics(text).lower()
        # Use boundary matching safe against Vietnamese diacritics
        pattern = rf"(?<![\wÀ-ỹ]){re.escape(clean_kw)}(?![\wÀ-ỹ])"
        return bool(re.search(pattern, clean_text))

    @classmethod
    def evaluate_hierarchical_location_match(
        cls,
        text: str,
        location_profile: Any | None,
    ) -> tuple[bool, float]:
        """Hierarchically match lead text against LocationProfile (Ward -> District -> Province).

        Returns (is_matched, location_match_score) where score is:
          - 100 for exact ward match
          - 90 for target district match
          - 75 for target province match
          - 0 for no match
        """
        if location_profile is None:
            return True, 75.0

        p_code = (
            getattr(location_profile, "province_code", None)
            or (
                location_profile.get("province_code")
                if isinstance(location_profile, dict)
                else None
            )
            or ""
        ).upper().strip()

        if not p_code:
            return True, 75.0

        clean_text = remove_diacritics(text)

        # 1. Ward Matching (highest precedence)
        ward_names = (
            getattr(location_profile, "ward_names", [])
            or (
                location_profile.get("ward_names")
                if isinstance(location_profile, dict)
                else []
            )
            or []
        )
        if ward_names:
            for w in ward_names:
                if not w:
                    continue
                # Purely numeric ward tokens are too noisy; require a ward prefix
                if _is_numeric_only(remove_diacritics(w).strip()) and not _has_ward_prefix(clean_text, w):
                    continue
                if cls._contains_word_boundary_token(clean_text, w):
                    return True, 100.0

        # 2. District Matching
        d_codes = set(
            getattr(location_profile, "district_codes", [])
            or (
                location_profile.get("district_codes")
                if isinstance(location_profile, dict)
                else []
            )
            or []
        )
        fallback_district_names = (
            getattr(location_profile, "district_names", [])
            or (
                location_profile.get("district_names")
                if isinstance(location_profile, dict)
                else []
            )
            or []
        )

        # Look up target province first so district matching can disambiguate
        target_prov = next((p for p in PROVINCES_DATA if p["code"] == p_code), None)

        districts = get_districts_by_province(p_code)
        if not districts and fallback_district_names:
            target_district_names = fallback_district_names
        else:
            target_district_names = [
                d["name"] for d in districts if not d_codes or d["code"] in d_codes
            ]
            if d_codes and fallback_district_names:
                target_district_names = list(set(target_district_names) | set(fallback_district_names))

        # Build province candidates for disambiguation
        prov_text = ""
        if target_prov is not None:
            prov_text = remove_diacritics(
                " ".join([target_prov["name"], *target_prov.get("aliases", [])])
            ).lower()
        fallback_prov_name = remove_diacritics(
            getattr(location_profile, "province_name", "")
            or (location_profile.get("province_name") if isinstance(location_profile, dict) else "")
            or ""
        ).lower()
        prov_text = f"{prov_text} {fallback_prov_name}".strip()

        if d_codes or target_district_names:
            for dname in target_district_names:
                if not dname:
                    continue
                if cls._contains_word_boundary_token(clean_text, dname):
                    # Ambiguous district names (e.g. "Châu Thành") require province context
                    if _is_ambiguous_district_name(dname) and prov_text and not _any_token_present(clean_text, prov_text.split()):
                        continue
                    return True, 90.0

        # 3. Province Matching
        if target_prov is None:
            # Fallback: use province_name from the profile
            fallback_prov_name = (
                getattr(location_profile, "province_name", None)
                or (location_profile.get("province_name") if isinstance(location_profile, dict) else None)
                or ""
            ).strip()
            if fallback_prov_name and cls._contains_word_boundary_token(clean_text, fallback_prov_name):
                return True, 75.0
            return False, 0.0

        # Use name and aliases only; raw 2-letter codes cause false positives
        prov_candidates = [
            target_prov["name"],
            *target_prov.get("aliases", []),
        ]
        for candidate in prov_candidates:
            if cls._contains_word_boundary_token(clean_text, candidate):
                if d_codes:
                    # District required but only province matched: partial match
                    return True, 65.0
                return True, 75.0

        return False, 0.0

    @classmethod
    def pre_filter_by_icp(
        cls,
        raw_record: RawLeadRecord,
        icp_criteria: ICPCriteria | None,
        location_profile: Any | None = None,
    ) -> tuple[bool, float]:
        """
        Evaluate if a raw record passes basic ICP criteria before full normalization.
        Checks negative keywords and required locations if specified in ICPCriteria.
        Returns (pass, location_match_score) tuple; location_match_score is 0.0-100.0.
        """
        if icp_criteria is None and location_profile is None:
            return True, 100.0

        # Extract text representations from raw data dict
        data = raw_record.data or {}
        text_parts: list[str] = [
            str(data[k])
            for k in (
                "title",
                "company_name",
                "company",
                "name",
                "address",
                "city",
                "district",
                "location",
                "description",
                "content_snippet",
                "industry",
                "body",
                "job_title",
            )
            if data.get(k) is not None and str(data[k]).strip()
        ]
        combined_text = " ".join(text_parts).lower()

        # Check negative keywords
        negative_keywords: list[str] = []
        if icp_criteria:
            if isinstance(icp_criteria, dict):
                raw_nkw = icp_criteria.get("negative_keywords") or []
            else:
                raw_nkw = getattr(icp_criteria, "negative_keywords", []) or []
            if isinstance(raw_nkw, str):
                negative_keywords = [raw_nkw]
            elif isinstance(raw_nkw, list):
                negative_keywords = [str(k) for k in raw_nkw if k]

        for nkw in negative_keywords:
            if nkw and nkw.lower().strip() in combined_text:
                return False, 0.0

        # Hierarchical Location Pre-filter (AC-3)
        if location_profile:
            matched, loc_score = cls.evaluate_hierarchical_location_match(
                combined_text, location_profile
            )
            if not matched:
                return False, 0.0
            return True, loc_score

        # Check embedded location_profile in ICPCriteria
        embedded_profile = None
        if icp_criteria:
            if isinstance(icp_criteria, dict):
                embedded_profile = icp_criteria.get("location_profile")
            else:
                embedded_profile = getattr(icp_criteria, "location_profile", None)
        if embedded_profile:
            matched, loc_score = cls.evaluate_hierarchical_location_match(
                combined_text, embedded_profile
            )
            if not matched:
                return False, 0.0
            return True, loc_score

        # Fallback check against target_locations or city in ICPCriteria
        target_locations: list[str] = []
        if icp_criteria:
            if isinstance(icp_criteria, dict):
                locs = icp_criteria.get("target_locations") or icp_criteria.get("locations") or []
                if isinstance(locs, list):
                    target_locations.extend([str(loc_item) for loc_item in locs if loc_item and str(loc_item).strip()])
                elif isinstance(locs, str) and locs.strip():
                    target_locations.append(locs.strip())
                city_spec = icp_criteria.get("city")
                if city_spec and str(city_spec).strip() and str(city_spec).strip() not in target_locations:
                    target_locations.append(str(city_spec).strip())
            else:
                locs = getattr(icp_criteria, "target_locations", []) or []
                if isinstance(locs, list):
                    target_locations.extend([str(loc_item) for loc_item in locs if loc_item and str(loc_item).strip()])
                elif isinstance(locs, str) and locs.strip():
                    target_locations.append(locs.strip())
                city_spec = getattr(icp_criteria, "city", None)
                if city_spec and str(city_spec).strip() and str(city_spec).strip() not in target_locations:
                    target_locations.append(str(city_spec).strip())

        if target_locations:
            best_score = 0.0
            any_matched = False
            for raw_loc in target_locations:
                target_loc = str(raw_loc or "").strip()
                if not target_loc:
                    continue
                if target_loc.lower() in ("toàn quốc", "*"):
                    any_matched = True
                    best_score = max(best_score, 75.0)
                    continue
                p_code = resolve_city_code(target_loc) or target_loc
                target_profile = {"province_code": p_code, "province_name": target_loc}
                m, s = cls.evaluate_hierarchical_location_match(combined_text, target_profile)
                if m:
                    any_matched = True
                    best_score = max(best_score, s)
            if not any_matched:
                return False, 0.0
            return True, best_score

        return True, 100.0

    async def _resolve_workspace_owner_id(
        self, workspace_id: int, db_session: AsyncSession | None = None
    ) -> UUID:
        """Resolve the workspace owner's user_id for credit billing (AC-B2-1).

        The background pipeline is workspace-level and carries no auth context,
        so micro-extraction used to bill ``user_id=None`` and every
        credit_reserve came back BLOCKED. Raises before any LLM call when the
        workspace has no resolvable owner (AC-B2-3) instead of degrading
        silently per chunk.

        Uses the caller's session when provided (request/campaign path) so the
        lookup rides the same transaction; otherwise opens a short-lived one.
        """
        from app.db import Workspace
        from app.db.base import async_session_maker

        session = db_session or self.db
        if session is not None:
            owner_id = (
                await session.execute(
                    select(Workspace.user_id).where(Workspace.id == workspace_id)
                )
            ).scalar_one_or_none()
        else:
            async with async_session_maker() as owned_session:
                owner_id = (
                    await owned_session.execute(
                        select(Workspace.user_id).where(Workspace.id == workspace_id)
                    )
                ).scalar_one_or_none()

        if owner_id is None:
            raise WorkspaceOwnerNotFound(
                f"Workspace {workspace_id} has no resolvable owner user_id; "
                "refusing to run micro-extraction with user_id=None"
            )
        return owner_id

    async def _score_and_enrich(
        self,
        leads: list[NormalizedLead],
        workspace_id: int,
        icp_criteria: ICPCriteria | None = None,
        intent_tags: list[str] | None = None,
        db_session: AsyncSession | None = None,
    ) -> list[NormalizedLead]:
        """Apply the composite confidence gate and run micro-LLM fallback where needed."""
        high_confidence: list[NormalizedLead] = []
        needs_enrichment: list[NormalizedLead] = []
        micro_candidates: list[NormalizedLead] = []

        for lead in leads:
            result = ConfidenceGate.evaluate_composite(
                lead,
                icp_criteria=icp_criteria,
                intent_tags=intent_tags,
            )
            # Threshold checks: schema_completeness_score is 0.0 - 1.0
            if result.schema_completeness_score >= 0.85 and not result.critical_missing:
                high_confidence.append(lead)
            elif 0.70 <= result.schema_completeness_score < 0.85 and not result.critical_missing:
                lead.needs_enrichment = True
                needs_enrichment.append(lead)
            else:
                micro_candidates.append(lead)

        if micro_candidates:
            owner_user_id = await self._resolve_workspace_owner_id(
                workspace_id, db_session=db_session
            )
            if self._micro_worker is None:
                self._micro_worker = MicroExtractionWorker()
            try:
                await self._micro_worker.micro_batch(
                    micro_candidates,
                    workspace_id=workspace_id,
                    user_id=owner_user_id,
                )
                # Re-score with composite confidence after micro-extraction
                for lead in micro_candidates:
                    ConfidenceGate.evaluate_composite(
                        lead,
                        icp_criteria=icp_criteria,
                        intent_tags=intent_tags,
                    )
            except Exception as exc:  # lead intelligence operation fallback
                # Fail-soft: keep the original records and mark for enrichment.
                logger.warning(
                    "Micro-extraction worker failed for workspace %s: %s",
                    workspace_id,
                    exc,
                )
                for lead in micro_candidates:
                    lead.needs_enrichment = True

        return high_confidence + needs_enrichment + micro_candidates

    async def execute_multi_source_lead_gen(
        self,
        workspace_id: int,
        query: str = "",
        filters: dict[str, Any] | None = None,
        table_id: str | None = None,
        concurrency_limit: int = 5,
        adapter_timeout_seconds: float = 12.0,
        limit: int = 50,
        campaign_spec: CampaignSpec | None = None,
        db_session: AsyncSession | None = None,
    ) -> LeadGenOrchestratorResult:
        """
        Execute multi-source scraper searches concurrently with semaphore bounding,
        per-adapter timeout isolation, graceful degradation, and entity deduplication.
        Supports declarative CampaignSpec or traditional prompt query for backward compatibility.
        """
        start_time = time.perf_counter()
        effective_query = query
        effective_filters = filters or {}
        effective_table_id = table_id
        effective_concurrency = concurrency_limit
        effective_timeout = adapter_timeout_seconds
        effective_limit = limit
        icp_criteria: ICPCriteria | None = None
        intent_tags: list[str] | None = None

        if campaign_spec is not None:
            effective_query = campaign_spec.query or query
            # Epic 43.2: supply + query rỗng -> tổng hợp từ supply_criteria
            # (route /run truyền query=""), không đọc icp_criteria.
            if (
                not effective_query
                and campaign_spec.direction == "supply"
                and campaign_spec.supply_criteria is not None
            ):
                supply_parts = list(campaign_spec.supply_criteria.categories) + list(
                    campaign_spec.supply_criteria.locations
                )
                effective_query = " ".join(supply_parts)
            effective_table_id = campaign_spec.table_id or table_id
            effective_concurrency = campaign_spec.concurrency_limit or concurrency_limit
            effective_timeout = (
                campaign_spec.adapter_timeout_seconds or adapter_timeout_seconds
            )
            effective_limit = min(campaign_spec.max_total_leads, limit)
            icp_criteria = campaign_spec.icp_criteria
            intent_tags = campaign_spec.intent_tags
            adapters, _ = self.registry.resolve_adapters_for_campaign(campaign_spec)
        else:
            adapters = self.registry.resolve_adapters_for_intent(effective_query)

        if not adapters:
            total_duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return LeadGenOrchestratorResult(
                status="degraded",
                total_discovered=0,
                total_deduplicated=0,
                leads=[],
                degraded_sources=["no_adapters_available"],
                table_id=effective_table_id,
                execution_time_ms=total_duration_ms,
                source_latency_ms={},
                deduplication_rate=0.0,
            )

        sem = asyncio.Semaphore(effective_concurrency)
        degraded_sources: list[str] = []
        all_normalized_leads: list[NormalizedLead] = []
        source_latency_ms: dict[str, float] = {}

        async def _run_single_adapter(
            adapter: LeadSourceAdapter,
        ) -> tuple[list[NormalizedLead], str | None, str, float]:
            adapter_start = time.perf_counter()
            async with sem:
                try:
                    raw_records = await asyncio.wait_for(
                        adapter.search_leads(
                            workspace_id=workspace_id,
                            query=effective_query,
                            filters=effective_filters,
                            limit=effective_limit,
                        ),
                        timeout=effective_timeout,
                    )
                    latency = round((time.perf_counter() - adapter_start) * 1000, 2)
                    is_degraded = (
                        getattr(adapter, "last_execution_status", "ok") == "degraded"
                    )
                    degraded_name = adapter.source_name if is_degraded else None

                    normalized: list[NormalizedLead] = []
                    loc_profile = (
                        getattr(campaign_spec, "location_profile", None)
                        if campaign_spec is not None
                        else None
                    )
                    for record in raw_records:
                        try:
                            # Epic 43.2: supply -> bỏ ICP pre-filter (no-op),
                            # record supply không theo ICP demand.
                            if campaign_spec is not None and (
                                campaign_spec.direction == "supply"
                            ):
                                passes, loc_score = True, 100.0
                            else:
                                # Pre-filter by ICP criteria before full normalization
                                passes, loc_score = self.pre_filter_by_icp(
                                    record,
                                    icp_criteria,
                                    location_profile=loc_profile,
                                )
                            if not passes:
                                continue
                            norm = adapter.normalize_lead(record)
                            norm.location_match_score = loc_score
                            normalized.append(norm)
                        except Exception as norm_err:  # lead intelligence operation fallback
                            logger.warning(
                                "Failed to normalize lead from %s: %s",
                                adapter.source_name,
                                norm_err,
                            )
                    return normalized, degraded_name, adapter.source_name, latency
                except TimeoutError:
                    latency = round((time.perf_counter() - adapter_start) * 1000, 2)
                    logger.warning(
                        "Adapter %s timed out after %.1fs",
                        adapter.source_name,
                        effective_timeout,
                    )
                    return [], adapter.source_name, adapter.source_name, latency
                except Exception as exc:  # lead intelligence operation fallback
                    latency = round((time.perf_counter() - adapter_start) * 1000, 2)
                    logger.error(
                        "Adapter %s failed with error: %s",
                        adapter.source_name,
                        exc,
                    )
                    return [], adapter.source_name, adapter.source_name, latency

        tasks = [_run_single_adapter(a) for a in adapters]
        batch_results = await asyncio.gather(*tasks, return_exceptions=True)

        for res in batch_results:
            if isinstance(res, tuple):
                leads_list, degraded_name, source_name, latency = res
                all_normalized_leads.extend(leads_list)
                source_latency_ms[source_name] = latency
                if degraded_name:
                    degraded_sources.append(degraded_name)

        total_discovered = len(all_normalized_leads)

        # Pass 2: Composite confidence gating and selective micro-LLM fallback.
        scored_leads = await self._score_and_enrich(
            all_normalized_leads,
            workspace_id=workspace_id,
            icp_criteria=icp_criteria,
            intent_tags=intent_tags,
            db_session=db_session,
        )

        # Filter out leads that do not meet min_fit_score if specified
        if icp_criteria and icp_criteria.min_fit_score > 0.0:
            scored_leads = [
                lead
                for lead in scored_leads
                if (lead.icp_fit_score or 0.0) >= icp_criteria.min_fit_score
            ]

        # Smoke-test deduplication guard: drop known identities from a previous preview.
        excluded_identities: set[str] = set()
        if campaign_spec is not None and campaign_spec.excluded_identities:
            excluded_identities = {
                key.strip().lower()
                for key in campaign_spec.excluded_identities
                if isinstance(key, str)
            }

        if excluded_identities:

            def _identity_keys(lead: NormalizedLead) -> set[str]:
                keys: set[str] = set()
                if lead.primary_phone:
                    keys.add(lead.primary_phone.strip().lower())
                if lead.canonical_domain:
                    keys.add(lead.canonical_domain.strip().lower())
                if lead.primary_email and "@" in lead.primary_email:
                    keys.add(lead.primary_email.strip().lower())
                if lead.tax_id:
                    keys.add(lead.tax_id.strip().lower())
                return keys

            scored_leads = [
                lead
                for lead in scored_leads
                if not (_identity_keys(lead) & excluded_identities)
            ]

        # In-stream Deduplication
        dedup_result = self.deduplication_service.deduplicate_leads(scored_leads)

        final_leads = dedup_result.unified_leads

        # Determine overall execution status
        if not final_leads and degraded_sources:
            overall_status = "degraded"
        elif degraded_sources:
            overall_status = "partial"
        else:
            overall_status = "completed"

        execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        deduplication_rate = (
            round(1.0 - (len(final_leads) / total_discovered), 4)
            if total_discovered > 0
            else 0.0
        )

        def _resolve_adapter_category(adapter: Any) -> LeadSourceCategory:
            cat = getattr(adapter, "category", None)
            if isinstance(cat, LeadSourceCategory):
                return cat
            if isinstance(cat, str):
                try:
                    return LeadSourceCategory(cat)
                except ValueError:
                    return LeadSourceCategory.GENERAL
            return LeadSourceCategory.GENERAL

        subtask_plans = [
            SubTaskPlan(
                source_name=getattr(a, "source_name", "unknown"),
                query=effective_query,
                limit=effective_limit,
                category=_resolve_adapter_category(a),
            )
            for a in adapters
        ]

        # AI-43.3: supply post-filter chạy NGAY tại generation seam — preview
        # (persist=false) lẫn persist path đều nhận leads đã lọc + counters.
        # Trước đây chỉ chạy trong execute_and_persist → preview trả leads
        # thô (retro-43 F3). deduplicated_count giữ pre-filter (đo dedupe);
        # total_deduplicated = post-filter (số leads cuối trả về) — parity
        # với semantics persist path cũ.
        deduped_pre_filter_count = len(final_leads)
        supply_filter_counters: dict[str, int] = {}
        if (
            campaign_spec is not None
            and _spec_direction(campaign_spec) == "supply"
        ):
            criteria = _spec_supply_criteria(campaign_spec)
            if criteria is not None:
                final_leads, supply_filter_counters = _apply_supply_post_filter(
                    final_leads, criteria
                )

        # Location-match telemetry for smoke-test feedback loop.
        loc_profile_for_meta = (
            getattr(campaign_spec, "location_profile", None)
            if campaign_spec is not None
            else None
        )
        location_metadata = self._build_location_match_metadata(
            final_leads=final_leads,
            degraded_sources=degraded_sources,
            adapters=adapters,
            location_profile=loc_profile_for_meta,
            icp_criteria=icp_criteria,
        )

        return LeadGenOrchestratorResult(
            status=overall_status,
            total_discovered=total_discovered,
            total_deduplicated=len(final_leads),
            leads=final_leads,
            degraded_sources=sorted(set(degraded_sources)),
            table_id=effective_table_id,
            subtask_plans=subtask_plans,
            location_match_metadata=location_metadata,
            deduplication_summary={
                "raw_count": total_discovered,
                "deduplicated_count": deduped_pre_filter_count,
                # DNC filtering is delegated to LeadBatchService at persistence time.
                # The real suppression count is reported by execute_and_persist.
                "dnc_suppressed_count": 0,
            },
            execution_time_ms=execution_time_ms,
            source_latency_ms=source_latency_ms,
            deduplication_rate=deduplication_rate,
            supply_filter_counters=supply_filter_counters,
        )

    async def _assign_new_leads(
        self,
        session: AsyncSession,
        workspace_id: int,
        new_lead_ids: list[UUID],
    ) -> dict[str, Any]:
        """Trigger round-robin assignment for newly persisted leads.

        Returns an assignment summary the caller must surface; a failure here
        is reported (``assignment_status="failed"``) instead of being swallowed
        so a route response never silently claims a successful assignment.
        """
        if not new_lead_ids:
            return {"assignment_status": "skipped", "total_assigned": 0}

        from app.services.lead_assignment_service import LeadAssignmentService

        service = LeadAssignmentService(
            session=session,
            redis_client=self.redis,
        )
        try:
            result = await service.assign_leads_batch(
                workspace_id=workspace_id,
                lead_ids=new_lead_ids,
            )
        except Exception as exc:  # fail-visible: report, don't raise past persist
            logger.exception(
                "Failed to auto-assign new leads for workspace %s: %s",
                workspace_id,
                exc,
            )
            return {
                "assignment_status": "failed",
                "total_assigned": 0,
                "error": str(exc),
            }
        logger.info(
            "Auto-assigned %s of %s new leads in workspace %s",
            result.total_assigned,
            len(new_lead_ids),
            workspace_id,
        )
        return {
            "assignment_status": "assigned",
            "total_assigned": result.total_assigned,
            "unassigned_lead_ids": [str(u) for u in result.unassigned_lead_ids],
        }

    async def execute_and_persist(
        self,
        session: AsyncSession,
        workspace_id: int,
        query: str = "",
        table_id: str | None = None,
        user_id: UUID | None = None,
        client_id: str | None = None,
        limit: int = 50,
        filters: dict[str, Any] | None = None,
        campaign_spec: CampaignSpec | None = None,
        campaign: Any | None = None,
        campaign_run_id: UUID | None = None,
    ) -> LeadGenOrchestratorResult:
        """Execute lead generation and atomically persist records via LeadBatchService.

        Epic 44.1: opt-in bookkeeping qua keyword-only ``campaign`` +
        ``campaign_run_id`` (KHÔNG bao giờ infer từ ``campaign_spec.name``).
        Caller truyền ``campaign`` → junction ``campaign_leads`` + finalize
        run; không truyền → 0 row campaign, vẫn được fix commit T0 ở cuối
        (leads persist durable cho cả agent path).

        Epic 44.4: khi ``campaign_run_id`` có mặt, hàm set contextvar
        ``current_campaign_run_id`` quanh toàn bộ execution rồi reset trong
        ``finally`` — mọi ``record_token_usage`` call (callers trong
        billing.py, zero-touch) tự tag ``call_details['campaign_run_id']`` để
        ``finalize_campaign_run`` sum thành ``cost_micros``. Implementation
        nằm ở :meth:`_execute_and_persist_impl`; wrapper này chỉ quản lý
        contextvar để body không phải re-indent.
        """
        from app.services.token_tracking_service import current_campaign_run_id

        campaign_run_token = None
        if campaign_run_id is not None:
            campaign_run_token = current_campaign_run_id.set(str(campaign_run_id))
        try:
            return await self._execute_and_persist_impl(
                session=session,
                workspace_id=workspace_id,
                query=query,
                table_id=table_id,
                user_id=user_id,
                client_id=client_id,
                limit=limit,
                filters=filters,
                campaign_spec=campaign_spec,
                campaign=campaign,
                campaign_run_id=campaign_run_id,
            )
        finally:
            if campaign_run_token is not None:
                current_campaign_run_id.reset(campaign_run_token)

    async def _execute_and_persist_impl(
        self,
        session: AsyncSession,
        workspace_id: int,
        query: str = "",
        table_id: str | None = None,
        user_id: UUID | None = None,
        client_id: str | None = None,
        limit: int = 50,
        filters: dict[str, Any] | None = None,
        campaign_spec: CampaignSpec | None = None,
        campaign: Any | None = None,
        campaign_run_id: UUID | None = None,
    ) -> LeadGenOrchestratorResult:
        """Body của :meth:`execute_and_persist` (contextvar đã set bởi wrapper)."""
        from app.services.lead_batch_service import LeadBatchService

        effective_table_id = (
            campaign_spec.table_id if campaign_spec and campaign_spec.table_id else table_id
        )
        effective_client_id = (
            campaign_spec.client_id if campaign_spec and campaign_spec.client_id else client_id
        )

        table_uuid: UUID | None = None
        if effective_table_id:
            try:
                table_uuid = UUID(str(effective_table_id))
            except (ValueError, TypeError):
                table_uuid = None

        search_result = await self.execute_multi_source_lead_gen(
            workspace_id=workspace_id,
            query=query,
            filters=filters,
            table_id=effective_table_id,
            limit=limit,
            campaign_spec=campaign_spec,
            db_session=session,
        )

        campaign_id = getattr(campaign, "id", None) if campaign is not None else None

        # Local helper: finalize run (nếu có) + commit 1 điểm.
        # Mọi return path của hàm này phải đi qua đây — fix T0 (leads roll back
        # trong prod vì không commit) và không bỏ run ở trạng thái 'running'.
        async def _finalize(
            run_status: str,
            *,
            stats: dict[str, Any] | None = None,
            error: str | None = None,
            accepted_lead_ids: list[UUID] | None = None,
            role: str | None = None,
        ) -> None:
            if campaign is not None and campaign_run_id is not None:
                from app.lead_intelligence.services import campaign_service

                if accepted_lead_ids:
                    await campaign_service.persist_campaign_leads(
                        session,
                        campaign=campaign,
                        run_id=campaign_run_id,
                        accepted_lead_ids=accepted_lead_ids,
                        role=role or "buyer",
                        stats=stats if stats is not None else {},
                    )
                await campaign_service.finalize_campaign_run(
                    session,
                    run_id=campaign_run_id,
                    status=run_status,
                    stats=stats,
                    error=error,
                )
            await session.commit()

        def _tag_result() -> None:
            search_result.campaign_id = campaign_id
            search_result.campaign_run_id = campaign_run_id

        if not search_result.leads:
            empty_stats: dict[str, Any] = {
                "ingested_count": 0,
                "accepted_lead_count": 0,
            }
            # AI-43.3: post-filter chạy upstream ở generation seam — counters
            # đã nằm trong search_result; giữ chúng trong run stats.
            if search_result.supply_filter_counters:
                empty_stats["supply_filter_counters"] = (
                    search_result.supply_filter_counters
                )
            await _finalize("succeeded", stats=empty_stats)
            _tag_result()
            return search_result

        # Epic 43.4: supply leads được tag role/visibility qua extra_metadata
        # ngay tại build site — demand path không thêm key nào. Tag nằm trong
        # lead_dict, ingest_batch passthrough + upsert JSONB merge giữ key cũ.
        supply_tags: dict[str, Any] | None = None
        if campaign_spec is not None:
            # AI-43.4: dùng helper chung _spec_direction thay duck-typing inline.
            if _spec_direction(campaign_spec) == "supply":
                spec_name = (
                    campaign_spec.get("name", "")
                    if isinstance(campaign_spec, dict)
                    else getattr(campaign_spec, "name", "")
                )
                spec_visibility = (
                    campaign_spec.get("visibility", "private")
                    if isinstance(campaign_spec, dict)
                    else getattr(campaign_spec, "visibility", "private")
                )
                supply_tags = {
                    "lead_role": "supplier",
                    "campaign_direction": "supply",
                    "campaign_key": spec_name,
                    "visibility": spec_visibility,
                }

        lead_dicts: list[dict[str, Any]] = []
        for lead in search_result.leads:
            extra_metadata: dict[str, Any] = dict(lead.raw_data.get("extra_metadata") or {})
            if supply_tags is not None:
                extra_metadata.update(supply_tags)
            lead_dicts.append(
                {
                    "client_id": effective_client_id,
                    "table_id": table_uuid,
                    "source": ",".join(lead.sources)
                    if lead.sources
                    else lead.source_name,
                    "source_url": (
                        lead.source_url
                        or lead.raw_data.get("url")
                        or lead.raw_data.get("source_url")
                        or lead.raw_data.get("detail_url")
                        or lead.raw_data.get("dossier_url")
                    ),
                    "company_name": lead.company_name or lead.title or "Doanh nghiệp",
                    "domain": lead.canonical_domain,
                    "industry": lead.raw_data.get("industry"),
                    "location": lead.city or lead.address,
                    "fit_score": lead.confidence_score,
                    "schema_completeness_score": lead.schema_completeness_score,
                    "needs_enrichment": bool(lead.needs_enrichment),
                    "area": lead.area,
                    "phone": lead.primary_phone,
                    "email": lead.primary_email,
                    "tax_id": lead.tax_id,
                    "contact_name": lead.contact_name or lead.legal_rep,
                    "title": lead.title,
                    "extra_metadata": extra_metadata,
                }
            )

        service = LeadBatchService()
        try:
            # Epic 44.1: SAVEPOINT quanh ingest — lỗi DB abort tx; rollback tới
            # savepoint giữ outer tx khỏe để finalize run 'failed' + commit.
            async with session.begin_nested():
                summary = await service.ingest_batch(
                    session, workspace_id, lead_dicts
                )
        except Exception as exc:  # lead intelligence operation fallback
            logger.error("Failed to persist leads via LeadBatchService: %s", exc)
            await _finalize(
                "failed",
                error=f"ingest_batch failed: {exc}",
                stats={"ingested_count": 0, "failed_count": 1},
            )
            degraded = LeadGenOrchestratorResult(
                status="degraded",
                total_discovered=search_result.total_discovered,
                total_deduplicated=0,
                leads=[],
                degraded_sources=[
                    *search_result.degraded_sources,
                    "persistence_error",
                ],
                table_id=table_id,
                campaign_id=campaign_id,
                campaign_run_id=campaign_run_id,
            )
            return degraded

        # Filter response to only the leads that survived DNC and DB upsert.
        accepted = summary.get("accepted") or [True] * len(search_result.leads)
        search_result.leads = [
            lead for lead, ok in zip(search_result.leads, accepted, strict=True) if ok
        ]
        search_result.total_deduplicated = len(search_result.leads)

        new_lead_ids = summary.get("accepted_lead_ids") or []
        assignment = await self._assign_new_leads(session, workspace_id, new_lead_ids)

        # Epic 44.1: junction + finalize run trước commit. Role suy ra từ
        # campaign direction (buyer=demand, supplier=supply).
        role = "buyer"
        if campaign is not None:
            campaign_direction = getattr(campaign, "direction", None) or (
                campaign_spec.direction
                if campaign_spec is not None
                and hasattr(campaign_spec, "direction")
                else "demand"
            )
            role = "supplier" if campaign_direction == "supply" else "buyer"
        success_stats: dict[str, Any] = {
            "ingested_count": summary.get("ingested_count", 0),
            "skipped_blacklisted_count": summary.get(
                "skipped_blacklisted_count", 0
            ),
            "failed_count": summary.get("failed_count", 0),
            "accepted_lead_count": len(new_lead_ids),
            "execution_time_ms": summary.get("execution_time_ms"),
        }
        # AI-43.3: counters từ generation seam — observable trên cả happy path
        # (trước đây chỉ xuất hiện ở early-return khi post-filter rỗng).
        if search_result.supply_filter_counters:
            success_stats["supply_filter_counters"] = (
                search_result.supply_filter_counters
            )
        await _finalize(
            "succeeded",
            stats=success_stats,
            accepted_lead_ids=list(new_lead_ids),
            role=role,
        )

        # Update the search result with actual persistence counts.
        existing_summary = getattr(search_result, "deduplication_summary", None)
        if not isinstance(existing_summary, dict):
            existing_summary = {}
        search_result.deduplication_summary = {
            **existing_summary,
            "deduplicated_count": len(search_result.leads),
            "dnc_suppressed_count": summary.get("skipped_blacklisted_count", 0),
            "failed_count": summary.get("failed_count", 0),
            # Fail-visible: a silent 200 with 0 assignments hid the Redis-less
            # orchestrator bug (QA-REPRO-2026-12-02 bug 3) for weeks.
            "assignment_status": assignment["assignment_status"],
            "assigned_count": assignment["total_assigned"],
        }
        if assignment["assignment_status"] == "failed":
            search_result.degraded_sources = [
                *search_result.degraded_sources,
                "assignment_failed",
            ]
        _tag_result()
        return search_result

    @staticmethod
    def _build_location_match_metadata(
        final_leads: list[NormalizedLead],
        degraded_sources: list[str],
        adapters: list[Any],
        location_profile: Any | None,
        icp_criteria: ICPCriteria | None,
    ) -> LocationMatchMetadata:
        """Compute matched/outside counts and diagnose empty smoke-test results.

        A lead counts as "matched" when its ``location_match_score`` meets the
        province-match threshold (65.0 = district-required province match).
        When no location profile is set every lead is treated as matched.
        """
        threshold = 65.0
        metadata = LocationMatchMetadata(threshold=threshold)

        if location_profile is None:
            metadata.matched_count = len(final_leads)
            metadata.outside_count = 0
        else:
            for lead in final_leads:
                score = lead.location_match_score
                if score is not None and score >= threshold:
                    metadata.matched_count += 1
                else:
                    metadata.outside_count += 1

        if final_leads:
            return metadata

        diagnostics: list[str] = []
        reason: str | None = None

        adapter_names = {getattr(a, "source_name", "") for a in adapters}
        degraded_set = set(degraded_sources)
        all_degraded = bool(adapter_names) and adapter_names.issubset(degraded_set)

        if all_degraded or "no_adapters_available" in degraded_set:
            reason = "SOURCE_DEGRADED"
            diagnostics.append("SOURCE_DEGRADED")
        elif location_profile is not None and (
            getattr(location_profile, "district_codes", None)
            or getattr(location_profile, "ward_names", None)
        ):
            reason = "NO_DATA_IN_LOCATION"
            diagnostics.append("NO_DATA_IN_LOCATION")
        elif (
            icp_criteria is not None
            and (icp_criteria.min_fit_score > 0.0 or icp_criteria.negative_keywords)
        ):
            reason = "FILTERS_TOO_NARROW"
            diagnostics.append("FILTERS_TOO_NARROW")
        elif location_profile is not None:
            reason = "NO_DATA_IN_LOCATION"
            diagnostics.append("NO_DATA_IN_LOCATION")
        else:
            reason = "FILTERS_TOO_NARROW"
            diagnostics.append("FILTERS_TOO_NARROW")

        metadata.zero_leads_reason = reason
        metadata.zero_leads_diagnostics = diagnostics
        return metadata


def _is_numeric_only(text: str) -> bool:
    """Return True if text contains only digits (after removing punctuation)."""
    return bool(text) and text.replace(".", "").replace(",", "").isdigit()


def _has_ward_prefix(text: str, ward: str) -> bool:
    """Return True if a numeric ward token is preceded by a ward indicator."""
    clean_text = remove_diacritics(text).lower()
    if not _is_numeric_only(remove_diacritics(ward).strip()):
        return True
    # Look for phường / phuong / P. / p. / P<space> before the number
    pattern = rf"(?:phường|phuong|p\.)\s*{re.escape(ward)}|(?:phường|phuong)\s+{re.escape(ward)}"
    return bool(re.search(pattern, clean_text, re.IGNORECASE))


def _is_ambiguous_district_name(name: str) -> bool:
    """Return True for district names known to exist in multiple provinces."""
    ambiguous = {"châu thành", "chau thanh", "huyện châu thành"}
    return remove_diacritics(name).lower().strip() in ambiguous


def _any_token_present(text: str, tokens: list[str]) -> bool:
    """Return True if any token appears as a word-boundary token in text."""
    for token in tokens:
        if not token:
            continue
        if LeadGenOrchestrator._contains_word_boundary_token(text, token):
            return True
    return False

