"""REST route for research-thread continuity context (Story 4.6, FR-33).

Exposes ``GET /workspaces/{workspace_id}/research-threads/{thread_id}/context``,
the backend half of ``nowing_continue_research``: it returns a thread's ranked
related memories together with its prior citations, and fails clearly (404) when
the thread does not exist in the workspace — never creating one implicitly.

The memory half reuses the exact recall path of ``memories/search``
(``MemoryHybridSearch`` scoped by ``research_thread_id``) so continuity recall
matches ``nowing_recall`` (AC-3, no divergent ranking). The citations half is
delegated to ``collect_thread_citations`` (AC-1b / AC-4).
"""

from __future__ import annotations

import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.context import AuthContext
from app.db import Permission, ResearchThread, WorkspaceMembership, get_async_session
from app.dependencies.auth import RequirePermission
from app.schemas.memory import MemorySearchHit, ResearchThreadContext
from app.services.memory.search import MemoryHybridSearch
from app.services.memory.thread_citations import collect_thread_citations
from app.tenant_context import set_request_tenant_context
from app.services.memory.vector import (
    VectorValidationError,
    validate_single_embedding_result,
)
from app.users import get_auth_context
from app.utils.document_converters import embed_texts
from app.utils.strict_fields import strict_top_k

router = APIRouter()

# Hoisted to a module-level alias so the annotation inside ``Annotated`` is a
# name, not a call expression in type position (pyright reportInvalidTypeForm).
_ThreadTopK = strict_top_k(
    le=5,
    description="Number of thread-scoped memories to recall.",
)


@router.get(
    "/workspaces/{workspace_id}/research-threads/{thread_id}/context",
    response_model=ResearchThreadContext,
)
async def get_research_thread_context(
    workspace_id: int,
    thread_id: int,
    query: str = Query(
        default="",
        max_length=4000,
        description=(
            "Optional query to rank the thread's memories; empty returns the "
            "most recent (recency-ordered) recall, matching nowing_recall."
        ),
    ),
    top_k: Annotated[_ThreadTopK, Query()] = 5,  # pyright: ignore[reportInvalidTypeForm]  # runtime-built Annotated alias
    session: AsyncSession = Depends(get_async_session),
    auth: AuthContext = Depends(get_auth_context),
    _membership: WorkspaceMembership = Depends(
        RequirePermission(
            Permission.MEMORY_READ.value,
            "You don't have permission to read memory in this workspace",
        )
    ),
) -> ResearchThreadContext:
    # RLS: research_threads read is client/owner-gated. Seed the
    # request's workspace + user scope before the thread select;
    # workspace_id is already validated by the permission dep.
    await set_request_tenant_context(
        session,
        workspace_id=workspace_id,
        user_id=str(auth.user_id),
        client_id=getattr(auth.user, "client_id", None)
        or getattr(auth.pat, "client_id", None),
    )

    # Load by id AND workspace_id so a thread from another workspace is not
    # reachable (AC-4 isolation). No implicit creation on miss (AC-2).
    thread = await session.scalar(
        select(ResearchThread).where(
            ResearchThread.id == thread_id,
            ResearchThread.workspace_id == workspace_id,
        )
    )
    if thread is None:
        raise HTTPException(status_code=404, detail="Research thread not found")

    # RLS: memories below need the thread's real workspace + client
    # scope, not the caller's.
    await set_request_tenant_context(
        session,
        workspace_id=thread.workspace_id,
        client_id=thread.client_id,
        user_id=str(auth.user_id),
    )

    # Same recall path as POST /memories/search (AC-3): embed only a non-empty
    # query; an empty query falls back to recency ordering inside the search.
    query_embedding = None
    if query.strip():
        try:
            embeddings = await asyncio.to_thread(embed_texts, [query])
        except Exception as exc:  # query embedding provider failure → re-raise as VectorValidationError
            raise VectorValidationError("provider_error") from exc
        query_embedding = validate_single_embedding_result(embeddings)

    search = MemoryHybridSearch(session)
    try:
        hits = await search.search(
            workspace_id=workspace_id,
            query=query,
            query_embedding=query_embedding,
            top_k=top_k,
            research_thread_id=thread_id,
            client_id=thread.client_id,
        )
    except VectorValidationError as exc:
        status = 500 if exc.reason == "provider_error" else 422
        raise HTTPException(
            status_code=status,
            detail={
                "code": exc.reason,
                "message": f"embedding validation failed: {exc.reason}",
            },
        ) from exc

    citations = await collect_thread_citations(session, thread)

    return ResearchThreadContext(
        thread_id=thread.id,
        title=thread.title,
        memories=[
            MemorySearchHit.from_memory(
                hit.memory, score=hit.score, similarity=hit.similarity
            )
            for hit in hits
        ],
        citations=citations,
    )
