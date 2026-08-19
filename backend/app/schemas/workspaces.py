from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class WorkspaceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    created_at: datetime


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=10, max_length=10000)
    website_url: HttpUrl | None = None
    target_audience: str | None = Field(default=None, max_length=5000)


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    name: str
    description: str
    website_url: str | None
    target_audience: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class BrandProfileUpsert(BaseModel):
    brand_name: str = Field(min_length=2, max_length=160)
    positioning: str = Field(min_length=10, max_length=3000)
    voice: str = Field(min_length=2, max_length=2000)


class BrandProfileRead(BrandProfileUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    created_at: datetime
    updated_at: datetime


class AuditEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    action: str
    entity_type: str
    entity_id: str
    actor_type: str
    actor_id: str | None
    request_id: str | None
    metadata_json: dict[str, object]
    created_at: datetime


class StrategyBriefContent(BaseModel):
    executive_summary: str = Field(min_length=20, max_length=5000)
    primary_audience: str = Field(min_length=2, max_length=1000)
    positioning: str = Field(min_length=10, max_length=3000)
    recommended_channels: list[str] = Field(min_length=1, max_length=8)
    message_pillars: list[str] = Field(min_length=1, max_length=8)
    execution_notes: str = Field(min_length=10, max_length=5000)


class StrategyBriefRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    revision: int
    status: str
    content: StrategyBriefContent
    provider_name: str
    created_at: datetime


class ApprovalRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    subject_type: str
    subject_id: str
    action: str
    status: str
    requested_at: datetime
    decided_at: datetime | None


class ApprovalDecision(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str | None = Field(default=None, max_length=2000)
