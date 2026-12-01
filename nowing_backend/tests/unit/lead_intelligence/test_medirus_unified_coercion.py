"""Pin the Medirus unified-shape coercion added for infra hardening.

When ``MEDIRUS_USE_UNIFIED_DISPATCH`` is on, classified adapters receive
canonical post records (``externalId``/``authorName``/``content``/``postUrl``…)
instead of local-scrape keys. The coercion in ``base.py`` rewrites those
records into the alias keys adapters already read. Without it, every unified
item normalized to an all-None lead and was dropped at ingest.
"""

from __future__ import annotations

import pytest

from app.lead_intelligence.adapters.base import (
    RawLeadRecord,
    coerce_medirus_unified,
    is_medirus_unified_shape,
    medirus_unified_to_common,
)
from app.lead_intelligence.adapters.batdongsan import BatdongsanLeadAdapter
from app.lead_intelligence.adapters.chotot import ChototLeadAdapter
from app.lead_intelligence.adapters.muaban_bds import MuabanBdsLeadAdapter

UNIFIED_ITEM = {
    "externalId": "129083456",
    "authorId": "a1b2c3",
    "authorName": "Cộng Đồng Nhà Đất",
    "category": "bds",
    "content": (
        "Bán gấp căn hộ 2PN trung tâm Đà Nẵng, sổ đỏ chính chủ\n"
        "Giá: 7,79 tỷ\n"
        "Địa điểm: Hải Châu, Đà Nẵng\n"
        "Liên hệ: 0905 123 456 anh Tuấn"
    ),
    "crawledAt": "2026-11-18T15:00:00Z",
    "dataQuality": "high",
    "id": "ct_12345",
    "likesCount": 3,
    "mediaUrls": ["https://img.nhatot.com/1.jpg"],
    "metadata": {"region_name": "Đà Nẵng"},
    "platform": "chotot",
    "postUrl": "https://www.nhatot.com/ban-can-ho-129083456.htm",
    "publishedAt": "2026-11-17T10:00:00Z",
    "repliesCount": 1,
    "repostsCount": 0,
    "viewsCount": 152,
}


class TestShapeDetection:
    def test_unified_shape_detected(self):
        assert is_medirus_unified_shape(UNIFIED_ITEM) is True

    def test_local_shape_not_detected(self):
        local = {"title": "Bán nhà", "account_name": "Chị Lan", "phone": "0912345678"}
        assert is_medirus_unified_shape(local) is False

    def test_requires_three_signature_keys(self):
        partial = {"externalId": "x", "postUrl": "https://x.com/1"}  # only 2
        assert is_medirus_unified_shape(partial) is False

    def test_non_dict_rejected(self):
        assert is_medirus_unified_shape(None) is False
        assert is_medirus_unified_shape("content") is False
        assert is_medirus_unified_shape([]) is False


class TestCoercion:
    def test_identity_fields(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["listing_id"] == "129083456"
        assert merged["external_id"] == "129083456"

    def test_title_is_first_content_line(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["title"].startswith("Bán gấp căn hộ 2PN")

    def test_author_maps_to_company_and_account(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["account_name"] == "Cộng Đồng Nhà Đất"
        assert merged["company_name"] == "Cộng Đồng Nhà Đất"
        assert merged["contact_name"] == "Cộng Đồng Nhà Đất"

    def test_location_from_metadata_and_labeled_line(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["city"] == "Đà Nẵng"
        assert merged["address"] == "Hải Châu, Đà Nẵng"

    def test_price_ty_comma_decimal(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["price_value"] == pytest.approx(7_790_000_000.0)

    def test_price_trieu(self):
        item = {**UNIFIED_ITEM, "content": "Cho thuê nhà\nGiá: 500 triệu"}
        merged = medirus_unified_to_common(item)
        assert merged["price_value"] == pytest.approx(500_000_000.0)

    def test_no_price_stays_none(self):
        item = {**UNIFIED_ITEM, "content": "Bán đất Đà Nẵng, giá thỏa thuận"}
        merged = medirus_unified_to_common(item)
        assert merged["price_value"] is None

    def test_phone_extracted_from_content(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["phone"] == "0905123456"
        assert merged["contact_phone"] == "0905123456"

    def test_url_fields(self):
        merged = medirus_unified_to_common(UNIFIED_ITEM)
        assert merged["detail_url"] == "https://www.nhatot.com/ban-can-ho-129083456.htm"
        assert merged["source_url"] == "https://www.nhatot.com/ban-can-ho-129083456.htm"

    def test_passthrough_for_local_shape(self):
        local = {"title": "Bán nhà", "account_name": "Chị Lan"}
        assert coerce_medirus_unified(local) is local


class TestAdapterNormalize:
    def test_chotot_normalizes_unified_record(self):
        adapter = ChototLeadAdapter()
        raw = RawLeadRecord(
            source_name="chotot", source_id="129083456", data=dict(UNIFIED_ITEM)
        )
        lead = adapter.normalize_lead(raw)
        assert lead.title.startswith("Bán gấp căn hộ 2PN")
        assert lead.company_name == "Cộng Đồng Nhà Đất"
        assert lead.primary_phone == "0905123456"
        assert lead.city == "Đà Nẵng"
        assert lead.price == pytest.approx(7_790_000_000.0)
        assert lead.source_url == "https://www.nhatot.com/ban-can-ho-129083456.htm"
        assert lead.confidence_score == 80.0

    def test_chotot_contact_candidates_unified(self):
        adapter = ChototLeadAdapter()
        raw = RawLeadRecord(
            source_name="chotot", source_id="129083456", data=dict(UNIFIED_ITEM)
        )
        candidates = adapter.extract_contact_candidates(raw)
        phones = [c.value for c in candidates if c.channel == "phone"]
        assert "0905123456" in phones

    def test_batdongsan_normalizes_unified_record(self):
        adapter = BatdongsanLeadAdapter()
        raw = RawLeadRecord(
            source_name="batdongsan", source_id="bds_42", data=dict(UNIFIED_ITEM)
        )
        lead = adapter.normalize_lead(raw)
        assert lead.primary_phone == "0905123456"
        assert lead.company_name  # not empty — degenerate reject avoided
        assert lead.source_url == "https://www.nhatot.com/ban-can-ho-129083456.htm"

    def test_muaban_bds_normalizes_unified_record(self):
        adapter = MuabanBdsLeadAdapter()
        raw = RawLeadRecord(
            source_name="muaban_bds", source_id="mb_9", data=dict(UNIFIED_ITEM)
        )
        lead = adapter.normalize_lead(raw)
        assert lead.primary_phone == "0905123456"
        assert lead.price == pytest.approx(7_790_000_000.0)
        assert lead.source_url == "https://www.nhatot.com/ban-can-ho-129083456.htm"

    def test_local_shape_unchanged(self):
        """Regression: local scrape shape must keep working identically."""
        adapter = ChototLeadAdapter()
        local = {
            "title": "Bán nhà mặt tiền",
            "account_name": "Chị Lan",
            "phone": "0912345678",
            "city": "Hồ Chí Minh",
            "price_value": 3_200_000_000,
        }
        raw = RawLeadRecord(source_name="chotot", source_id="ct_1", data=local)
        lead = adapter.normalize_lead(raw)
        assert lead.title == "Bán nhà mặt tiền"
        assert lead.contact_name == "Chị Lan"
        assert lead.city == "Hồ Chí Minh"
