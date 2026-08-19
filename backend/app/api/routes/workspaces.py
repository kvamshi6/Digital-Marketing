from fastapi import APIRouter, Request, status

from app.api.dependencies import ActorDependency, SessionDependency
from app.schemas.seo import SeoStrategyRead
from app.schemas.tasks import TaskCreate, TaskStatusRead
from app.schemas.workspaces import (
    ApprovalDecision,
    ApprovalRequestRead,
    AuditEventRead,
    BrandProfileRead,
    BrandProfileUpsert,
    ProductCreate,
    ProductRead,
    StrategyBriefRead,
    WorkspaceCreate,
    WorkspaceRead,
)
from app.services.seo import (
    decide_seo_strategy_approval,
    generate_seo_strategy,
    get_seo_strategy,
    list_seo_strategies,
    request_seo_strategy_approval,
)
from app.services.strategy import (
    StrategyProvider,
    decide_strategy_approval,
    generate_strategy_brief,
    request_strategy_approval,
)
from app.services.tasks import create_task, list_tasks
from app.services.workspaces import (
    create_product,
    create_workspace,
    get_brand_profile,
    list_audit_events,
    list_products,
    upsert_brand_profile,
)

router = APIRouter(prefix="/workspaces")


@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
async def create_workspace_endpoint(
    payload: WorkspaceCreate, session: SessionDependency, actor: ActorDependency
) -> WorkspaceRead:
    return WorkspaceRead.model_validate(await create_workspace(session, payload, actor))


@router.post(
    "/{workspace_id}/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED
)
async def create_product_endpoint(
    workspace_id: str, payload: ProductCreate, session: SessionDependency, actor: ActorDependency
) -> ProductRead:
    return ProductRead.model_validate(await create_product(session, workspace_id, payload, actor))


@router.get("/{workspace_id}/products", response_model=list[ProductRead])
async def list_products_endpoint(
    workspace_id: str, session: SessionDependency, actor: ActorDependency
) -> list[ProductRead]:
    products = await list_products(session, workspace_id, actor)
    return [ProductRead.model_validate(product) for product in products]


@router.put("/{workspace_id}/products/{product_id}/brand-profile", response_model=BrandProfileRead)
async def upsert_brand_profile_endpoint(
    workspace_id: str,
    product_id: str,
    payload: BrandProfileUpsert,
    session: SessionDependency,
    actor: ActorDependency,
) -> BrandProfileRead:
    profile = await upsert_brand_profile(session, workspace_id, product_id, payload, actor)
    return BrandProfileRead.model_validate(profile)


