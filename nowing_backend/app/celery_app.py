"""Celery application configuration and setup."""

import asyncio
import contextlib
import threading
import time

from celery import Celery
from celery.schedules import crontab
from celery.signals import (
    before_task_publish,
    task_postrun,
    task_prerun,
    worker_process_init,
)
from dotenv import load_dotenv

try:
    from opentelemetry import trace
except ImportError:  # pragma: no cover - optional OTel dependency
    trace = None  # type: ignore[assignment]

import logging

from app.config import config

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


@before_task_publish.connect
def _stamp_enqueue_time(headers=None, **_kwargs):
    """Stamp enqueue time so workers can measure queue wait."""
    if headers is None:
        return
    with contextlib.suppress(Exception):
        headers["nowing.enqueued_at_ns"] = str(time.monotonic_ns())
    # Propagate the publisher's RLS tenant scope so the worker enforces the
    # same isolation (DB_RLS_ENFORCE). Missing header → task_prerun defaults
    # to internal_service, preserving historical cross-tenant task access.
    with contextlib.suppress(Exception):
        from app.db.tenant_scope import serialize_scope

        scope = serialize_scope()
        if scope:
            headers["nowing.tenant_scope"] = scope


@task_prerun.connect
def _record_queue_latency(task=None, **_kwargs):
    """Record queue latency and stash task metadata for span enrichment."""
    if task is None:
        return
    try:
        from app.observability import metrics as ot_metrics

        task_name = getattr(task, "name", None) or "unknown"
        operation = ot_metrics.parse_celery_task_label(task_name)
        request = getattr(task, "request", None)
        delivery_info = getattr(request, "delivery_info", None) or {}
        queue = delivery_info.get("routing_key") or "unknown"
        scheduled = bool(
            getattr(request, "eta", None) or getattr(request, "expires", None)
        )

        with contextlib.suppress(Exception):
            request.nowing_operation = operation
            request.nowing_queue = queue
            request.nowing_scheduled = scheduled

        headers = getattr(request, "headers", None) or {}

        # Restore the publisher's tenant scope, or fall back to
        # internal_service so legacy cross-tenant tasks keep working.
        with contextlib.suppress(Exception):
            from app.db.tenant_scope import mark_internal_service, restore_scope

            scope = headers.get("nowing.tenant_scope")
            if scope:
                restore_scope(scope)
            else:
                mark_internal_service()

        enqueued_ns = headers.get("nowing.enqueued_at_ns")
        if enqueued_ns is None:
            return

        elapsed_s = (time.monotonic_ns() - int(enqueued_ns)) / 1e9
        with contextlib.suppress(Exception):
            request.nowing_queue_latency_ms = elapsed_s * 1000

        ot_metrics.record_celery_queue_latency(
            elapsed_s,
            task_name=task_name,
            queue=queue,
            scheduled=scheduled,
            operation=operation,
        )
    # queue latency metric recording failure; suppress exception
    except Exception as exc:
        logger.debug("Suppressed %r", exc)


@task_postrun.connect
def _set_celery_span_attributes(task=None, **_kwargs):
    """Attach derived queue metadata to the active Celery run span."""
    if task is None or trace is None:
        return

    try:
        request = getattr(task, "request", None)
        if request is None:
            return

        span = trace.get_current_span()

        operation = getattr(request, "nowing_operation", None)
        if operation:
            span.set_attribute("celery.task.operation", operation)

        latency_ms = getattr(request, "nowing_queue_latency_ms", None)
        if latency_ms is not None:
            span.set_attribute("celery.queue.latency_ms", latency_ms)
    except Exception as exc:  # span attribute attachment failure; suppress exception
        logger.debug("Suppressed %r", exc)


async def _run_scraper_rule_subscriber() -> None:
    """Celery worker background: listen for scraper-rule invalidations."""
    from app.redis_client import get_redis_client
    from app.services import scraper_rule_pubsub

    try:
        redis = await get_redis_client()
        await scraper_rule_pubsub.start_rule_subscriber(redis)
    # Worker TTL cache (5s) provides a safe fallback when pub/sub is down.
    except Exception as exc:  # scraper rule pubsub subscriber start failure
        logger.debug("Suppressed %r", exc)


