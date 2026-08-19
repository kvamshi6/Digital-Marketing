from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TaskStatus = Literal["queued", "running", "completed", "failed", "cancelled"]


class TaskCreate(BaseModel):
    task_type: str = Field(pattern=r"^[a-z][a-z0-9_.-]{1,119}$")
    input_payload: dict[str, object] = Field(default_factory=dict)


class TaskStatusRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    task_type: str
    status: TaskStatus
    error_code: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
