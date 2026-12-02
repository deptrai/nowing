"""Truncation-resilience tests for LeadBatchService (verified_contacts fix).

Bug: Fernet ciphertext of a long contact name exceeded varchar(200) on
verified_contacts, so a single bad row aborted the WHOLE bulk upsert and the
entire lead batch was lost (StringDataRightTruncationError in
/tmp/nowing-backend.log lines 4121/5831).

Fix layers:
1. Migration 258 widens name/title/phone to TEXT (integration test covers it).
2. LeadBatchService now degrades to per-row inserts inside savepoints so one
   bad row is logged and dropped, not fatal to the batch.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from sqlalchemy import Select

import app.services.lead_batch_service as lead_batch_service

pytestmark = pytest.mark.unit

_TRUNCATION_ERROR = type(
    "StringDataRightTruncationError", (Exception,), {}
)


class _Savepoint:
    """Async context manager standing in for a nested transaction."""

    def __init__(self, session: _TruncationFakeSession) -> None:
        self._session = session

    async def __aenter__(self) -> _Savepoint:
        self._session.savepoints_opened += 1
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self._session.savepoints_committed += 1
        return False  # never swallow: the service must see the failure


class _TruncationFakeSession:
    """Session whose bulk (non-SELECT) statements fail with a truncation error.

    Per-row fallback upserts (single-row INSERT) succeed, mirroring a DB where
    only over-limit rows fail.
    """

    def __init__(self, *, lead_rows: list[Any] | None = None) -> None:
        self.executed: list[Any] = []
        self.bulk_failures = 0
        self.row_failures = 0
        self.savepoints_opened = 0
        self.savepoints_committed = 0
        self._lead_rows = lead_rows or []

    def _is_single_row_contacts_insert(self, stmt: Any) -> bool:
        multi = getattr(stmt, "_multi_values", None)
        if not multi:
            return True
        return len(multi[0]) == 1

    async def execute(self, stmt: Any, _params: Any | None = None) -> Any:
        if isinstance(stmt, Select):
            return _Result([])
        table_name = getattr(getattr(stmt, "table", None), "name", None)
        if table_name == "verified_contacts":
            self.executed.append(stmt)
            if self._is_single_row_contacts_insert(stmt):
                return _Result([])            # Bulk multi-row upsert: simulate the legacy varchar(200) blowup.
            self.bulk_failures += 1
            raise _TRUNCATION_ERROR(
                "value too long for type character varying(200)"
            )
        # leads upsert / workspace_tables get-or-create
        return _Result(self._lead_rows)

    @asynccontextmanager
    async def begin_nested(self) -> Any:
        sp = _Savepoint(self)
        async with sp as s:
            yield s


class _Result:
    def __init__(self, rows: list[Any]) -> None:
        self._rows = rows

    def all(self) -> list[Any]:
        return self._rows

    def scalars(self) -> _Result:
        return self

    def __iter__(self) -> Any:
        return iter(self._rows)


def _long_name_lead(value_hmac: str, **overrides: Any) -> dict[str, Any]:
    """Lead whose contact_name is long enough that Fernet ciphertext > 200."""
    long_name = "L" * 600
    return {
        "workspace_id": 1,
        "client_id": "default",
        "source": "batch_ingest",
        "company_name": long_name,
        "contact_name": long_name,
        "title": "T" * 400,
        "domain": "a.com",
        "phone": "+1234567890",
        "email": "a@b.com",
        "fit_score": 0.5,
        "intent_score": 0.0,
        "status": "new",
        "value_hmac": value_hmac,
        "id": uuid4(),
        **overrides,
    }


def _setup(monkeypatch: pytest.MonkeyPatch, rows: list[Any] | None = None) -> Any:
    from app.config import config

    monkeypatch.setattr(config, "SECRET_KEY", "test-secret-key")

    def dnc_filter(_ws: Any, batch: list[dict[str, Any]], **_kw: Any) -> Any:
        return [{"blocked_by_dnc": False} for _ in batch]

    dnc_mock = AsyncMock(side_effect=dnc_filter)
    monkeypatch.setattr(
        lead_batch_service.DncComplianceService, "batch_filter_leads", dnc_mock
    )
    return lead_batch_service.LeadBatchService()


class TestTruncationResilience:
    @pytest.mark.asyncio
    async def test_ciphertext_exceeding_200_does_not_drop_batch(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Long-name batch must still ingest: bulk fails → per-row fallback succeeds."""
        service = _setup(monkeypatch)
        lead_1_id = uuid4()
        lead_2_id = uuid4()
        session = _TruncationFakeSession(
            lead_rows=[
                SimpleNamespace(id=lead_1_id, value_hmac="hmac_long_1", key=None),
                SimpleNamespace(id=lead_2_id, value_hmac="hmac_long_2", key=None),
            ]
        )

        result = await service.ingest_batch(
            session,
            workspace_id=1,
            leads=[
                _long_name_lead("hmac_long_1"),
                _long_name_lead("hmac_long_2", phone="+84987654321"),
            ],
        )

        assert result["ingested_count"] == 2
        assert session.bulk_failures == 1
        # Bulk failed → per-row inserts ran inside savepoints and succeeded.
        assert session.savepoints_opened >= 3  # 1 bulk + 2 per-row
        assert session.row_failures == 0

    @pytest.mark.asyncio
    async def test_per_row_failure_is_contained_and_logged(
        self,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """A row failing even per-row must be logged and dropped, batch survives."""
        service = _setup(monkeypatch)
        lead_1_id = uuid4()
        lead_2_id = uuid4()
        session = _TruncationFakeSession(
            lead_rows=[
                SimpleNamespace(id=lead_1_id, value_hmac="hmac_ok_1", key=None),
                SimpleNamespace(id=lead_2_id, value_hmac="hmac_ok_2", key=None),
            ]
        )

        async def stubborn_execute(stmt: Any, _params: Any | None = None) -> Any:
            if isinstance(stmt, Select):
                return _Result([])
            table_name = getattr(getattr(stmt, "table", None), "name", None)
            if table_name == "verified_contacts":
                session.row_failures += 1
                raise _TRUNCATION_ERROR("still too long")
            return _Result(session._lead_rows)

        session.execute = stubborn_execute  # type: ignore[method-assign]

        with caplog.at_level("ERROR"):
            result = await service.ingest_batch(
                session,
                workspace_id=1,
                leads=[
                    _long_name_lead("hmac_ok_1"),
                    _long_name_lead("hmac_ok_2", phone="+84987654321"),
                ],
            )

        # Lead rows still ingested; contact rows dropped with log lines.
        assert result["ingested_count"] == 2
        assert result["lead_ids"] == [lead_1_id, lead_2_id]
        assert session.row_failures >= 3  # bulk attempt + one per row
        assert (
            sum(
                "verified_contacts row dropped" in rec.message
                for rec in caplog.records
            )
            == 2
        )