def _start_scraper_rule_subscriber_thread() -> None:
    # pi-lens-ignore: python-thread-global-write — daemon thread, no shared mutable state
    threading.Thread(
        target=lambda: asyncio.run(_run_scraper_rule_subscriber()),
        daemon=True,
        name="scraper-rule-subscriber",
    ).start()


@worker_process_init.connect
def init_worker(**kwargs):
    """Initialize the LLM Router and Image Gen Router when a Celery worker process starts.

    This ensures the Auto mode (LiteLLM Router) is available for background tasks
    like agent workflows and image generation.
    """
    from app.observability.bootstrap import init_otel

    init_otel(app=None, traces=True, metrics=True, logs=True)

    from app.config import (
        initialize_image_gen_router,
        initialize_llm_router,
        initialize_openrouter_integration,
        initialize_pricing_registration,
    )

    initialize_openrouter_integration()
    initialize_pricing_registration()
    initialize_llm_router()
    initialize_image_gen_router()
    _start_scraper_rule_subscriber_thread()


# Celery configuration, sourced from the central Config singleton
CELERY_BROKER_URL = config.CELERY_BROKER_URL
CELERY_RESULT_BACKEND = config.CELERY_RESULT_BACKEND
CELERY_TASK_DEFAULT_QUEUE = config.CELERY_TASK_DEFAULT_QUEUE

# Schedule checker interval
# Format: "<number><unit>" where unit is 'm' (minutes) or 'h' (hours)
# Examples: "1m" (every minute), "5m" (every 5 minutes), "1h" (every hour)
SCHEDULE_CHECKER_INTERVAL = config.SCHEDULE_CHECKER_INTERVAL
STRIPE_RECONCILIATION_INTERVAL = config.STRIPE_RECONCILIATION_INTERVAL


def parse_schedule_interval(interval: str) -> dict:
    """Parse interval string into crontab parameters.

    Args:
        interval: String like "1m", "5m", "1h", etc.

    Returns:
        Dict with crontab parameters (minute, hour)
    """
    interval = interval.strip().lower()

    # Extract number and unit
    if interval.endswith("m") or interval.endswith("min"):
        # Minutes
        num = int(interval.rstrip("min"))
        if num == 1:
            return {"minute": "*", "hour": "*"}
        else:
            return {"minute": f"*/{num}", "hour": "*"}
    elif interval.endswith("h") or interval.endswith("hour"):
        # Hours
        num = int(interval.rstrip("hour"))
        if num == 1:
            return {"minute": "0", "hour": "*"}
        else:
            return {"minute": "0", "hour": f"*/{num}"}
    else:
        # Default to every minute if parsing fails
        return {"minute": "*", "hour": "*"}


# Parse the schedule interval
schedule_params = parse_schedule_interval(SCHEDULE_CHECKER_INTERVAL)
stripe_reconciliation_schedule_params = parse_schedule_interval(
    STRIPE_RECONCILIATION_INTERVAL
)

