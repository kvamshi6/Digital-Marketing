from fastapi import APIRouter, Request, status

from app.api.dependencies import ActorDependency, SessionDependency
from app.schemas.research import (
    ResearchArtifactRead,
    ResearchGenerationRead,
    ResearchRequestCreate,
    ResearchRequestRead,
)
from app.schemas.workspaces import ApprovalDecision, ApprovalRequestRead
from app.services.research import (
    decide_research_approval,
    generate_research,
    get_research_artifact,
    list_research_artifacts,
    request_research_approval,
)

router = APIRouter(prefix="/workspaces", tags=["research"])


@router.post(
    "/{workspace_id}/products/{product_id}/research-requests",
    response_model=ResearchGenerationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_research_request_endpoint(
    workspace_id: str,
    product_id: str,
    payload: ResearchRequestCreate,
    request: Request,
    session: SessionDependency,
    actor: ActorDependency,
) -> ResearchGenerationRead:
    research_request, artifact = await generate_research(
        session, workspace_id, product_id, payload, request.app.state.research_agent, actor
    )
    return ResearchGenerationRead(
        request=ResearchRequestRead.model_validate(research_request), artifact=artifact
    )


@router.get(
    "/{workspace_id}/products/{product_id}/research-artifacts",
    response_model=list[ResearchArtifactRead],
)
async def list_research_artifacts_endpoint(
    workspace_id: str, product_id: str, session: SessionDependency, actor: ActorDependency
) -> list[ResearchArtifactRead]:
    return await list_research_artifacts(session, workspace_id, product_id, actor)


@router.get(
    "/{workspace_id}/products/{product_id}/research-artifacts/{artifact_id}",
    response_model=ResearchArtifactRead,
)
async def get_research_artifact_endpoint(
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> ResearchArtifactRead:
    return await get_research_artifact(session, workspace_id, product_id, artifact_id, actor)


@router.post(
    "/{workspace_id}/products/{product_id}/research-artifacts/{artifact_id}/approval-requests",
    response_model=ApprovalRequestRead,
    status_code=status.HTTP_201_CREATED,
)
async def request_research_approval_endpoint(
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await request_research_approval(session, workspace_id, product_id, artifact_id, actor)
    )


@router.post(
    "/{workspace_id}/products/{product_id}/research-artifacts/{artifact_id}/approval-requests/{approval_id}/decision",
    response_model=ApprovalRequestRead,
)
async def decide_research_approval_endpoint(
    workspace_id: str,
    product_id: str,
    artifact_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await decide_research_approval(
            session, workspace_id, product_id, artifact_id, approval_id, payload, actor
        )
    )
