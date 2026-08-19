from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor
from app.models.core import WorkspaceMembership


async def require_workspace_member(
    session: AsyncSession, workspace_id: str, actor: AuthenticatedActor
) -> WorkspaceMembership:
    membership = await session.scalar(
        select(WorkspaceMembership).where(
            WorkspaceMembership.workspace_id == workspace_id,
            WorkspaceMembership.user_id == actor.user_id,
        )
    )
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Workspace membership is required",
        )
    return membership


async def require_approval_decider(
    session: AsyncSession, workspace_id: str, actor: AuthenticatedActor
) -> WorkspaceMembership:
    membership = await require_workspace_member(session, workspace_id, actor)
    if membership.role not in {"owner", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Workspace owner or admin role is required to decide approvals",
        )
    return membership