# Create Celery app
celery_app = Celery(
    "nowing",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.celery_tasks.document_tasks",
        "app.podcasts.tasks.draft",
        "app.podcasts.tasks.render",
        "app.tasks.celery_tasks.video_presentation_tasks",
        "app.tasks.celery_tasks.connector_tasks",
        "app.tasks.celery_tasks.rss_tasks",
        "app.tasks.celery_tasks.obsidian_tasks",
        "app.tasks.celery_tasks.schedule_checker_task",
        "app.tasks.celery_tasks.social_medirus_ingest",
        "app.tasks.celery_tasks.social_stream_worker",
        "app.tasks.celery_tasks.signal_radar_tasks",
        "app.tasks.celery_tasks.decision_telemetry_task",
        "app.tasks.celery_tasks.document_reindex_tasks",
        "app.tasks.celery_tasks.stale_notification_cleanup_task",
        "app.tasks.celery_tasks.stale_meeting_minutes_cleanup_task",
        "app.tasks.celery_tasks.stripe_reconciliation_task",
        "app.tasks.celery_tasks.refresh_token_cleanup_task",
        "app.tasks.celery_tasks.auto_reload_task",
        "app.tasks.celery_tasks.document_retention_task",
        "app.tasks.celery_tasks.memory_retention_task",
        "app.tasks.celery_tasks.memory_extraction_task",
        "app.tasks.celery_tasks.run_memory_extraction_task",
        "app.tasks.celery_tasks.gateway_tasks",
        "app.tasks.celery_tasks.enrichment_tasks",
        "app.tasks.celery_tasks.schedule_mission_tick",
        "app.tasks.celery_tasks.takeover_sweep_task",
        "app.tasks.phone_waterfall_worker",
        "app.tasks.campaign_tasks",
        "app.etl_pipeline.cache.eviction.task",
        "app.indexing_pipeline.cache.eviction.task",
        "app.automations.tasks.execute_run",
        "app.automations.tasks.notify_run_complete",
        "app.automations.tasks.sequence_tasks",
        "app.automations.triggers.builtin.schedule.selector",
        "app.automations.triggers.builtin.event.selector",
        "app.alerts.engine.tick",
        "app.automations.triggers.builtin.memory_change.selector",
        "app.tasks.celery_tasks.partner_payout_reconciliation_task",
        "app.tasks.lead_scrapers",
        "app.tasks.celery_tasks.broadcast_tasks",
        "app.tasks.celery_tasks.health_probe_task",
        "app.tasks.celery_tasks.health_retention_task",
        "app.tasks.celery_tasks.workspace_health_tasks",
        "app.tasks.celery_tasks.bulk_op_tasks",
        "app.tasks.celery_tasks.voice_tasks",
        "app.tasks.celery_tasks.dns_probe_task",
        "app.tasks.webset_import",
    ],
)

