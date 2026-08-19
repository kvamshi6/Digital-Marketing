from fastapi import APIRouter, Request, status

from app.api.dependencies import ActorDependency, SessionDependency
from app.schemas.content import (
    ContentBriefRead,
    ContentDraftRead,
    ContentGenerationRead,
    ContentRequestCreate,
    ContentRequestRead,
)
from app.schemas.workspaces import ApprovalDecision, ApprovalRequestRead
from app.services.content import (
    decide_content_approval,
    generate_content,
    get_content_draft,
    list_content_briefs,
    list_content_drafts,
    request_content_approval,
)

router = APIRouter(prefix="/workspaces", tags=["content"])


@router.post(
    "/{workspace_id}/products/{product_id}/content-requests",
    response_model=ContentGenerationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_content_request_endpoint(
    workspace_id: str,
    product_id: str,
    payload: ContentRequestCreate,
    request: Request,
    session: SessionDependency,
    actor: ActorDependency,
) -> ContentGenerationRead:
    content_request, brief, draft = await generate_content(
        session, workspace_id, product_id, payload, request.app.state.content_agent, actor
    )
    return ContentGenerationRead(
        request=ContentRequestRead.model_validate(content_request),
        brief=ContentBriefRead.model_validate(brief),
        draft=ContentDraftRead.model_validate(draft),
    )


@router.get(
    "/{workspace_id}/products/{product_id}/content-briefs",
    response_model=list[ContentBriefRead],
)
async def list_content_briefs_endpoint(
    workspace_id: str, product_id: str, session: SessionDependency, actor: ActorDependency
) -> list[ContentBriefRead]:
    return [
        ContentBriefRead.model_validate(brief)
        for brief in await list_content_briefs(session, workspace_id, product_id, actor)
    ]


@router.get(
    "/{workspace_id}/products/{product_id}/content-drafts",
    response_model=list[ContentDraftRead],
)
async def list_content_drafts_endpoint(
    workspace_id: str, product_id: str, session: SessionDependency, actor: ActorDependency
) -> list[ContentDraftRead]:
    return [
        ContentDraftRead.model_validate(draft)
        for draft in await list_content_drafts(session, workspace_id, product_id, actor)
    ]


@router.get(
    "/{workspace_id}/products/{product_id}/content-drafts/{draft_id}",
    response_model=ContentDraftRead,
)
async def get_content_draft_endpoint(
    workspace_id: str,
    product_id: str,
    draft_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> ContentDraftRead:
    return ContentDraftRead.model_validate(
        await get_content_draft(session, workspace_id, product_id, draft_id, actor)
    )


@router.post(
    "/{workspace_id}/products/{product_id}/content-drafts/{draft_id}/approval-requests",
    response_model=ApprovalRequestRead,
    status_code=status.HTTP_201_CREATED,
)
async def request_content_approval_endpoint(
    workspace_id: str,
    product_id: str,
    draft_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await request_content_approval(session, workspace_id, product_id, draft_id, actor)
    )


@router.post(
    "/{workspace_id}/products/{product_id}/content-drafts/{draft_id}/approval-requests/{approval_id}/decision",
    response_model=ApprovalRequestRead,
)
async def decide_content_approval_endpoint(
    workspace_id: str,
    product_id: str,
    draft_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await decide_content_approval(
            session, workspace_id, product_id, draft_id, approval_id, payload, actor
        )
    )
