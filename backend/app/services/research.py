"""Task-backed Research Agent with explicit claim and evidence provenance."""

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
    ResearchArtifact,
    ResearchClaim,
    ResearchClaimEvidence,
    ResearchRequest,
    ResearchSource,
    StrategyBrief,
)
from app.schemas.research import (
    ResearchArtifactContent,
    ResearchArtifactRead,
    ResearchClaimRead,
    ResearchRequestCreate,
    ResearchSourceRead,
)
from app.schemas.tasks import TaskCreate
from app.schemas.workspaces import ApprovalDecision
from app.services.access import require_approval_decider, require_workspace_member
from app.services.strategy import require_product
from app.services.tasks import create_task, transition_task


class ResearchProvider(Protocol):
    """A read-only provider boundary; implementations must preserve supplied provenance."""

    name: str

    async def generate(self, context: "ResearchGenerationContext") -> ResearchArtifactContent: ...


class ResearchProviderUnavailableError(Exception):
    """Raised when no approved research provider is configured."""


class UnconfiguredResearchProvider:
    name = "unconfigured"

    async def generate(self, context: "ResearchGenerationContext") -> ResearchArtifactContent:
        raise ResearchProviderUnavailableError(
            "Research generation is unavailable until a real approved provider is configured."
        )


@dataclass(frozen=True)
class ResearchGenerationContext:
    """The complete, deliberately product-isolated input to a single research execution."""

    product: Product
    brand_profile: BrandProfile | None
    marketing_brief: StrategyBrief
    request: ResearchRequest


class ResearchAgent:
    """Reusable source-aware research worker for market, competitor, and audience research."""

    identifier = "research-agent"
    supported_task_types = ("research.market", "research.competitor", "research.audience")
    capabilities = ("market", "competitor", "audience", "synthesis", "provenance")
    required_skills = ("product-research", "competitor-research")

    def __init__(self, provider: ResearchProvider) -> None:
        self._provider = provider

    @property
    def provider_name(self) -> str:
        return self._provider.name

    async def execute(self, context: ResearchGenerationContext) -> ResearchArtifactContent:
        raw_content = await self._provider.generate(context)
        return ResearchArtifactContent.model_validate(raw_content)


async def _assemble_context(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    payload: ResearchRequestCreate,
    actor: AuthenticatedActor,
) -> ResearchGenerationContext:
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
            detail="An approved marketing brief is required before research generation",
        )
    brand_profile = await session.scalar(
        select(BrandProfile).where(
            BrandProfile.workspace_id == workspace_id,
            BrandProfile.product_id == product_id,
        )
    )
    request = ResearchRequest(
        workspace_id=workspace_id,
        product_id=product_id,
        requested_by_user_id=actor.user_id,
        research_type=payload.research_type,
        objective=payload.objective,
        questions=payload.questions,
        scope=payload.scope,
        geography=payload.geography,
        competitor_targets=payload.competitor_targets,
        audience_focus=payload.audience_focus,
        constraints=payload.constraints,
        user_context=payload.user_context,
        source_strategy_brief_id=marketing_brief.id,
        status="generating",
    )
    session.add(request)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="research.requested",
            entity_type="research_request",
            entity_id=request.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={
                "product_id": product_id,
                "research_type": payload.research_type,
                "source_strategy_brief_id": marketing_brief.id,
            },
        )
    )
    await session.commit()
    await session.refresh(request)
    return ResearchGenerationContext(
        product=product,
        brand_profile=brand_profile,
        marketing_brief=marketing_brief,
        request=request,
    )


