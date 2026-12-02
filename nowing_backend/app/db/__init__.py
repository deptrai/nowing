"""Database public API.

This package is the canonical source for ``Base``, ``BaseModel``,
``TimestampMixin``, session helpers, and all SQLAlchemy ORM models.

For backwards compatibility, ``from app.db import X`` continues to work, where
``X`` is any public class previously exported from ``app/db.py``.
"""

from __future__ import annotations

from fastapi import Depends
from fastapi_users.db import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import config
from app.db.base import (
    DATABASE_URL,
    Base,
    BaseModel,
    TimestampMixin,
    async_session_maker,
    create_db_and_tables,
    engine,
    get_async_session,
    setup_indexes,
    shielded_async_session,
)

# Enums and shared constants
from app.db.enums import (
    DEFAULT_ROLE_PERMISSIONS,
    INCENTIVE_TASKS_CONFIG,
    NATIVE_TO_LEGACY_DOCTYPE,
    CampaignRunStatus,
    CampaignSource,
    CampaignStatus,
    CampaignTrigger,
    ChatVisibility,
    ConnectionScope,
    CreditPurchaseStatus,
    DocumentRetentionAction,
    DocumentStatus,
    DocumentType,
    DshMissionStatus,
    ExternalChatAccountMode,
    ExternalChatBindingState,
    ExternalChatEventKind,
    ExternalChatEventStatus,
    ExternalChatHealthStatus,
    ExternalChatPeerKind,
    ExternalChatPlatform,
    InboundEmailEventStatus,
    IncentiveTaskType,
    LogLevel,
    LogStatus,
    MeetingMinutesStatus,
    MemoryRelationType,
    MemorySourceType,
    MemoryType,
    ModelSource,
    NewChatMessageRole,
    PagePurchaseStatus,
    Permission,
    PromptMode,
    SearchSourceConnectorType,
    VideoPresentationStatus,
    _enum_values,
)

# User database helper (conditional on AUTH_TYPE)
if config.AUTH_TYPE == "GOOGLE":

    async def get_user_db(session: AsyncSession = Depends(get_async_session)):
        yield SQLAlchemyUserDatabase(session, User, OAuthAccount)

else:

    async def get_user_db(session: AsyncSession = Depends(get_async_session)):
        yield SQLAlchemyUserDatabase(session, User)


# Permissions helpers
from app.db.permissions import (
    get_default_roles_config,
    has_all_permissions,
    has_any_permission,
    has_permission,
)

# Domain models (re-exported for backwards compatibility)
from app.models.billing import (
    AffiliatePartner,
    AuditEvent,
    BillingEvent,
    CreditPurchase,
    CreditTransaction,
    PagePurchase,
    PartnerCommission,
    PartnerPayout,
    PartnerReferral,
    PricingPlan,
    PromoCode,
    PromoCodeRedemption,
    TokenUsage,
    UserIncentiveTask,
)
from app.models.bulk_ops import (
    BulkAction,
    BulkOpError,
    BulkOpJob,
    BulkOpJobStatus,
    IdempotencyKey,
)
from app.models.campaigns import (
    CampaignLead,
    CampaignRun,
    LeadCampaign,
)
from app.models.chat import (
    ChatComment,
    ChatCommentMention,
    ChatSessionState,
    DmTopupTransaction,
    ExternalChatAccount,
    ExternalChatBinding,
    ExternalChatEntitlement,
    ExternalChatInboundEvent,
    InboundEmailEvent,
    NewChatMessage,
    NewChatThread,
    PublicChatSnapshot,
)
from app.models.connectors import Connection, Log, SearchSourceConnector
from app.models.documents import (
    ChainLensChunk,
    Chunk,
    Document,
    DocumentRevision,
    DocumentVersion,
    Folder,
    FolderRevision,
)
from app.models.leads import (
    ChainLensIngestJob,
    CompanyDecisionMaker,
    CrmConnection,
    CrmSyncLog,
    DshMission,
    EnrichmentRequest,
    ExportJob,
    Lead,
    LeadActivityLog,
    LeadAssignment,
    LeadPipelineStage,
    LeadScore,
    LinkedinCompany,
    LinkedinJob,
    MedirusProxyBinding,
    OutboundMessage,
    OutcomeEvent,
    PhoneWaterfallLog,
    Sequence,
    SequenceEnrollment,
    SequenceEvent,
    SequenceRun,
    SequenceStep,
    SignalEvent,
    SignalSubscription,
    SocialMonitoredTarget,
    SocialPost,
    TelegramCheckpointMessage,
    VerifiedContact,
    ZaloConnection,
    ZaloMessageLog,
)
from app.models.memory import (
    AgentActionLog,
    AgentConfig,
    AgentPermissionRule,
    ImageGeneration,
    Memory,
    MemoryRelation,
    MemoryVersion,
    Model,
    Prompt,
)
from app.models.memory_review_queue import MemoryReviewQueue
from app.models.memory_source_legal_tier import MemorySourceLegalTier
from app.models.presentations import (
    MeetingMinutes,
    Report,
    SlidePresentation,
    VideoPresentation,
)
from app.models.projects import (
    Project,
    ProjectPinnedDocument,
    ProjectSkill,
    WorkspaceSkill,
)
from app.models.scraper import (
    AntiBotEscalation,
    Run,
    ScraperPlatformAccount,
    ScraperRule,
    ToolOutputSpill,
)

