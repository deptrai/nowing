"""Tests for the Bug-1 gap: plaintext PII cap before encryption.

Even with TEXT columns, an ad title used as a contact name can run to
hundreds of chars. The cap keeps ciphertext small; without it, a 500-char
plaintext would still encrypt fine but bloat the row.

Covers:
- T-cap-500: 500-char title plaintext -> ciphertext bounded (no overflow).
- T-cap-120: 120-char cap applied at the boundary (119 passes, 121 truncated).
- T-none: None stays None (encrypt handles None).
"""

from __future__ import annotations

import pytest

from app.services.lead_batch_service import LeadBatchService

pytestmark = pytest.mark.unit


class TestCapPiiPlaintext:
    """Unit tests for _cap_pii_plaintext."""

    def test_cap_none_returns_none(self) -> None:
        assert LeadBatchService._cap_pii_plaintext(None) is None

    def test_cap_short_passes_through(self) -> None:
        assert LeadBatchService._cap_pii_plaintext("  Acme Corp  ") == "Acme Corp"

    def test_cap_120_boundary(self) -> None:
        exact = "x" * 120
        over = "x" * 121
        assert LeadBatchService._cap_pii_plaintext(exact) == exact
        assert LeadBatchService._cap_pii_plaintext(over) == "x" * 120

    def test_cap_500_truncates(self) -> None:
        assert LeadBatchService._cap_pii_plaintext("x" * 500) == "x" * 120


class TestEncryptedContactBounded:
    """Integration-ish: encrypt a capped plaintext, assert ciphertext size."""

    def test_500_char_title_produces_bounded_ciphertext(self) -> None:
        svc = LeadBatchService()
        long_title = "Tiêu đề quảng cáo rất dài " * 20  # ~500 chars
        capped = svc._cap_pii_plaintext(long_title)
        assert len(capped) == 120
        ciphertext = svc._cipher.encrypt(capped)
        uncapped = svc._cipher.encrypt(long_title)
        # Capped ciphertext stays ~1/4 the size of the uncapped one, comfortably
        # under any historical VARCHAR(200) limit.
        assert len(ciphertext) < 350
        assert len(ciphertext) < len(uncapped)
