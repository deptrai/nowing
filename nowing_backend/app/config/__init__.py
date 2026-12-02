"""Application configuration package."""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Get the base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load the base environment first, then apply local overrides.
# `override=True` on `.env.local` is intentional: this file is meant to be
# git-ignored and per-machine, so its values must win over the shared `.env`.
# We avoid re-loading the base file with override=True, and we do not call
# `load_dotenv` without a path so it cannot leak unrelated `.env` files.
env_file = BASE_DIR / ".env"
load_dotenv(env_file, override=False)

local_env_file = BASE_DIR / ".env.local"
if local_env_file.exists():
    load_dotenv(local_env_file, override=True)

os.environ.setdefault("OR_APP_NAME", "Nowing")
os.environ.setdefault("OR_SITE_URL", "https://nowing.com")

logger = logging.getLogger(__name__)

# Startup helpers are still accessed directly from the package namespace.
from app.config._helpers import (  # noqa: E402
    initialize_image_gen_router,
    initialize_llm_router,
    initialize_openrouter_integration,
    initialize_pricing_registration,
    load_global_llm_configs,
    load_openrouter_integration_settings,
    materialize_global_configs,
    refresh_global_model_catalog,
)

# Domain modules populate this package namespace before we build Config.
# Import order matters: later modules may override earlier ones for legacy
# constants defined in more than one place (e.g. ``FILE_STORAGE_LOCAL_PATH``
# is canonical in ``web_builder``).
from app.config.agents import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.auth import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.billing import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.celery import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.chainlens import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.connectors import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.core import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.database import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.decision import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.dsh import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.e2e import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.entities import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.etl import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.events import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.gateway import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.hermes import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.llm import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.media import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.memory import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.oauth import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.quota import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.research import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.scraper import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.storage import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.urls import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.voice import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim
from app.config.web_builder import *  # noqa: E402, F403  # pi-lens-ignore: ast-grep:no-star-imports -- namespace shim


class Config:
    """Backward-compatible config namespace."""

    DEPLOYMENT_MODE: str

    def __getattr__(self, name: str):
        """Resolve attribute from the package namespace."""
        try:
            return getattr(sys.modules[__name__], name)
        except AttributeError:
            raise AttributeError(f"Config has no attribute {name!r}") from None

    @classmethod
    def is_self_hosted(cls) -> bool:
        """Check if running in self-hosted mode."""
        return cls.DEPLOYMENT_MODE == "self-hosted"

    @classmethod
    def is_cloud(cls) -> bool:
        """Check if running in cloud mode."""
        return cls.DEPLOYMENT_MODE == "cloud"

    @classmethod
    def get_settings(cls):
        """Get all settings as a dictionary."""
        module = sys.modules[__name__]
        return {
            key: value
            for key, value in module.__dict__.items()
            if not key.startswith("_") and not callable(value)
        }


# Build the class namespace so ``Config.REDIS_URL`` works the same as
# ``config.REDIS_URL``.  This keeps module-level constants as the source of
# truth while preserving the original class-based API.
_module = sys.modules[__name__]
for _name in list(_module.__dict__.keys()):
    _value = _module.__dict__[_name]
    if (
        not _name.startswith("_")
        and not callable(_value)
        and _name
        not in {"Config", "config", "logger", "os", "sys", "Path", "load_dotenv"}
    ):
        setattr(Config, _name, _value)

# Create a config instance
config = Config()