async def _artifact_read(session: AsyncSession, artifact: ResearchArtifact) -> ResearchArtifactRead:
    sources = list(
        (
            await session.scalars(
                select(ResearchSource)
                .where(ResearchSource.research_artifact_id == artifact.id)
                .order_by(ResearchSource.created_at)
            )
        ).all()
    )
    claims = list(
        (
            await session.scalars(
                select(ResearchClaim)
                .where(ResearchClaim.research_artifact_id == artifact.id)
                .order_by(ResearchClaim.created_at)
            )
        ).all()
    )
    evidence_by_claim: dict[str, list[str]] = {claim.id: [] for claim in claims}
    if claims:
        evidence_records = list(
            (
                await session.scalars(
                    select(ResearchClaimEvidence).where(
                        ResearchClaimEvidence.research_claim_id.in_([claim.id for claim in claims])
                    )
                )
            ).all()
        )
        for evidence in evidence_records:
            evidence_by_claim[evidence.research_claim_id].append(evidence.research_source_id)
    return ResearchArtifactRead(
        id=artifact.id,
        workspace_id=artifact.workspace_id,
        product_id=artifact.product_id,
        research_request_id=artifact.research_request_id,
        source_strategy_brief_id=artifact.source_strategy_brief_id,
        source_task_id=artifact.source_task_id,
        research_type=artifact.research_type,
        revision=artifact.revision,
        status=artifact.status,
        objective=artifact.objective,
        executive_summary=artifact.executive_summary,
        findings=artifact.findings,
        opportunities=artifact.opportunities,
        risks=artifact.risks,
        assumptions=artifact.assumptions,
        unknowns=artifact.unknowns,
        research_gaps=artifact.research_gaps,
        recommended_next_actions=artifact.recommended_next_actions,
        generation_metadata=artifact.generation_metadata,
        provider_name=artifact.provider_name,
        created_at=artifact.created_at,
        claims=[
            ResearchClaimRead(
                id=claim.id,
                claim_key=claim.claim_key,
                statement=claim.statement,
                provenance_type=claim.provenance_type,
                confidence=claim.confidence,
                evidence_note=claim.evidence_note,
                source_ids=evidence_by_claim[claim.id],
            )
            for claim in claims
        ],
        sources=[
            ResearchSourceRead(
                id=source.id,
                source_key=source.source_key,
                source_type=source.source_type,
                title=source.title,
                source_url=source.source_url,
                publisher=source.publisher,
                retrieved_at=source.retrieved_at,
                evidence_notes=source.evidence_notes,
            )
            for source in sources
        ],
    )


async def generate_research(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    payload: ResearchRequestCreate,
    agent: ResearchAgent,
    actor: AuthenticatedActor,
) -> tuple[ResearchRequest, ResearchArtifactRead]:
    context = await _assemble_context(session, workspace_id, product_id, payload, actor)
    request = context.request
    task = await create_task(
        session,
        workspace_id,
        TaskCreate(
            task_type=f"research.{request.research_type}",
            input_payload={
                "product_id": product_id,
                "research_request_id": request.id,
                "research_type": request.research_type,
                "marketing_brief_id": context.marketing_brief.id,
            },
        ),
        actor,
    )
    await transition_task(session, task, "running", actor)
    try:
        content = await agent.execute(context)
    except ResearchProviderUnavailableError as exc:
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
            detail="Research provider returned invalid source-aware output",
        ) from exc
    except Exception as exc:
        request.status = "failed"
        await transition_task(session, task, "failed", actor, error_code="provider_failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail="Research provider failed"
        ) from exc

    revision = (
        await session.scalar(
            select(ResearchArtifact.revision)
            .where(
                ResearchArtifact.product_id == product_id,
                ResearchArtifact.research_type == request.research_type,
            )
            .order_by(ResearchArtifact.revision.desc())
        )
    ) or 0
    external_source_count = sum(
        source.source_type == "external_source" for source in content.sources
    )
    artifact = ResearchArtifact(
        workspace_id=workspace_id,
        product_id=product_id,
        research_request_id=request.id,
        source_strategy_brief_id=context.marketing_brief.id,
        source_task_id=task.id,
        created_by_user_id=actor.user_id,
        research_type=request.research_type,
        revision=revision + 1,
        objective=request.objective,
        executive_summary=content.executive_summary,
        findings=[finding.model_dump(mode="json") for finding in content.findings],
        opportunities=content.opportunities,
        risks=content.risks,
        assumptions=content.assumptions,
        unknowns=content.unknowns,
        research_gaps=content.research_gaps,
        recommended_next_actions=content.recommended_next_actions,
        generation_metadata={
            "claim_count": len(content.claims),
            "source_count": len(content.sources),
            "external_source_count": external_source_count,
            "evidence_mode": (
                "provider_supplied_external_sources"
                if external_source_count
                else "ai_derived_analysis_based_on_existing_product_context"
            ),
        },
        provider_name=agent.provider_name,
    )
    session.add(artifact)
    await session.flush()
    persisted_sources: dict[str, ResearchSource] = {}
    for source in content.sources:
        persisted_source = ResearchSource(
            workspace_id=workspace_id,
            product_id=product_id,
            research_artifact_id=artifact.id,
            source_key=source.source_key,
            source_type=source.source_type,
            title=source.title,
            source_url=str(source.source_url) if source.source_url else None,
            publisher=source.publisher,
            retrieved_at=source.retrieved_at,
            evidence_notes=source.evidence_notes,
        )
        session.add(persisted_source)
        await session.flush()
        persisted_sources[source.source_key] = persisted_source
    for claim in content.claims:
        persisted_claim = ResearchClaim(
            workspace_id=workspace_id,
            product_id=product_id,
            research_artifact_id=artifact.id,
            claim_key=claim.claim_key,
            statement=claim.statement,
            provenance_type=claim.provenance_type,
            confidence=claim.confidence,
            evidence_note=claim.evidence_note,
        )
        session.add(persisted_claim)
        await session.flush()
        session.add_all(
            [
                ResearchClaimEvidence(
                    research_claim_id=persisted_claim.id,
                    research_source_id=persisted_sources[source_key].id,
                )
                for source_key in claim.source_keys
            ]
        )
    request.status = "review"
    session.add_all(
        [
            AuditEvent(
                workspace_id=workspace_id,
                action="research.completed",
                entity_type="research_artifact",
                entity_id=artifact.id,
                actor_type="user",
                actor_id=actor.user_id,
                request_id=get_request_id(),
                metadata_json={"product_id": product_id, "research_type": request.research_type},
            ),
            AuditEvent(
                workspace_id=workspace_id,
                action="research.artifact_persisted",
                entity_type="research_artifact",
                entity_id=artifact.id,
                actor_type="user",
                actor_id=actor.user_id,
                request_id=get_request_id(),
                metadata_json={
                    "revision": artifact.revision,
                    "claim_count": len(content.claims),
                    "source_count": len(content.sources),
                },
            ),
        ]
    )
    await session.commit()
    await session.refresh(request)
    await session.refresh(artifact)
    await transition_task(
        session,
        task,
        "completed",
        actor,
        output_payload={"research_artifact_id": artifact.id},
    )
    return request, await _artifact_read(session, artifact)


