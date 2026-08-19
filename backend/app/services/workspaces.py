from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor
from app.core.request_context import get_request_id
from app.models.core import AuditEvent, BrandProfile, Product, Workspace, WorkspaceMembership
from app.schemas.workspaces import BrandProfileUpsert, ProductCreate, WorkspaceCreate
from app.services.access import require_workspace_member


async def create_workspace(
    session: AsyncSession, payload: WorkspaceCreate, actor: AuthenticatedActor
) -> Workspace:
    workspace = Workspace(name=payload.name.strip())
    session.add(workspace)
    await session.flush()
    session.add(WorkspaceMembership(workspace_id=workspace.id, user_id=actor.user_id, role="owner"))
    session.add(
        AuditEvent(
            workspace_id=workspace.id,
            action="workspace.created",
            entity_type="workspace",
            entity_id=workspace.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"name": workspace.name},
        )
    )
    await session.commit()
    await session.refresh(workspace)
    return workspace


async def require_workspace(session: AsyncSession, workspace_id: str) -> Workspace:
    workspace = await session.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    return workspace


async def create_product(
    session: AsyncSession, workspace_id: str, payload: ProductCreate, actor: AuthenticatedActor
) -> Product:
    await require_workspace(session, workspace_id)
    await require_workspace_member(session, workspace_id, actor)
    product = Product(
        workspace_id=workspace_id,
        name=payload.name.strip(),
        description=payload.description.strip(),
        website_url=str(payload.website_url) if payload.website_url else None,
        target_audience=payload.target_audience.strip() if payload.target_audience else None,
    )
    session.add(product)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="product.created",
            entity_type="product",
            entity_id=product.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"name": product.name, "status": product.status},
        )
    )
    await session.commit()
    await session.refresh(product)
    return product


async def list_products(
    session: AsyncSession, workspace_id: str, actor: AuthenticatedActor
) -> list[Product]:
    await require_workspace(session, workspace_id)
    await require_workspace_member(session, workspace_id, actor)
    statement = (
        select(Product).where(Product.workspace_id == workspace_id).order_by(Product.created_at)
    )
    return list((await session.scalars(statement)).all())


async def upsert_brand_profile(
    session: AsyncSession,
    workspace_id: str,
    product_id: str,
    payload: BrandProfileUpsert,
    actor: AuthenticatedActor,
) -> BrandProfile:
    await require_workspace_member(session, workspace_id, actor)
    product = await session.scalar(
        select(Product).where(Product.id == product_id, Product.workspace_id == workspace_id)
    )
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    profile = await session.scalar(
        select(BrandProfile).where(BrandProfile.product_id == product_id)
    )
    action = "brand_profile.updated" if profile else "brand_profile.created"
    if profile is None:
        profile = BrandProfile(
            workspace_id=workspace_id,
            product_id=product_id,
            **payload.model_dump(),
        )
        session.add(profile)
        await session.flush()
    else:
        profile.brand_name = payload.brand_name
        profile.positioning = payload.positioning
        profile.voice = payload.voice
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action=action,
            entity_type="brand_profile",
            entity_id=profile.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"product_id": product_id},
        )
    )
    await session.commit()
    await session.refresh(profile)
    return profile


async def get_brand_profile(
    session: AsyncSession, workspace_id: str, product_id: str, actor: AuthenticatedActor
) -> BrandProfile:
    await require_workspace_member(session, workspace_id, actor)
    profile = await session.scalar(
        select(BrandProfile).where(
            BrandProfile.workspace_id == workspace_id,
            BrandProfile.product_id == product_id,
        )
    )
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand profile not found")
    return profile


async def list_audit_events(
    session: AsyncSession, workspace_id: str, actor: AuthenticatedActor
) -> list[AuditEvent]:
    await require_workspace(session, workspace_id)
    await require_workspace_member(session, workspace_id, actor)
    statement = (
        select(AuditEvent)
        .where(AuditEvent.workspace_id == workspace_id)
        .order_by(AuditEvent.created_at)
    )
    return list((await session.scalars(statement)).all())