# ── Queue names ──────────────────────────────────────────────
# Default queue  : fast, user-facing tasks (file upload, podcast, reindex, …)
# Connectors queue: slow, long-running indexing tasks (Notion, Gmail, web crawl, …)
CONNECTORS_QUEUE = f"{CELERY_TASK_DEFAULT_QUEUE}.connectors"
LEAD_SCRAPERS_QUEUE = "nowing.lead_scrapers"
# Epic 44.2: campaign run tasks → queue riêng, không chen vào lead_scrapers
# và không dính time_limit=120 của scrape.
CAMPAIGN_QUEUE = f"{CELERY_TASK_DEFAULT_QUEUE}.campaigns"
HEALTH_QUEUE = "nowing.health"

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_default_queue=CELERY_TASK_DEFAULT_QUEUE,
    task_default_exchange=CELERY_TASK_DEFAULT_QUEUE,
    task_default_routing_key=CELERY_TASK_DEFAULT_QUEUE,
    # Task execution settings
    task_track_started=True,
    task_time_limit=28800,  # 8 hour hard limit
    task_soft_time_limit=28200,  # 7 hours 50 minutes soft limit
    # Result backend settings
    result_expires=86400,  # Results expire after 24 hours
    result_extended=True,
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    # Retry settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    # Broker settings
    broker_connection_retry_on_startup=True,
    # Beat scheduler settings
    beat_max_loop_interval=60,  # Check every minute
    # ── Task routing ─────────────────────────────────────────
    # Route slow connector/indexing tasks to a dedicated queue so they
    # never block fast user-facing tasks (file uploads, podcasts, etc.)
    task_routes={
        # Connector indexing tasks → connectors queue
        "index_notion_pages": {"queue": CONNECTORS_QUEUE},
        "index_github_repos": {"queue": CONNECTORS_QUEUE},
        "index_confluence_pages": {"queue": CONNECTORS_QUEUE},
        "index_google_calendar_events": {"queue": CONNECTORS_QUEUE},
        "index_google_gmail_messages": {"queue": CONNECTORS_QUEUE},
        "index_google_drive_files": {"queue": CONNECTORS_QUEUE},
        "index_elasticsearch_documents": {"queue": CONNECTORS_QUEUE},
        "index_bookstack_pages": {"queue": CONNECTORS_QUEUE},
        "index_composio_connector": {"queue": CONNECTORS_QUEUE},
        "index_obsidian_attachment": {"queue": CONNECTORS_QUEUE},
        "index_rss_feeds": {"queue": CONNECTORS_QUEUE},
        "ingest_social_target": {"queue": CONNECTORS_QUEUE},
        # Lead scraper tasks → dedicated lead_scrapers queue (INV-23.1)
        "app.tasks.lead_scrapers.run_platform_scrape_task": {
            "queue": LEAD_SCRAPERS_QUEUE
        },
        "run_platform_scrape_task": {"queue": LEAD_SCRAPERS_QUEUE},
        # Campaign runs (Epic 44.2) → dedicated campaigns queue.
        "launch_campaign_run": {"queue": CAMPAIGN_QUEUE},
        # Epic 44.3 meta-scheduler — cùng queue campaigns.
        "check_campaign_schedules": {"queue": CAMPAIGN_QUEUE},
        # Health probes → dedicated queue so frequent 30s probes do not starve
        # user-facing tasks (Story 25.7).
        "health_probe_infra": {"queue": HEALTH_QUEUE},
        "health_probe_model": {"queue": HEALTH_QUEUE},
        "health_probe_scraper": {"queue": HEALTH_QUEUE},
        "health_probe_connector": {"queue": HEALTH_QUEUE},
        "health_probe_proxy": {"queue": HEALTH_QUEUE},
        "health_probe_research": {"queue": HEALTH_QUEUE},
        "health_probe_messaging": {"queue": HEALTH_QUEUE},
        "health_probe_payment": {"queue": HEALTH_QUEUE},
        "health_probe_storage": {"queue": HEALTH_QUEUE},
        "health_probe_medirus": {"queue": HEALTH_QUEUE},
        "dns_synthetic_probe_periodic": {"queue": HEALTH_QUEUE},
        # Everything else (document processing, podcasts, reindexing,
        # schedule checker, cleanup) stays on the default fast queue.
        "gateway.reconcile_inbox": {"queue": f"{CELERY_TASK_DEFAULT_QUEUE}.gateway"},
        "gateway.health_check": {"queue": f"{CELERY_TASK_DEFAULT_QUEUE}.gateway"},
        "gateway.retention_sweep": {"queue": f"{CELERY_TASK_DEFAULT_QUEUE}.gateway"},
    },
)

# Imported late (after celery_app is built) to keep the automations triggers
# package out of this module's top-level import graph.
from app.automations.triggers.builtin.schedule.source import (  # noqa: E402
    BEAT_SCHEDULE as SCHEDULE_BEAT_SCHEDULE,
)