# Users / RBAC (conditional OAuthAccount + User)
if config.AUTH_TYPE == "GOOGLE":
    from app.models.users import (
        OAuthAccount,
        PersonalAccessToken,
        RefreshToken,
        User,
        WorkspaceInvite,
        WorkspaceMembership,
        WorkspaceRole,
    )
else:
    from app.models.users import (
        PersonalAccessToken,
        RefreshToken,
        User,
        WorkspaceInvite,
        WorkspaceMembership,
        WorkspaceRole,
    )
# External persistence models (registered directly to Base.metadata without
# passing through app.models to avoid circular imports).
from app.alerts.persistence.models import AlertRule, AlertSnapshot, AlertSubscription
from app.automations.persistence import (
    Automation,
    AutomationRun,
    AutomationTrigger,
    Playbook,
)
from app.etl_pipeline.cache.persistence.models import CachedParse
from app.file_storage.persistence import DocumentFile
from app.indexing_pipeline.cache.persistence.models import CachedEmbeddingSet
from app.models.browser_operator_audit import BrowserOperatorAuditEvent
from app.models.webset_campaign import WebsetCampaign
from app.models.workspace_health import WorkspaceHealthDaily
from app.models.workspace_sip import WorkspaceSipTrunk
from app.models.workspaces import (
    BroadcastAnnouncement,
    GlobalDncRecord,
    ResearchThread,
    SubscriptionChange,
    VerticalClient,
    Workspace,
    WorkspaceApp,
    WorkspaceDncRecord,
    WorkspaceLimit,
    WorkspaceMcpToolSetting,
    WorkspaceTable,
)
from app.notifications.persistence import Notification
from app.podcasts.persistence import Podcast, PodcastStatus
from app.proprietary.platforms.spatial_planning.models import SpatialPlanningZone

