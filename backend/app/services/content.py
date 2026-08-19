"""Task-backed, provider-independent generation of reviewable product content."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol

from fastapi import HTTPException, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor
from app.core.request_context import get_request_id
from app.models.core import (
    ApprovalRequest,
    AuditEvent,
    BrandProfile,
    ContentBrief,
    ContentDraft,
    ContentRequest,
    Product,
    SeoStrategy,
    StrategyBrief,
)
from app.schemas.content import (
    ContentBriefContent,
    ContentDraftContent,
    ContentRequestCreate,
)
from app.schemas.tasks import TaskCreate
from app.schemas.workspaces import ApprovalDecision
from app.services.access import require_approval_decider, require_workspace_member
from app.services.strategy import require_product
from app.services.tasks import create_task, transition_task


class ContentProvider(Protocol):
    """A provider adapter generates typed briefs and drafts; it never publishes content."""

    name: str

    async def generate_brief(self, context: "ContentGenerationContext") -> ContentBriefContent: ...

    async def generate_draft(
        self, context: "ContentGenerationContext", brief: ContentBriefContent
    ) -> ContentDraftContent: ...


class ContentProviderUnavailableError(Exception):
    """Raised when no approved content provider is configured."""


class ContentSafetyError(ValueError):
    """Raised for output that asserts high-risk facts without an evidence source."""


class UnconfiguredContentProvider:
    name = "unconfigured"

    async def generate_brief(self, context: "ContentGenerationContext") -> ContentBriefContent:
        raise ContentProviderUnavailableError(
            "Content generation is unavailable until a real approved provider is configured."
        )

    async def generate_draft(
        self, context: "ContentGenerationContext", brief: ContentBriefContent
    ) -> ContentDraftContent:
        raise ContentProviderUnavailableError(
            "Content generation is unavailable until a real approved provider is configured."
        )


@dataclass(frozen=True)
class ContentGenerationContext:
    """All scope-bearing inputs for a single isolated Content Agent execution."""

    product: Product
    brand_profile: BrandProfile | None
    marketing_brief: StrategyBrief
    seo_strategy: SeoStrategy
    request: ContentRequest


_UNSUPPORTED_CLAIM_PATTERNS = (
    re.compile(r"\b\d+(?:\.\d+)?\s*%"),
    re.compile(r"\b(?:stud(?:y|ies)|research)\s+(?:show|shows|found|finds)\b", re.IGNORECASE),
    re.compile(r"\b(?:customer|client)s?\s+(?:say|report|love|achieve)\b", re.IGNORECASE),
    re.compile(
        r"\b(?:award-winning|certified|certification|guarantee|market share)\b", re.IGNORECASE
    ),
    re.compile(r"(?:\$|₹|€)\s*\d|\b(?:price|pricing|costs? per month)\b", re.IGNORECASE),
    re.compile(r"\b(?:cure|treat|diagnos(?:e|is)|medical claim)\b", re.IGNORECASE),
)


def _ensure_evidence_limited_draft(draft: ContentDraftContent) -> None:
    """Block obvious unsupported claims when no external evidence source exists in this workflow."""

    draft_text = " ".join(
        [
            draft.title,
            draft.summary,
            draft.body,
            draft.call_to_action or "",
            *(section.content for section in draft.sections),
        ]
    )
    if any(pattern.search(draft_text) for pattern in _UNSUPPORTED_CLAIM_PATTERNS):
        raise ContentSafetyError("Content draft includes an unsupported factual claim")


class ContentAgent:
    """Content orchestration boundary with declared reusable brief and draft skills."""

    identifier = "content-agent"
    supported_task_types = ("content.generate",)
    required_skills = ("content-brief-generation", "content-draft-generation")

    def __init__(self, provider: ContentProvider) -> None:
        self._provider = provider

    @property
    def provider_name(self) -> str:
        return self._provider.name

    async def execute(
        self, context: ContentGenerationContext
    ) -> tuple[ContentBriefContent, ContentDraftContent]:
        brief = ContentBriefContent.model_validate(await self._provider.generate_brief(context))
        draft = ContentDraftContent.model_validate(
            await self._provider.generate_draft(context, brief)
        )
        _ensure_evidence_limited_draft(draft)
        return brief, draft


async def _assemble_context(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    payload: ContentRequestCreate,
    actor: AuthenticatedActor,
) -> ContentGenerationContext:
    await require_workspace_member(session, workspace_id, actor)
    product = await require_product(session, workspace_id, product_id)
    marketing_brief = await session.scalar(
        select(StrategyBrief)
        .where(
            StrategyBrief.workspace_id == workspace_id,
            StrategyBrief.product_id == product_id,
            StrategyBrief.status == "approved",
        )
        .order_by(StrategyBrief.revision.desc())
    )
    if marketing_brief is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An approved marketing brief is required before content generation",
        )
    seo_strategy = await session.scalar(
        select(SeoStrategy)
        .where(
            SeoStrategy.workspace_id == workspace_id,
            SeoStrategy.product_id == product_id,
            SeoStrategy.status == "approved",
        )
        .order_by(SeoStrategy.revision.desc())
    )
    if seo_strategy is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An approved SEO strategy is required before content generation",
        )
    brand_profile = await session.scalar(
        select(BrandProfile).where(
            BrandProfile.workspace_id == workspace_id,
            BrandProfile.product_id == product_id,
        )
    )
    content_request = ContentRequest(
        workspace_id=workspace_id,
        product_id=product_id,
        requested_by_user_id=actor.user_id,
        source_strategy_brief_id=marketing_brief.id,
        source_seo_strategy_id=seo_strategy.id,
        **payload.model_dump(),
    )
    session.add(content_request)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="content.generation_requested",
            entity_type="content_request",
            entity_id=content_request.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"product_id": product_id, "content_type": content_request.content_type},
        )
    )
    return ContentGenerationContext(
        product=product,
        brand_profile=brand_profile,
        marketing_brief=marketing_brief,
        seo_strategy=seo_strategy,
        request=content_request,
    )


async def generate_content(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    payload: ContentRequestCreate,
    agent: ContentAgent,
    actor: AuthenticatedActor,
) -> tuple[ContentRequest, ContentBrief, ContentDraft]:
    context = await _assemble_context(session, workspace_id, product_id, payload, actor)
    request = context.request
    request.status = "generating"
    task = await create_task(
        session,
        workspace_id,
        TaskCreate(
            task_type="content.generate",
            input_payload={
                "product_id": product_id,
                "content_request_id": request.id,
                "marketing_brief_id": context.marketing_brief.id,
                "seo_strategy_id": context.seo_strategy.id,
            },
        ),
        actor,
    )
    await transition_task(session, task, "running", actor)
    try:
        brief_content, draft_content = await agent.execute(context)
    except ContentProviderUnavailableError as exc:
        request.status = "failed"
        await transition_task(session, task, "failed", actor, error_code="provider_unavailable")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    except ValidationError as exc:
        request.status = "failed"
        await transition_task(session, task, "failed", actor, error_code="invalid_provider_output")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Content provider returned invalid output",
        ) from exc
    except ContentSafetyError as exc:
        request.status = "failed"
        await transition_task(session, task, "failed", actor, error_code="unsafe_provider_output")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Content provider returned unsafe output",
        ) from exc
    except Exception as exc:
        request.status = "failed"
        await transition_task(session, task, "failed", actor, error_code="provider_failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail="Content provider failed"
        ) from exc

    brief = ContentBrief(
        workspace_id=workspace_id,
        product_id=product_id,
        content_request_id=request.id,
        source_strategy_brief_id=context.marketing_brief.id,
        source_seo_strategy_id=context.seo_strategy.id,
        source_task_id=task.id,
        content=brief_content.model_dump(mode="json"),
        provider_name=agent.provider_name,
    )
    session.add(brief)
    await session.flush()
    revision = (
        await session.scalar(
            select(ContentDraft.revision)
            .where(ContentDraft.product_id == product_id)
            .order_by(ContentDraft.revision.desc())
        )
    ) or 0
    draft = ContentDraft(
        workspace_id=workspace_id,
        product_id=product_id,
        content_request_id=request.id,
        content_brief_id=brief.id,
        source_strategy_brief_id=context.marketing_brief.id,
        source_seo_strategy_id=context.seo_strategy.id,
        source_task_id=task.id,
        created_by_user_id=actor.user_id,
        revision=revision + 1,
        title=draft_content.title,
        summary=draft_content.summary,
        body=draft_content.body,
        sections=[section.model_dump(mode="json") for section in draft_content.sections],
        call_to_action=draft_content.call_to_action,
        metadata_json=draft_content.metadata.model_dump(mode="json"),
        provider_name=agent.provider_name,
    )
    request.status = "review"
    session.add(draft)
    await session.flush()
    session.add_all(
        [
            AuditEvent(
                workspace_id=workspace_id,
                action="content_brief.generated",
                entity_type="content_brief",
                entity_id=brief.id,
                actor_type="user",
                actor_id=actor.user_id,
                request_id=get_request_id(),
                metadata_json={"product_id": product_id, "content_request_id": request.id},
            ),
            AuditEvent(
                workspace_id=workspace_id,
                action="content_draft.generated",
                entity_type="content_draft",
                entity_id=draft.id,
                actor_type="user",
                actor_id=actor.user_id,
                request_id=get_request_id(),
                metadata_json={"product_id": product_id, "content_brief_id": brief.id},
            ),
            AuditEvent(
                workspace_id=workspace_id,
                action="content_artifact.persisted",
                entity_type="content_draft",
                entity_id=draft.id,
                actor_type="user",
                actor_id=actor.user_id,
                request_id=get_request_id(),
                metadata_json={"revision": draft.revision, "content_request_id": request.id},
            ),
        ]
    )
    await session.commit()
    await session.refresh(request)
    await session.refresh(brief)
    await session.refresh(draft)
    await transition_task(
        session,
        task,
        "completed",
        actor,
        output_payload={"content_brief_id": brief.id, "content_draft_id": draft.id},
    )
    return request, brief, draft


async def _require_draft(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    draft_id: str,
    actor: AuthenticatedActor,
) -> ContentDraft:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    draft = await session.scalar(
        select(ContentDraft).where(
            ContentDraft.id == draft_id,
            ContentDraft.workspace_id == workspace_id,
            ContentDraft.product_id == product_id,
        )
    )
    if draft is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content draft not found")
    return draft


async def get_content_draft(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    draft_id: str,
    actor: AuthenticatedActor,
) -> ContentDraft:
    return await _require_draft(session, workspace_id, product_id, draft_id, actor)


async def list_content_drafts(
    session: AsyncSession, workspace_id: str, product_id: str, actor: AuthenticatedActor
) -> list[ContentDraft]:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    return list(
        (
            await session.scalars(
                select(ContentDraft)
                .where(
                    ContentDraft.workspace_id == workspace_id,
                    ContentDraft.product_id == product_id,
                )
                .order_by(ContentDraft.revision.desc())
            )
        ).all()
    )


async def list_content_briefs(
    session: AsyncSession, workspace_id: str, product_id: str, actor: AuthenticatedActor
) -> list[ContentBrief]:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    return list(
        (
            await session.scalars(
                select(ContentBrief)
                .where(
                    ContentBrief.workspace_id == workspace_id,
                    ContentBrief.product_id == product_id,
                )
                .order_by(ContentBrief.created_at.desc())
            )
        ).all()
    )


async def request_content_approval(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    draft_id: str,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    draft = await _require_draft(session, workspace_id, product_id, draft_id, actor)
    approval = ApprovalRequest(
        workspace_id=workspace_id,
        requested_by_user_id=actor.user_id,
        subject_type="content_draft",
        subject_id=draft.id,
        action="approve_content_draft",
    )
    session.add(approval)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="content.approval_requested",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"product_id": product_id, "content_draft_id": draft.id},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval


async def decide_content_approval(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    draft_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    await require_approval_decider(session, workspace_id, actor)
    draft = await _require_draft(session, workspace_id, product_id, draft_id, actor)
    approval = await session.scalar(
        select(ApprovalRequest).where(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.workspace_id == workspace_id,
            ApprovalRequest.subject_type == "content_draft",
            ApprovalRequest.subject_id == draft.id,
        )
    )
    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found"
        )
    if approval.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Approval request has already been decided",
        )
    if approval.requested_by_user_id == actor.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="An approval requester cannot decide their own request",
        )
    approval.status = payload.decision
    approval.decided_at = datetime.now(UTC)
    draft.status = payload.decision
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action=f"content.{payload.decision}",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={
                "product_id": product_id,
                "content_draft_id": draft.id,
                "note": payload.note,
            },
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval
