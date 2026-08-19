import asyncio

from fastapi.testclient import TestClient

from app.core.auth import create_test_token
from app.models.core import User, WorkspaceMembership

TEST_AUTH_SECRET = "test-only-auth-secret-not-for-runtime"


def provision_test_user(client: TestClient, email: str) -> dict[str, str]:
    async def create_user() -> str:
        async with client.app.state.database.session_factory() as session:
            user = User(email=email)
            session.add(user)
            await session.commit()
            return user.id

    user_id = asyncio.run(create_user())
    return {"Authorization": f"Bearer {create_test_token(user_id, TEST_AUTH_SECRET)}"}


def provision_workspace_member(
    client: TestClient, email: str, workspace_id: str, role: str
) -> dict[str, str]:
    async def create_member() -> str:
        async with client.app.state.database.session_factory() as session:
            user = User(email=email)
            session.add(user)
            await session.flush()
            session.add(WorkspaceMembership(workspace_id=workspace_id, user_id=user.id, role=role))
            await session.commit()
            return user.id

    user_id = asyncio.run(create_member())
    return {"Authorization": f"Bearer {create_test_token(user_id, TEST_AUTH_SECRET)}"}
