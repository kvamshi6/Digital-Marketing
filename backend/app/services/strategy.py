from datetime import UTC, datetime
from typing import Protocol

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor
from app.core.request_context import get_request_id
from app.models.core import ApprovalRequest, AuditEvent, BrandProfile, Product, StrategyBrief
from app.schemas.tasks import TaskCreate
from app.schemas.workspaces import ApprovalDecision, StrategyBriefContent
from app.services.access import require_approval_decider, require_workspace_member
from app.services.tasks import create_task, transition_task


class StrategyProvider(Protocol):
    """A real provider adapter validates and returns a typed strategy draft."""

    name: str

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent: ...


class ProviderUnavailableError(Exception):
    """Raised when no real, configured strategy provider can serve a request."""


class UnconfiguredStrategyProvider:
    name = "unconfigured"

    async def generate(
        self, product: Product, brand_profile: BrandProfile | None
    ) -> StrategyBriefContent:
        raise ProviderUnavailableError(
            "Strategy generation is unavailable until a real approved provider is configured."
        )


async def require_product(
    session: AsyncSession, workspace_id: str, product_id: str
) -> Product:
    statement = select(Product).where(
        Product.id == product_id,
        Product.workspace_id == workspace_id,
    )
    product = await session.scalar(statement)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


async def get_product_brand_profile(
    session: AsyncSession, workspace_id: str, product_id: str
) -> BrandProfile | None:
    return await session.scalar(
        select(BrandProfile).where(
            BrandProfile.workspace_id == workspace_id,
            BrandProfile.product_id == product_id,
        )
    )


async def generate_strategy_brief(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    provider: StrategyProvider,
    actor: AuthenticatedActor,
) -> StrategyBrief:
    await require_workspace_member(session, workspace_id, actor)
    product = await require_product(session, workspace_id, product_id)
    brand_profile = await get_product_brand_profile(session, workspace_id, product.id)
    task = await create_task(
        session,
        workspace_id,
        TaskCreate(
            task_type="strategy.generate",
            input_payload={
                "product_id": product.id,
                "brand_profile_id": brand_profile.id if brand_profile else None,
            },
        ),
        actor,
    )
    await transition_task(session, task, "running", actor)
    try:
        content = await provider.generate(product, brand_profile)
    except ProviderUnavailableError as exc:
        await transition_task(session, task, "failed", actor, error_code="provider_unavailable")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    brief = StrategyBrief(
        workspace_id=workspace_id,
        product_id=product.id,
        input_snapshot={
            "name": product.name,
            "description": product.description,
            "website_url": product.website_url,
            "target_audience": product.target_audience,
            "brand_profile": (
                {
                    "brand_name": brand_profile.brand_name,
                    "positioning": brand_profile.positioning,
                    "voice": brand_profile.voice,
                }
                if brand_profile
                else None
            ),
        },
        content=content.model_dump(mode="json"),
        provider_name=provider.name,
    )
    session.add(brief)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="strategy_brief.generated",
            entity_type="strategy_brief",
            entity_id=brief.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"product_id": product.id, "provider_name": provider.name},
        )
    )
    await session.commit()
    await session.refresh(brief)
    await transition_task(
        session,
        task,
        "completed",
        actor,
        output_payload={"strategy_brief_id": brief.id},
    )
    return brief


async def require_strategy_brief(
    session: AsyncSession, workspace_id: str, brief_id: str
) -> StrategyBrief:
    statement = select(StrategyBrief).where(
        StrategyBrief.id == brief_id,
        StrategyBrief.workspace_id == workspace_id,
    )
    brief = await session.scalar(statement)
    if brief is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Strategy brief not found",
        )
    return brief


async def request_strategy_approval(
    session: AsyncSession, workspace_id: str, brief_id: str, actor: AuthenticatedActor
) -> ApprovalRequest:
    await require_workspace_member(session, workspace_id, actor)
    await require_strategy_brief(session, workspace_id, brief_id)
    approval = ApprovalRequest(
        workspace_id=workspace_id,
        requested_by_user_id=actor.user_id,
        subject_type="strategy_brief",
        subject_id=brief_id,
        action="approve_strategy_brief",
    )
    session.add(approval)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="approval.requested",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"subject_type": approval.subject_type, "subject_id": brief_id},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval


async def decide_strategy_approval(
    session: AsyncSession,
    workspace_id: str,
    brief_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    await require_approval_decider(session, workspace_id, actor)
    brief = await require_strategy_brief(session, workspace_id, brief_id)
    statement = select(ApprovalRequest).where(
        ApprovalRequest.id == approval_id,
        ApprovalRequest.workspace_id == workspace_id,
        ApprovalRequest.subject_type == "strategy_brief",
        ApprovalRequest.subject_id == brief_id,
    )
    approval = await session.scalar(statement)
    if approval is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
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
    brief.status = payload.decision
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action=f"approval.{payload.decision}",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"strategy_brief_id": brief.id, "note": payload.note},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval
