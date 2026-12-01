"""Universal LeadSourceAdapter Abstract Base Class and Data Contracts (Story 21.15)."""

from __future__ import annotations

import logging
import re
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)


class LeadSourceCategory(StrEnum):
    """Categorization of lead scrapers and data providers."""

    REAL_ESTATE = "REAL_ESTATE"
    JOB_MARKET = "JOB_MARKET"
    ENTERPRISE = "ENTERPRISE"
    SOCIAL = "SOCIAL"
    E_COMMERCE = "E_COMMERCE"
    NEWS = "NEWS"
    FINANCE = "FINANCE"
    GENERAL = "GENERAL"


class ContactCandidate(BaseModel):
    """Potential contact method extracted from raw records or unmasked listings."""

    model_config = ConfigDict(from_attributes=True)

    channel: str = Field(
        ..., description="Contact channel: 'phone', 'email', 'zalo', 'linkedin'"
    )
    value: str = Field(..., description="Normalized contact value")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    metadata: dict[str, Any] = Field(default_factory=dict)


class RawLeadRecord(BaseModel):
    """Unprocessed data record returned by a platform-specific scraper."""

    model_config = ConfigDict(from_attributes=True)

    source_name: str = Field(..., description="Identifier of the scraper adapter")
    source_id: str = Field(
        ..., description="Native ID or URL of the record on the source platform"
    )
    data: dict[str, Any] = Field(default_factory=dict)
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    category: LeadSourceCategory = LeadSourceCategory.GENERAL


class NormalizedLead(BaseModel):
    """Standardized lead entity ready for deduplication, scoring, and DB persistence."""

    model_config = ConfigDict(from_attributes=True)

    source_name: str
    source_id: str
    title: str | None = None
    company_name: str | None = None
    primary_phone: str | None = None
    primary_email: str | None = None
    tax_id: str | None = None
    canonical_domain: str | None = None
    contact_name: str | None = None
    legal_rep: str | None = None
    address: str | None = None
    city: str | None = None
    # Epic 43.3: tín hiệu chất lượng supplier cho supply post-filter
    rating: float | None = None
    verified: bool | None = None
    price: float | None = None
    area: float | None = None
    source_url: str | None = None
    confidence_score: float = 70.0
    schema_completeness_score: float | None = None
    icp_fit_score: float | None = None
    intent_signal_score: float | None = None
    needs_enrichment: bool | None = None
    sources: list[str] = Field(default_factory=list)
    contact_candidates: list[ContactCandidate] = Field(default_factory=list)
    raw_data: dict[str, Any] = Field(default_factory=dict)
    location_match_score: float | None = None

    def model_post_init(self, __context: Any) -> None:
        if not self.sources and self.source_name:
            self.sources = [self.source_name]


# ReDoS-safe linear regex for Vietnamese mobile and landline numbers
_CLEAN_NON_DIGITS = re.compile(r"[^\d+]")
_PHONE_TOKEN_PATTERN = re.compile(
    r"(?:(?<=[^\d])|^)(?:\+84|84|0)[0-9\s\.\-]{8,15}(?:(?=[^\d])|$)"
)
_VALID_VN_PREFIXES = (
    # Viettel / Vinaphone / Mobifone / Vietnamobile / Gmobile / Itelecom / Wintel / FPT
    "032",
    "033",
    "034",
    "035",
    "036",
    "037",
    "038",
    "039",
    "052",
    "055",
    "056",
    "058",
    "059",
    "070",
    "076",
    "077",
    "078",
    "079",
    "081",
    "082",
    "083",
    "084",
    "085",
    "086",
    "087",
    "088",
    "089",
    "090",
    "091",
    "092",
    "093",
    "094",
    "095",
    "096",
    "097",
    "098",
    "099",
    # Fixed landline prefixes across 63 provinces in Vietnam (020x to 029x)
    "020",
    "021",
    "022",
    "023",
    "024",
    "025",
    "026",
    "027",
    "028",
    "029",
)


def normalize_vietnamese_phone(raw_phone: str) -> str:
    """
    Standardize a Vietnamese phone number to a 10-digit (mobile) or 11-digit (fixed) format starting with '0'.
    Handles '+84', '0084', '84', '.', ' ', '-' separators safely.
    """
    if not raw_phone:
        return ""

    cleaned = _CLEAN_NON_DIGITS.sub("", raw_phone.strip())
    if cleaned.startswith("+84"):
        cleaned = "0" + cleaned[3:]
    elif cleaned.startswith("0084"):
        cleaned = "0" + cleaned[4:]
    elif cleaned.startswith("84") and len(cleaned) in (11, 12):
        cleaned = "0" + cleaned[2:]

    # Remove any extra leading zeros or residual '+' characters
    if cleaned.startswith("00"):
        cleaned = "0" + cleaned[2:]
    cleaned = cleaned.replace("+", "")

    return cleaned


