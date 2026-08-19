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
    Product,
    SeoStrategy,
    StrategyBrief,
)
from app.schemas.seo import SeoStrategyContent
from app.schemas.tasks import TaskCreate
from app.schemas.workspaces import ApprovalDecision
from app.services.access import require_approval_decider, require_workspace_member
from app.services.strategy import require_product
from app.services.tasks import create_task, transition_task


class SeoStrategyProvider(Protocol):
    name: str

    async def generate(
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> SeoStrategyContent: ...


class SeoProviderUnavailableError(Exception):
    """Raised when no approved SEO strategy provider is configured."""


class UnconfiguredSeoStrategyProvider:
    name = "unconfigured"

    async def generate(
        self,
        product: Product,
        brand_profile: BrandProfile | None,
        marketing_brief: StrategyBrief,
    ) -> SeoStrategyContent:
        raise SeoProviderUnavailableError(
            "SEO strategy generation is unavailable until a real approved provider is configured."
        )


@dataclass(frozen=True)
class SeoGenerationContext:
    """The immutable, workspace-scoped inputs for one local SEO agent execution."""

    product: Product
    brand_profile: BrandProfile | None
    marketing_brief: StrategyBrief


class SeoAgent:
    """Provider-independent SEO agent boundary used by the task-backed workflow."""

    def __init__(self, provider: SeoStrategyProvider) -> None:
        self._provider = provider

    @property
    def provider_name(self) -> str:
        return self._provider.name

    async def execute(self, context: SeoGenerationContext) -> SeoStrategyContent:
        raw_content = await self._provider.generate(
            context.product, context.brand_profile, context.marketing_brief
        )
        return SeoStrategyContent.model_validate(raw_content)


async def generate_seo_strategy(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    agent: SeoAgent,
    actor: AuthenticatedActor,
) -> SeoStrategy:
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
            detail="An approved marketing brief is required before SEO strategy generation",
        )
    brand_profile = await session.scalar(
        select(BrandProfile).where(
            BrandProfile.workspace_id == workspace_id,
            BrandProfile.product_id == product_id,
        )
    )
    task = await create_task(
        session,
        workspace_id,
        TaskCreate(
            task_type="seo.strategy.generate",
            input_payload={"product_id": product_id, "marketing_brief_id": marketing_brief.id},
        ),
        actor,
    )
    await transition_task(session, task, "running", actor)
    try:
        content = await agent.execute(
            SeoGenerationContext(
                product=product,
                brand_profile=brand_profile,
                marketing_brief=marketing_brief,
            )
        )
    except SeoProviderUnavailableError as exc:
        await transition_task(session, task, "failed", actor, error_code="provider_unavailable")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    except ValidationError as exc:
        await transition_task(session, task, "failed", actor, error_code="invalid_provider_output")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="SEO strategy provider returned invalid output",
        ) from exc
    except Exception as exc:
        await transition_task(session, task, "failed", actor, error_code="provider_failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="SEO strategy provider failed",
        ) from exc
    revision = (
        await session.scalar(
            select(SeoStrategy.revision)
            .where(SeoStrategy.product_id == product_id)
            .order_by(SeoStrategy.revision.desc())
        )
    ) or 0
    strategy = SeoStrategy(
        workspace_id=workspace_id,
        product_id=product_id,
        source_strategy_brief_id=marketing_brief.id,
        source_task_id=task.id,
        created_by_user_id=actor.user_id,
        revision=revision + 1,
        input_snapshot={
            "product": {
                "name": product.name,
                "description": product.description,
                "website_url": product.website_url,
                "target_audience": product.target_audience,
            },
            "brand_profile": (
                {
                    "brand_name": brand_profile.brand_name,
                    "positioning": brand_profile.positioning,
                    "voice": brand_profile.voice,
                }
                if brand_profile
                else None
            ),
            "marketing_brief": marketing_brief.content or {},
            "marketing_brief_id": marketing_brief.id,
            "marketing_brief_revision": marketing_brief.revision,
        },
        content=content.model_dump(mode="json"),
        provider_name=agent.provider_name,
    )
    session.add(strategy)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="seo_strategy.generated",
            entity_type="seo_strategy",
            entity_id=strategy.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={
                "product_id": product_id,
                "provider_name": agent.provider_name,
                "revision": strategy.revision,
            },
        )
    )
    await session.commit()
    await session.refresh(strategy)
    await transition_task(
        session,
        task,
        "completed",
        actor,
        output_payload={"seo_strategy_id": strategy.id},
    )
    return strategy


async def get_seo_strategy(
    session: AsyncSession, workspace_id: str, strategy_id: str, actor: AuthenticatedActor
) -> SeoStrategy:
    await require_workspace_member(session, workspace_id, actor)
    strategy = await session.scalar(
        select(SeoStrategy).where(
            SeoStrategy.id == strategy_id, SeoStrategy.workspace_id == workspace_id
        )
    )
    if strategy is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="SEO strategy not found")
    return strategy


async def list_seo_strategies(
    session: AsyncSession, workspace_id: str, product_id: str, actor: AuthenticatedActor
) -> list[SeoStrategy]:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    return list(
        (
            await session.scalars(
                select(SeoStrategy)
                .where(
                    SeoStrategy.workspace_id == workspace_id,
                    SeoStrategy.product_id == product_id,
                )
                .order_by(SeoStrategy.revision.desc())
            )
        ).all()
    )


async def request_seo_strategy_approval(
    session: AsyncSession, workspace_id: str, strategy_id: str, actor: AuthenticatedActor
) -> ApprovalRequest:
    strategy = await get_seo_strategy(session, workspace_id, strategy_id, actor)
    approval = ApprovalRequest(
        workspace_id=workspace_id,
        requested_by_user_id=actor.user_id,
        subject_type="seo_strategy",
        subject_id=strategy.id,
        action="approve_seo_strategy",
    )
    session.add(approval)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="seo_strategy.approval_requested",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"seo_strategy_id": strategy.id},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval


async def decide_seo_strategy_approval(
    session: AsyncSession,
    workspace_id: str,
    strategy_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    await require_approval_decider(session, workspace_id, actor)
    strategy = await get_seo_strategy(session, workspace_id, strategy_id, actor)
    approval = await session.scalar(
        select(ApprovalRequest).where(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.workspace_id == workspace_id,
            ApprovalRequest.subject_type == "seo_strategy",
            ApprovalRequest.subject_id == strategy.id,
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
    strategy.status = payload.decision
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action=f"seo_strategy.{payload.decision}",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"seo_strategy_id": strategy.id, "note": payload.note},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval
