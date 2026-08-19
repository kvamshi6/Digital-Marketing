from datetime import UTC, datetime
from typing import Protocol

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import AuthenticatedActor
from app.core.request_context import get_request_id
from app.models.core import AuditEvent, TaskJob
from app.schemas.tasks import TaskCreate
from app.services.access import require_workspace_member


class LocalTaskHandler(Protocol):
    task_type: str

    async def run(self, input_payload: dict[str, object]) -> dict[str, object]: ...


async def create_task(
    session: AsyncSession, workspace_id: str, payload: TaskCreate, actor: AuthenticatedActor
) -> TaskJob:
    await require_workspace_member(session, workspace_id, actor)
    task = TaskJob(
        workspace_id=workspace_id,
        created_by_user_id=actor.user_id,
        task_type=payload.task_type,
        input_payload=payload.input_payload,
    )
    session.add(task)
    await session.flush()
    session.add(
        AuditEvent(
            workspace_id=workspace_id,
            action="task.created",
            entity_type="task_job",
            entity_id=task.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={"task_type": task.task_type, "status": task.status},
        )
    )
    await session.commit()
    await session.refresh(task)
    return task


async def list_tasks(
    session: AsyncSession, workspace_id: str, actor: AuthenticatedActor
) -> list[TaskJob]:
    await require_workspace_member(session, workspace_id, actor)
    statement = (
        select(TaskJob).where(TaskJob.workspace_id == workspace_id).order_by(TaskJob.created_at)
    )
    return list((await session.scalars(statement)).all())


async def transition_task(
    session: AsyncSession,
    task: TaskJob,
    target_status: str,
    actor: AuthenticatedActor,
    *,
    output_payload: dict[str, object] | None = None,
    error_code: str | None = None,
) -> TaskJob:
    allowed = {
        "queued": {"running", "cancelled"},
        "running": {"completed", "failed", "cancelled"},
    }
    if target_status not in allowed.get(task.status, set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invalid task state transition",
        )
    task.status = target_status
    now = datetime.now(UTC)
    if target_status == "running":
        task.started_at = now
    elif target_status in {"completed", "failed", "cancelled"}:
        task.completed_at = now
    if target_status == "completed":
        task.output_payload = output_payload or {}
    if target_status == "failed":
        task.error_code = error_code or "task_failed"
    session.add(
        AuditEvent(
            workspace_id=task.workspace_id,
            action=f"task.{target_status}",
            entity_type="task_job",
            entity_id=task.id,
            actor_type="user",
            actor_id=actor.user_id,
            request_id=get_request_id(),
            metadata_json={
                "task_type": task.task_type,
                "error_code": task.error_code,
            },
        )
    )
    await session.commit()
    await session.refresh(task)
    return task