async def _require_artifact(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    actor: AuthenticatedActor,
) -> ResearchArtifact:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    artifact = await session.scalar(
        select(ResearchArtifact).where(
            ResearchArtifact.id == artifact_id,
            ResearchArtifact.workspace_id == workspace_id,
            ResearchArtifact.product_id == product_id,
        )
    )
    if artifact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Research artifact not found"
        )
    return artifact


async def get_research_artifact(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    actor: AuthenticatedActor,
) -> ResearchArtifactRead:
    return await _artifact_read(
        session, await _require_artifact(session, workspace_id, product_id, artifact_id, actor)
    )


async def list_research_artifacts(
    session: AsyncSession, workspace_id: str, product_id: str, actor: AuthenticatedActor
) -> list[ResearchArtifactRead]:
    await require_workspace_member(session, workspace_id, actor)
    await require_product(session, workspace_id, product_id)
    artifacts = list(
        (
            await session.scalars(
                select(ResearchArtifact)
                .where(
                    ResearchArtifact.workspace_id == workspace_id,
                    ResearchArtifact.product_id == product_id,
                )
                .order_by(ResearchArtifact.created_at.desc())
            )
        ).all()
    )
    return [await _artifact_read(session, artifact) for artifact in artifacts]


async def request_research_approval(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    artifact = await _require_artifact(session, workspace_id, product_id, artifact_id, actor)
    approval = ApprovalRequest(
        workspace_id=workspace_id,
        requested_by_user_id=actor.user_id,
        subject_type="research_artifact",
        subject_id=artifact.id,
        action="approve_research_artifact",
    )
    session.add(approval)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="research.approval_requested",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"product_id": product_id, "research_artifact_id": artifact.id},
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval


async def decide_research_approval(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    actor: AuthenticatedActor,
) -> ApprovalRequest:
    await require_approval_decider(session, workspace_id, actor)
    artifact = await _require_artifact(session, workspace_id, product_id, artifact_id, actor)
    approval = await session.scalar(
        select(ApprovalRequest).where(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.workspace_id == workspace_id,
            ApprovalRequest.subject_type == "research_artifact",
            ApprovalRequest.subject_id == artifact.id,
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
    artifact.status = payload.decision
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action=f"research.{payload.decision}",
            entity_type="approval_request",
            entity_id=approval.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={
                "product_id": product_id,
                "research_artifact_id": artifact.id,
                "note": payload.note,
            },
        )
    )
    await session.commit()
    await session.refresh(approval)
    return approval
