"""Tests for the 2026-12-02 review gaps:

- Gap health: /health must report redis=connected|missing so a silently
  Redis-less deployment (the bug-3 root cause) is observable.
- Gap orchestrator log: init must log redis=connected|MISSING.

These are unit tests: the redis probe is faked, no real redis is needed.
"""

from __future__ import annotations

import logging
from unittest.mock import AsyncMock

import pytest

pytestmark = pytest.mark.unit


@pytest.mark.asyncio
async def test_health_check_reports_redis_connected(monkeypatch):
    from app.app.factory import _redis_health

    fake_client = type("R", (), {"ping": AsyncMock(return_value=True)})()
    monkeypatch.setattr(
        "app.redis_client.get_redis_client", AsyncMock(return_value=fake_client)
    )

    assert await _redis_health() == "connected"


@pytest.mark.asyncio
async def test_health_check_reports_redis_missing_on_error(monkeypatch):
    from app.app.factory import _redis_health

    async def _boom():
        raise ConnectionError("redis down")

    fake_client = type("R", (), {"ping": staticmethod(_boom)})()
    monkeypatch.setattr(
        "app.redis_client.get_redis_client", AsyncMock(return_value=fake_client)
    )

    assert await _redis_health() == "missing"


@pytest.mark.asyncio
async def test_health_check_redis_missing_on_timeout(monkeypatch):
    import asyncio

    from app.app.factory import _redis_health

    async def _hang():
        await asyncio.sleep(10)

    fake_client = type("R", (), {"ping": staticmethod(_hang)})()
    monkeypatch.setattr(
        "app.redis_client.get_redis_client", AsyncMock(return_value=fake_client)
    )

    assert await _redis_health() == "missing"


@pytest.mark.asyncio
async def test_health_endpoint_includes_redis_field(monkeypatch):
    from app.app import factory

    monkeypatch.setattr(
        factory, "_redis_health", AsyncMock(return_value="missing")
    )
    # The endpoint is exempt from rate limiting; call it directly.
    response = await factory.health_check()
    assert response["status"] == "ok"
    assert response["redis"] == "missing"


def test_orchestrator_init_logs_redis_state(caplog):
    from app.lead_intelligence.services.lead_gen_orchestrator import (
        LeadGenOrchestrator,
    )

    with caplog.at_level(logging.INFO, logger="app.lead_intelligence.services.lead_gen_orchestrator"):
        LeadGenOrchestrator()
    assert any("redis=MISSING" in r.message for r in caplog.records)

    caplog.clear()
    fake_redis = object()
    with caplog.at_level(logging.INFO, logger="app.lead_intelligence.services.lead_gen_orchestrator"):
        LeadGenOrchestrator(redis=fake_redis)
    assert any("redis=connected" in r.message for r in caplog.records)