@router.get("/{workspace_id}/products/{product_id}/brand-profile", response_model=BrandProfileRead)
async def get_brand_profile_endpoint(
    workspace_id: str,
    product_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> BrandProfileRead:
    profile = await get_brand_profile(session, workspace_id, product_id, actor)
    return BrandProfileRead.model_validate(profile)


@router.get("/{workspace_id}/audit-events", response_model=list[AuditEventRead])
async def list_audit_events_endpoint(
    workspace_id: str, session: SessionDependency, actor: ActorDependency
) -> list[AuditEventRead]:
    events = await list_audit_events(session, workspace_id, actor)
    return [AuditEventRead.model_validate(event) for event in events]


@router.post(
    "/{workspace_id}/tasks",
    response_model=TaskStatusRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_task_endpoint(
    workspace_id: str, payload: TaskCreate, session: SessionDependency, actor: ActorDependency
) -> TaskStatusRead:
    return TaskStatusRead.model_validate(await create_task(session, workspace_id, payload, actor))


@router.get("/{workspace_id}/tasks", response_model=list[TaskStatusRead])
async def list_tasks_endpoint(
    workspace_id: str, session: SessionDependency, actor: ActorDependency
) -> list[TaskStatusRead]:
    tasks = await list_tasks(session, workspace_id, actor)
    return [TaskStatusRead.model_validate(task) for task in tasks]


@router.post(
    "/{workspace_id}/products/{product_id}/seo-strategies",
    response_model=SeoStrategyRead,
    status_code=status.HTTP_201_CREATED,
)
async def generate_seo_strategy_endpoint(
    workspace_id: str,
    product_id: str,
    request: Request,
    session: SessionDependency,
    actor: ActorDependency,
) -> SeoStrategyRead:
    strategy = await generate_seo_strategy(
        session, workspace_id, product_id, request.app.state.seo_agent, actor
    )
    return SeoStrategyRead.model_validate(strategy)


@router.get(
    "/{workspace_id}/products/{product_id}/seo-strategies",
    response_model=list[SeoStrategyRead],
)
async def list_seo_strategies_endpoint(
    workspace_id: str, product_id: str, session: SessionDependency, actor: ActorDependency
) -> list[SeoStrategyRead]:
    return [
        SeoStrategyRead.model_validate(strategy)
        for strategy in await list_seo_strategies(session, workspace_id, product_id, actor)
    ]


@router.get("/{workspace_id}/seo-strategies/{seo_strategy_id}", response_model=SeoStrategyRead)
async def get_seo_strategy_endpoint(
    workspace_id: str,
    seo_strategy_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> SeoStrategyRead:
    return SeoStrategyRead.model_validate(
        await get_seo_strategy(session, workspace_id, seo_strategy_id, actor)
    )


@router.post(
    "/{workspace_id}/seo-strategies/{seo_strategy_id}/approval-requests",
    response_model=ApprovalRequestRead,
    status_code=status.HTTP_201_CREATED,
)
async def request_seo_strategy_approval_endpoint(
    workspace_id: str,
    seo_strategy_id: str,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await request_seo_strategy_approval(session, workspace_id, seo_strategy_id, actor)
    )


@router.post(
    "/{workspace_id}/seo-strategies/{seo_strategy_id}/approval-requests/{approval_id}/decision",
    response_model=ApprovalRequestRead,
)
async def decide_seo_strategy_approval_endpoint(
    workspace_id: str,
    seo_strategy_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await decide_seo_strategy_approval(
            session, workspace_id, seo_strategy_id, approval_id, payload, actor
        )
    )


@router.post(
    "/{workspace_id}/products/{product_id}/strategy-briefs",
    response_model=StrategyBriefRead,
    status_code=status.HTTP_201_CREATED,
)
async def generate_strategy_brief_endpoint(
    workspace_id: str,
    product_id: str,
    request: Request,
    session: SessionDependency,
    actor: ActorDependency,
) -> StrategyBriefRead:
    provider: StrategyProvider = request.app.state.strategy_provider
    brief = await generate_strategy_brief(session, workspace_id, product_id, provider, actor)
    return StrategyBriefRead(
        id=brief.id,
        workspace_id=brief.workspace_id,
        product_id=brief.product_id,
        revision=brief.revision,
        status=brief.status,
        content=brief.content,
        provider_name=brief.provider_name,
        created_at=brief.created_at,
    )


@router.post(
    "/{workspace_id}/strategy-briefs/{brief_id}/approval-requests",
    response_model=ApprovalRequestRead,
    status_code=status.HTTP_201_CREATED,
)
async def request_strategy_approval_endpoint(
    workspace_id: str, brief_id: str, session: SessionDependency, actor: ActorDependency
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await request_strategy_approval(session, workspace_id, brief_id, actor)
    )


@router.post(
    "/{workspace_id}/strategy-briefs/{brief_id}/approval-requests/{approval_id}/decision",
    response_model=ApprovalRequestRead,
)
async def decide_strategy_approval_endpoint(
    workspace_id: str,
    brief_id: str,
    approval_id: str,
    payload: ApprovalDecision,
    session: SessionDependency,
    actor: ActorDependency,
) -> ApprovalRequestRead:
    return ApprovalRequestRead.model_validate(
        await decide_strategy_approval(session, workspace_id, brief_id, approval_id, payload, actor)
    )
