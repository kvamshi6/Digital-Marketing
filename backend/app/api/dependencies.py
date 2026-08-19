from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor, verify_bearer_token
from app.db.database import get_session
from app.models.core import User

SessionDependency = Annotated[AsyncSession, Depends(get_session)]


async def get_authenticated_actor(
    request: Request, session: SessionDependency
) -> AuthenticatedActor:
    actor = verify_bearer_token(request.headers.get("Authorization"), request.app.state.auth_secret)
    if await session.get(User, actor.user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unknown authenticated user",
        )
    return actor


ActorDependency = Annotated[AuthenticatedActor, Depends(get_authenticated_actor)]