# Configure Celery Beat schedule
# This uses a meta-scheduler pattern: instead of creating individual Beat schedules
# for each connector, we have ONE schedule that checks the database at the configured interval
# for connectors that need indexing. This provides dynamic scheduling without restarts.
celery_app.conf.beat_schedule = {
    "check-periodic-connector-schedules": {
        "task": "check_periodic_schedules",
        "schedule": crontab(**schedule_params),
        "options": {
            "expires": 30,  # Task expires after 30 seconds if not picked up
        },
    },
    # Check social targets (Facebook groups, Twitter keywords) and trigger
    # Medirus ingest tasks for any that are due.
    "check-social-monitored-targets": {
        "task": "check_social_monitored_targets",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    # Epic 44.3: meta-scheduler — tick lead_campaigns đến hạn (trigger
    # 'scheduled' → launch_campaign_run) + reap run 'running' quá 2h.
    "check-campaign-schedules": {
        "task": "check_campaign_schedules",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    # Consume `stream:social:raw_posts` into `social_posts` + `Lead` records.
    # Each beat enqueues a short-lived consumer task that reads a batch and
    # ACKs messages; actual throughput is bounded by the Celery worker pool.
    "process-social-stream": {
        "task": "process_social_stream",
        "schedule": 30.0,
        "options": {"expires": 25},
    },
    # Consume `stream:telegram:raw_events` for purchase intent via the
    # Aho-Corasick pre-filter (Story 37.1 / AD-115, AC-2/AC-3).
    "process-telegram-intent-stream": {
        "task": "process_telegram_intent_stream",
        "schedule": 30.0,
        "options": {"expires": 25},
    },
    # Every-six-hours high-intent company scan: hiring surges + newly
    # incorporated tax codes -> SignalEvent at intent_score >= 0.75 (AC-1).
    "scan-high-intent-companies": {
        "task": "scan_high_intent_companies_periodic",
        "schedule": crontab(hour="*/6", minute="23"),
        "options": {"expires": 3600},
    },
    # Decision daily-cost alert check (Story 39.7) — fires the deduped
    # AdminHealthAlert even when nobody is viewing the admin dashboard.
    "evaluate-decision-daily-cost-alert": {
        "task": "evaluate_decision_daily_cost_alert",
        "schedule": crontab(minute="*/15"),
        "options": {"expires": 300},
    },
    # Consume `stream:prospect:engagement` for pitch portal speed-to-lead (AI-38.2).
    "consume-prospect-engagement-stream": {
        "task": "consume_prospect_engagement_stream",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    # Synthetic DNS probe for active custom domains (Story 31 / Retro Item 29).
    # Runs every 2 hours to detect missing TXT/CNAME records and alert.
    "dns-synthetic-probe-periodic": {
        "task": "dns_synthetic_probe_periodic",
        "schedule": crontab(minute="15", hour="*/2"),
        "options": {"expires": 1800},
    },
    # Cleanup stale connector indexing notifications every 5 minutes
    # This detects tasks that crashed or timed out without proper cleanup
    # and marks their notifications as failed so users don't see perpetual "syncing"
    "cleanup-stale-indexing-notifications": {
        "task": "cleanup_stale_indexing_notifications",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {
            "expires": 60,  # Task expires after 60 seconds if not picked up
        },
    },
    # Cleanup stale meeting-minutes tasks every 5 minutes.
    # Workers use a Redis heartbeat; missing heartbeats mean the worker died.
    "cleanup-stale-meeting-minutes": {
        "task": "cleanup_stale_meeting_minutes",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {
            "expires": 60,
        },
    },
    # Reconcile Stripe credit purchases that were paid but remained pending
    "reconcile-pending-stripe-credit-purchases": {
        "task": "reconcile_pending_stripe_credit_purchases",
        "schedule": crontab(**stripe_reconciliation_schedule_params),
        "options": {
            "expires": 60,
        },
    },
    # Auto-reconcile VietQR / Napas partner payouts stuck in processing (Story 23.3)
    "reconcile-pending-partner-payouts": {
        "task": "reconcile_pending_partner_payouts",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {
            "expires": 120,
        },
    },
    "gateway-reconcile-inbox": {
        "task": "gateway.reconcile_inbox",
        "schedule": crontab(minute="*"),
        "options": {"expires": 60},
    },
    "expire-broadcast-announcements": {
        "task": "expire_broadcast_announcements",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    "gateway-health-check": {
        "task": "gateway.health_check",
        "schedule": crontab(minute="*/5"),
        "options": {"expires": 120},
    },
    "gateway-retention-sweep": {
        "task": "gateway.retention_sweep",
        "schedule": crontab(hour="3", minute="17"),
        "options": {"expires": 600},
    },
    "apply-document-retention-policies": {
        "task": "apply_document_retention_policies",
        "schedule": crontab(hour="3", minute="0"),
        "options": {"expires": 600},
    },
    "apply-memory-retention-policies": {
        "task": "apply_memory_retention_policies",
        "schedule": crontab(hour="3", minute="15"),
        "options": {"expires": 600},
    },
    "apply-anti-bot-screenshot-retention": {
        "task": "apply_anti_bot_screenshot_retention",
        "schedule": crontab(hour="3", minute="30"),
        "options": {"expires": 600},
    },
    "purge-refresh-tokens": {
        "task": "purge_refresh_tokens",
        "schedule": crontab(hour="3", minute="41"),
        "options": {"expires": 600},
    },
    # Clean up expired bulk ops idempotency keys (Story 29.4 / AD-54)
    "cleanup-bulk-op-idempotency-keys": {
        "task": "cleanup_expired_idempotency_keys",
        "schedule": crontab(hour="3", minute="50"),
        "options": {"expires": 600},
    },
    # Roll up workspace health & adoption daily metrics (Story 29.2 / AD-52)
    "aggregate-workspace-health-daily": {
        "task": "aggregate_workspace_health_daily",
        "schedule": crontab(hour="0", minute="5"),  # Daily at 00:05 UTC
        "options": {"expires": 3600},
    },
    # Prune the ETL parse cache (TTL + size budget) once daily, off-peak.
    "evict-etl-cache": {
        "task": "evict_etl_cache",
        "schedule": crontab(hour="4", minute="0"),
        "options": {"expires": 600},
    },
    # Prune the embedding cache (chunk+embedding sets) once daily, off-peak.
    "evict-embedding-cache": {
        "task": "evict_embedding_cache",
        "schedule": crontab(hour="4", minute="30"),
        "options": {"expires": 600},
    },
    # Fire due automation schedule triggers (Beat entry owned by the schedule
    # trigger; see app.automations.triggers.builtin.schedule.source).
    **SCHEDULE_BEAT_SCHEDULE,
    # Fire due alert rules (saved searches).
    "alert-engine-tick": {
        "task": "alert_engine_tick",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    # Evaluate and dispatch due drip outreach sequences (Story 24.1 / AD-39).
    "evaluate-sequences": {
        "task": "evaluate_sequences",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
    # Fire due scheduled DSH missions (Story 6.10).
    "scheduled-dsh-mission-tick": {
        "task": "schedule_mission_tick",
        "schedule": crontab(
            minute=f"*/{max(1, getattr(config, 'SCHEDULED_DSH_MISSION_TICK_SECONDS', 60) // 60)}"
        ),
        "options": {"expires": 50},
    },
    # Third-Party Health Probes (Story 25.7)
    "health-probe-infra": {
        "task": "health_probe_infra",
        "schedule": 30.0,  # Every 30 seconds
        "options": {"expires": 30},
    },
    "health-probe-model": {
        "task": "health_probe_model",
        "schedule": crontab(minute="*/2"),  # Every 2 minutes
        "options": {"expires": 60},
    },
    "health-probe-scraper": {
        "task": "health_probe_scraper",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-connector": {
        "task": "health_probe_connector",
        "schedule": crontab(minute="*/15"),  # Every 15 minutes
        "options": {"expires": 300},
    },
    "health-probe-proxy": {
        "task": "health_probe_proxy",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-research": {
        "task": "health_probe_research",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-messaging": {
        "task": "health_probe_messaging",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-payment": {
        "task": "health_probe_payment",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-storage": {
        "task": "health_probe_storage",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    "health-probe-medirus": {
        "task": "health_probe_medirus",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
        "options": {"expires": 120},
    },
    # Purge stale admin health history daily (30-day retention by default).
    "cleanup-admin-health-history": {
        "task": "cleanup_admin_health_history",
        "schedule": crontab(hour="2", minute="0"),
        "options": {"expires": 600},
    },
    # Sweep expired human takeover missions every minute (Story 32.1).
    # Transitions waiting_for_human missions past their 15-minute TTL to
    # cancelled/aborted_timeout and releases Redis takeover locks.
    "dsh-sweep-expired-takeovers": {
        "task": "dsh_sweep_expired_takeovers",
        "schedule": crontab(minute="*"),
        "options": {"expires": 50},
    },
}
