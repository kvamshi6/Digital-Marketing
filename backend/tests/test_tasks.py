import asyncio
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.auth import AuthenticatedActor
from app.main import create_app
from app.models.core import TaskJob, User
from app.services.tasks import transition_task
from tests.auth_helpers import TEST_AUTH_SECRET, provision_test_user


def test_tasks_are_authorized_scoped_and_audited(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'tasks-test.db'}"
    with TestClient(
        create_app(database_url=database_url, initialize_schema_for_tests=True, auth_secret=TEST_AUTH_SECRET)
    ) as client:
        headers = provision_test_user(client, "owner@example.test")
        workspace = client.post("/api/v1/workspaces", json={"name": "Tasks workspace"}, headers=headers)
        workspace_id = workspace.json()["id"]
        created = client.post(
            f"/api/v1/workspaces/{workspace_id}/tasks",
            json={"task_type": "strategy.compile", "input_payload": {"brief_id": "brief-1"}},
            headers={**headers, "X-Request-ID": "task-create"},
        )
        assert created.status_code == 201
        assert created.json()["status"] == "queued"
        assert "created_by_user_id" not in created.json()
        assert "input_payload" not in created.json()
        assert "output_payload" not in created.json()
        listed_task = client.get(
            f"/api/v1/workspaces/{workspace_id}/tasks", headers=headers
        ).json()[0]
        assert listed_task["id"] == created.json()["id"]
        assert "input_payload" not in listed_task
        other_headers = provision_test_user(client, "other@example.test")
        assert client.get(f"/api/v1/workspaces/{workspace_id}/tasks", headers=other_headers).status_code == 403
        events = client.get(f"/api/v1/workspaces/{workspace_id}/audit-events", headers=headers).json()
        assert events[-1]["action"] == "task.created"
        assert events[-1]["request_id"] == "task-create"


def test_task_transitions_allow_progress_and_reject_invalid_state(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'task-transition-test.db'}"
    app = create_app(database_url=database_url, initialize_schema_for_tests=True, auth_secret=TEST_AUTH_SECRET)
    with TestClient(app) as client:
        headers = provision_test_user(client, "owner@example.test")
        workspace = client.post("/api/v1/workspaces", json={"name": "Transition workspace"}, headers=headers)
        workspace_id = workspace.json()["id"]
        task = client.post(f"/api/v1/workspaces/{workspace_id}/tasks", json={"task_type": "local.validate"}, headers=headers)

        async def exercise() -> tuple[str, str]:
            async with app.state.database.session_factory() as session:
                record = await session.get(TaskJob, task.json()["id"])
                user = await session.scalar(select(User).where(User.email == "owner@example.test"))
                actor = AuthenticatedActor(user_id=user.id)
                await transition_task(session, record, "running", actor)
                with pytest.raises(HTTPException) as error:
                    await transition_task(session, record, "queued", actor)
                await transition_task(session, record, "cancelled", actor)
                return record.status, error.value.detail

        status_value, error_detail = asyncio.run(exercise())
    assert status_value == "cancelled"
    assert error_detail == "Invalid task state transition"