HOSTING_BASE_DOMAIN = config.HOSTING_BASE_DOMAIN
CNAME_INGRESS_HOST = config.CNAME_INGRESS_HOST
FILE_STORAGE_LOCAL_PATH = config.FILE_STORAGE_LOCAL_PATH
WEB_BUILDER_TXT_VERIFY_LABEL = config.WEB_BUILDER_TXT_VERIFY_LABEL
WEB_BUILDER_TXT_VERIFY_PREFIX = config.WEB_BUILDER_TXT_VERIFY_PREFIX
LIVEKIT_URL = config.LIVEKIT_URL
LIVEKIT_API_KEY = config.LIVEKIT_API_KEY
LIVEKIT_API_SECRET = config.LIVEKIT_API_SECRET
SIP_OUTBOUND_GATEWAY_HOST = config.SIP_OUTBOUND_GATEWAY_HOST
SIP_OUTBOUND_GATEWAY_PORT = config.SIP_OUTBOUND_GATEWAY_PORT
SIP_GATEWAY_SIP_URI = config.SIP_GATEWAY_SIP_URI
SIP_DEFAULT_TRUNK_ID = config.SIP_DEFAULT_TRUNK_ID
SIP_ROOM_PREFIX = config.SIP_ROOM_PREFIX
SIP_CALL_MAX_DURATION_SECONDS = config.SIP_CALL_MAX_DURATION_SECONDS
SIP_RINGING_TIMEOUT_SECONDS = config.SIP_RINGING_TIMEOUT_SECONDS
SEQUENCER_VOICE_ENABLED = config.SEQUENCER_VOICE_ENABLED
VOICE_WORKER_PROCESSES = config.VOICE_WORKER_PROCESSES
VOICE_MAX_CALLS_PER_WORKER = config.VOICE_MAX_CALLS_PER_WORKER
VOICE_VAD_MIN_SILENCE_MS = config.VOICE_VAD_MIN_SILENCE_MS
VOICE_VAD_SPEECH_THRESHOLD = config.VOICE_VAD_SPEECH_THRESHOLD
VOICE_FILLER_DIR = config.VOICE_FILLER_DIR
VOICE_LLM_PROVIDER = config.VOICE_LLM_PROVIDER
VOICE_STT_PROVIDER = config.VOICE_STT_PROVIDER
VOICE_TTS_PROVIDER = config.VOICE_TTS_PROVIDER
DEEPGRAM_API_KEY = config.DEEPGRAM_API_KEY
ANTHROPIC_API_KEY = config.ANTHROPIC_API_KEY
OPENAI_API_KEY = config.OPENAI_API_KEY
SIP_OUTBOUND_GATEWAY_PORT = config.SIP_OUTBOUND_GATEWAY_PORT
SIP_GATEWAY_SIP_URI = config.SIP_GATEWAY_SIP_URI
VOICE_BARGE_IN_BACKCHANNEL_WORDS = config.VOICE_BARGE_IN_BACKCHANNEL_WORDS
VOICE_BARGE_IN_DUCKING_DB = config.VOICE_BARGE_IN_DUCKING_DB
VOICE_BARGE_IN_DUCKING_RAMP_MS = config.VOICE_BARGE_IN_DUCKING_RAMP_MS
VOICE_BARGE_IN_ECHO_LOCKOUT_MS = config.VOICE_BARGE_IN_ECHO_LOCKOUT_MS
VOICE_BARGE_IN_INTERRUPT_DEADLINE_MS = config.VOICE_BARGE_IN_INTERRUPT_DEADLINE_MS
VOICE_BARGE_IN_KWS_TIMEOUT_MS = config.VOICE_BARGE_IN_KWS_TIMEOUT_MS
VOICE_BARGE_IN_SILENCE_PACKET_MS = config.VOICE_BARGE_IN_SILENCE_PACKET_MS
VOICE_BARGE_IN_SPEECH_PROB_THRESHOLD = config.VOICE_BARGE_IN_SPEECH_PROB_THRESHOLD

__all__ = [
    "BASE_DIR",
    "CNAME_INGRESS_HOST",
    "FILE_STORAGE_LOCAL_PATH",
    "HOSTING_BASE_DOMAIN",
    "LIVEKIT_API_KEY",
    "LIVEKIT_API_SECRET",
    "LIVEKIT_URL",
    "SIP_GATEWAY_SIP_URI",
    "SIP_OUTBOUND_GATEWAY_HOST",
    "SIP_OUTBOUND_GATEWAY_PORT",
    "VOICE_BARGE_IN_BACKCHANNEL_WORDS",
    "VOICE_BARGE_IN_DUCKING_DB",
    "VOICE_BARGE_IN_DUCKING_RAMP_MS",
    "VOICE_BARGE_IN_ECHO_LOCKOUT_MS",
    "VOICE_BARGE_IN_INTERRUPT_DEADLINE_MS",
    "VOICE_BARGE_IN_KWS_TIMEOUT_MS",
    "VOICE_BARGE_IN_SILENCE_PACKET_MS",
    "VOICE_BARGE_IN_SPEECH_PROB_THRESHOLD",
    "WEB_BUILDER_TXT_VERIFY_LABEL",
    "WEB_BUILDER_TXT_VERIFY_PREFIX",
    "Config",
    "config",
    "initialize_image_gen_router",
    "initialize_llm_router",
    "initialize_openrouter_integration",
    "initialize_pricing_registration",
    "load_global_llm_configs",
    "load_openrouter_integration_settings",
    "materialize_global_configs",
    "refresh_global_model_catalog",
]