__all__ = [
    "DATABASE_URL",
    # enums
    "DEFAULT_ROLE_PERMISSIONS",
    "INCENTIVE_TASKS_CONFIG",
    "NATIVE_TO_LEGACY_DOCTYPE",
    "AffiliatePartner",
    "AgentActionLog",
    "AgentConfig",
    "AgentPermissionRule",
    "AlertRule",
    "AlertSnapshot",
    "AlertSubscription",
    "AntiBotEscalation",
    "AuditEvent",
    "Automation",
    "AutomationRun",
    "AutomationTrigger",
    # base
    "Base",
    "BaseModel",
    "BillingEvent",
    "BroadcastAnnouncement",
    "BrowserOperatorAuditEvent",
    "BulkAction",
    "BulkOpError",
    "BulkOpJob",
    "BulkOpJobStatus",
    "CachedEmbeddingSet",
    "CachedParse",
    "CampaignLead",
    "CampaignRun",
    "CampaignRunStatus",
    "CampaignSource",
    "CampaignStatus",
    "CampaignTrigger",
    "ChainLensChunk",
    "ChainLensIngestJob",
    "ChatComment",
    "ChatCommentMention",
    "ChatSessionState",
    "ChatVisibility",
    "Chunk",
    "CompanyDecisionMaker",
    "Connection",
    "ConnectionScope",
    "CreditPurchase",
    "CreditPurchaseStatus",
    "CreditTransaction",
    "CrmConnection",
    "CrmSyncLog",
    "DmTopupTransaction",
    "Document",
    "DocumentFile",
    "DocumentRetentionAction",
    "DocumentRevision",
    "DocumentStatus",
    "DocumentType",
    "DocumentVersion",
    "DshMission",
    "DshMissionStatus",
    "EnrichmentRequest",
    "ExportJob",
    "ExternalChatAccount",
    "ExternalChatAccountMode",
    "ExternalChatBinding",
    "ExternalChatBindingState",
    "ExternalChatEntitlement",
    "ExternalChatEventKind",
    "ExternalChatEventStatus",
    "ExternalChatHealthStatus",
    "ExternalChatInboundEvent",
    "ExternalChatPeerKind",
    "ExternalChatPlatform",
    "Folder",
    "FolderRevision",
    "GlobalDncRecord",
    "IdempotencyKey",
    "ImageGeneration",
    "InboundEmailEvent",
    "InboundEmailEventStatus",
    "IncentiveTaskType",
    "Lead",
    "LeadActivityLog",
    "LeadAssignment",
    "LeadCampaign",
    "LeadPipelineStage",
    "LeadScore",
    "LinkedinCompany",
    "LinkedinJob",
    "Log",
    "LogLevel",
    "LogStatus",
    "MedirusProxyBinding",
    "MeetingMinutes",
    "MeetingMinutesStatus",
    "Memory",
    "MemoryRelation",
    "MemoryRelationType",
    "MemoryReviewQueue",
    "MemorySourceLegalTier",
    "MemorySourceType",
    "MemoryType",
    "MemoryVersion",
    "Model",
    "ModelSource",
    "NewChatMessage",
    "NewChatMessageRole",
    "NewChatThread",
    "Notification",
    "OAuthAccount",
    "OutboundMessage",
    "OutcomeEvent",
    "PagePurchase",
    "PagePurchaseStatus",
    "PartnerCommission",
    "PartnerPayout",
    "PartnerReferral",
    "Permission",
    "PersonalAccessToken",
    "PhoneWaterfallLog",
    "Playbook",
    "Podcast",
    "PodcastStatus",
    "PricingPlan",
    "Project",
    "ProjectPinnedDocument",
    "ProjectSkill",
    "PromoCode",
    "PromoCodeRedemption",
    "Prompt",
    "PromptMode",
    "PublicChatSnapshot",
    "RefreshToken",
    "Report",
    "ResearchThread",
    "Run",
    "ScraperPlatformAccount",
    "ScraperRule",
    "SearchSourceConnector",
    "SearchSourceConnectorType",
    "Sequence",
    "SequenceEnrollment",
    "SequenceEvent",
    "SequenceRun",
    "SequenceStep",
    "SignalEvent",
    "SignalSubscription",
    "SlidePresentation",
    "SocialMonitoredTarget",
    "SocialPost",
    "SpatialPlanningZone",
    "SubscriptionChange",
    "TelegramCheckpointMessage",
    "TimestampMixin",
    "TokenUsage",
    "ToolOutputSpill",
    "User",
    "UserIncentiveTask",
    "VerifiedContact",
    "VerticalClient",
    "VideoPresentation",
    "VideoPresentationStatus",
    "WebsetCampaign",
    "Workspace",
    "WorkspaceApp",
    "WorkspaceDncRecord",
    "WorkspaceHealthDaily",
    "WorkspaceInvite",
    "WorkspaceLimit",
    "WorkspaceMcpToolSetting",
    "WorkspaceMembership",
    "WorkspaceRole",
    "WorkspaceSipTrunk",
    "WorkspaceSkill",
    "WorkspaceTable",
    "ZaloConnection",
    "ZaloMessageLog",
    "_enum_values",
    "async_session_maker",
    "create_db_and_tables",
    "engine",
    "get_async_session",
    "get_default_roles_config",
    "has_all_permissions",
    "has_any_permission",
    "has_permission",
    "setup_indexes",
    "shielded_async_session",
]