def _to_float(value: Any) -> float | None:
    """Safely cast a value to float, returning ``None`` on non-numeric input."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def extract_phones_from_text(text: str) -> list[str]:
    """
    Safely extract unique, normalized Vietnamese phone numbers from arbitrary text.
    Uses linear-time parsing to prevent catastrophic backtracking (ReDoS safe).
    """
    if not text or not isinstance(text, str):
        return []

    # Limit maximum text chunk evaluated at once to avoid CPU spikes
    bounded_text = text[:50000]

    found_phones: set[str] = set()
    for match in _PHONE_TOKEN_PATTERN.finditer(bounded_text):
        candidate = match.group(0)
        norm = normalize_vietnamese_phone(candidate)
        if len(norm) in (10, 11) and any(
            norm.startswith(pfx) for pfx in _VALID_VN_PREFIXES
        ):
            found_phones.add(norm)

    return sorted(found_phones)


class LeadSourceAdapter(ABC):
    """Abstract Base Class for all universal scraper adapters."""

    source_name: str
    category: LeadSourceCategory = LeadSourceCategory.GENERAL
    last_execution_status: str = "ok"
    supported_provinces: ClassVar[tuple[str, ...]] = ("*",)
    coverage_quality_by_location: ClassVar[MappingProxyType[str, str | float]] = (
        MappingProxyType({})
    )
    priority: int = 1
    lead_quota: int = 50
    # Epic 43.2: adapter tham gia chiều supply (thầu / mua sắm công)
    supply_eligible: bool = False

    @abstractmethod
    async def search_leads(
        self,
        workspace_id: int,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 50,
    ) -> list[RawLeadRecord]:
        """Search and fetch raw lead records from upstream scraper platform."""
        ...

    @abstractmethod
    def normalize_lead(self, raw_record: RawLeadRecord) -> NormalizedLead:
        """Transform a raw scraper record into standardized NormalizedLead."""
        ...

    @abstractmethod
    def extract_contact_candidates(
        self, raw_record: RawLeadRecord
    ) -> list[ContactCandidate]:
        """Extract phone numbers, emails, and social profiles from raw lead data."""
        ...


async def resolve_exec_status(
    adapter: LeadSourceAdapter, workspace_id: int | None
) -> str:
    """Resolve an adapter's execution status per workspace.

    Adapters backed by persistent per-tenant state (e.g. ``websets``) may
    implement ``get_workspace_status(workspace_id)`` to report DB-backed
    status; everything else falls back to the singleton ``last_execution_status``
    attribute. DB/lookup failures degrade to the attribute rather than raising.
    """
    if workspace_id is not None:
        getter = getattr(adapter, "get_workspace_status", None)
        if callable(getter):
            try:
                status = await getter(workspace_id)
            except Exception as exc:
                logger.warning(
                    "get_workspace_status failed for %s (workspace %s): %s",
                    adapter.source_name,
                    workspace_id,
                    exc,
                )
            else:
                if status is not None:
                    return status
    return getattr(adapter, "last_execution_status", "ok")


# ---------------------------------------------------------------------------
# Medirus unified-shape coercion (infra hardening, 2026-11-18).
#
# When ``MEDIRUS_USE_UNIFIED_DISPATCH`` is on, classified/social platform items
# arrive in Medirus' canonical post schema — keys like ``externalId``,
# ``authorName``, ``content``, ``postUrl``, ``publishedAt``, ``metadata`` —
# instead of each scraper's local shape (``title``, ``price_value``,
# ``account_name``...). Adapters whose ``normalize_lead`` only reads local keys
# silently produce all-None leads. ``is_medirus_unified_shape`` detects the
# canonical shape and ``medirus_unified_to_common`` rewrites it into a superset
# dict carrying every alias key the adapters already read, so existing
# normalize/extract code paths work unchanged.
# ---------------------------------------------------------------------------

MEDIRUS_UNIFIED_SIGNATURE_KEYS: frozenset[str] = frozenset(
    {
        "externalId",
        "postUrl",
        "authorName",
        "authorId",
        "publishedAt",
        "crawledAt",
        "dataQuality",
        "mediaUrls",
        "viewsCount",
        "likesCount",
        "repliesCount",
        "repostsCount",
        "platform",
        "content",
        "metadata",
    }
)

_EMAIL_TOKEN_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

# "Giá: 7,79 tỷ" / "500 triệu" / "1.5 tỷ" / "12 nghìn" / "2tr5"
_VN_PRICE_PATTERN = re.compile(
    r"(?:giá|gia|price)\s*:?\s*(\d[\d.,]*)\s*(tỷ|ty|tỉ|triệu|tr|nghìn|nghin|k|đồng|dong|vnđ|vnd)"
    r"|(\d[\d.,]*)\s*(tỷ|ty|tỉ|triệu|tr|nghìn|nghin|k)\b",
    re.IGNORECASE,
)

_VN_PRICE_MULTIPLIERS = {
    "tỷ": 1e9,
    "ty": 1e9,
    "tỉ": 1e9,
    "triệu": 1e6,
    "tr": 1e6,
    "nghìn": 1e3,
    "nghin": 1e3,
    "k": 1e3,
    "đồng": 1.0,
    "dong": 1.0,
    "vnđ": 1.0,
    "vnd": 1.0,
}

# Labeled content lines used by Medirus scrapers for classified posts:
# "Địa điểm: ...", "Địa chỉ: ...", "Khu vực: ..."
_LOCATION_LABEL_PATTERN = re.compile(
    r"(?:địa điểm|dia diem|địa chỉ|dia chi|khu vực|khu vuc)\s*[:：]\s*(.+)",
    re.IGNORECASE,
)


def is_medirus_unified_shape(data: dict[str, Any] | None) -> bool:
    """True when ``data`` looks like a Medirus canonical post record."""
    if not isinstance(data, dict):
        return False
    return len(MEDIRUS_UNIFIED_SIGNATURE_KEYS.intersection(data.keys())) >= 3


def _parse_vn_price(text: str) -> float | None:
    """Parse a Vietnamese price expression (tỷ/triệu/nghìn/đồng) to VND float."""
    match = _VN_PRICE_PATTERN.search(text)
    if not match:
        return None
    number_raw = match.group(1) or match.group(3) or ""
    unit = (match.group(2) or match.group(4) or "").lower()
    multiplier = _VN_PRICE_MULTIPLIERS.get(unit)
    if not number_raw or multiplier is None:
        return None
    # VN convention: comma is the decimal separator for tỷ ("7,79 tỷ"),
    # dots are thousand separators ("1.500.000"). For triệu+, a trailing
    # 1-2 digit group after the last separator reads as decimal.
    cleaned = number_raw.strip()
    if "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif cleaned.count(".") > 1:
        cleaned = cleaned.replace(".", "")
    try:
        return float(cleaned) * multiplier
    except ValueError:
        return None


def _location_line(content: str) -> str | None:
    """Return the value of a 'Địa điểm:'/'Địa chỉ:' labeled line, if any."""
    for line in content.splitlines()[:40]:
        m = _LOCATION_LABEL_PATTERN.search(line.strip())
        if m:
            value = m.group(1).strip()
            return value[:200] or None
    return None


def medirus_unified_to_common(data: dict[str, Any]) -> dict[str, Any]:
    """Rewrite a Medirus canonical post record into local-shape alias keys.

    Returns a NEW dict — original keys are preserved and a superset of the
    alias keys read by chotot/batdongsan/muaban_bds/social adapters is added
    (``title``, ``account_name``, ``city``, ``price_value``, ``phone``,
    ``detail_url``, ``listing_id``, ``body``...). Non-unified records must
    NOT be passed here — gate with :func:`is_medirus_unified_shape`.
    """
    content = str(data.get("content") or "")
    author = data.get("authorName") or data.get("author")
    url = str(data.get("postUrl") or data.get("url") or "")
    external_id = data.get("externalId") or data.get("id")
    metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}

    lines = [line.strip() for line in content.splitlines() if line.strip()]
    title = (lines[0] if lines else str(data.get("title") or ""))[:200]

    phones = extract_phones_from_text(content)
    price = _parse_vn_price(content)
    labeled_location = _location_line(content)
    city = (
        metadata.get("region_name")
        or metadata.get("city")
        or metadata.get("area_name")
        or data.get("region_name")
        or labeled_location
    )
    email = data.get("authorEmail")
    if not email:
        email_match = _EMAIL_TOKEN_PATTERN.search(content)
        email = email_match.group(0) if email_match else None

    merged = dict(data)
    merged.update(
        {
            # Identity / ids
            "listing_id": data.get("listing_id") or external_id,
            "list_id": data.get("list_id") or external_id,
            "ad_id": data.get("ad_id") or external_id,
            "external_id": external_id,
            # Text body
            "title": data.get("title") or title,
            "subject": data.get("subject") or title,
            "body": data.get("body") or content,
            "description": data.get("description") or content,
            # Author / company identity — dedupe key convention matches
            # ``account_name`` in local shapes (per-author collapse).
            "account_name": data.get("account_name") or author,
            "contact_name": data.get("contact_name") or author,
            "seller_name": data.get("seller_name") or author,
            "company": data.get("company") or author,
            "company_name": data.get("company_name") or author,
            "agency_name": data.get("agency_name") or author,
            # Location
            "city": data.get("city") or city,
            "region_name": data.get("region_name") or city,
            "area_name": data.get("area_name") or city,
            "location": data.get("location") or labeled_location or city,
            "address": data.get("address") or labeled_location,
            # Price
            "price_value": data.get("price_value") or price,
            "price": data.get("price") or price,
            # Contact
            "phone": data.get("phone") or (phones[0] if phones else None),
            "contact_phone": data.get("contact_phone")
            or (phones[0] if phones else None),
            "email": data.get("email") or email,
            # URLs
            "detail_url": data.get("detail_url") or url or None,
            "url": data.get("url") or url or None,
            "source_url": data.get("source_url") or url or None,
            # Timestamps
            "published_at": data.get("published_at") or data.get("publishedAt"),
        }
    )
    return merged


def coerce_medirus_unified(data: dict[str, Any]) -> dict[str, Any]:
    """Return ``medirus_unified_to_common(data)`` for unified records, else ``data``."""
    if is_medirus_unified_shape(data):
        return medirus_unified_to_common(data)
    return data
