from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContentRequestCreate(BaseModel):
    """The deliberately narrow, extensible first content request: a reviewable article."""

    content_type: Literal["article"] = "article"
    objective: str = Field(min_length=10, max_length=3000)
    topic: str = Field(min_length=3, max_length=500)
    target_audience: str | None = Field(default=None, max_length=2000)
    target_keyword: str | None = Field(default=None, max_length=500)
    search_intent: str | None = Field(default=None, max_length=160)
    desired_call_to_action: str | None = Field(default=None, max_length=2000)
    instructions: str | None = Field(default=None, max_length=5000)


class ContentOutlineSection(BaseModel):
    heading: str = Field(min_length=3, max_length=300)
    purpose: str = Field(min_length=10, max_length=1500)


class ContentBriefContent(BaseModel):
    working_title: str = Field(min_length=5, max_length=500)
    content_objective: str = Field(min_length=10, max_length=3000)
    target_audience: str = Field(min_length=2, max_length=2000)
    primary_topic: str = Field(min_length=3, max_length=500)
    seo_search_intent: str | None = Field(default=None, max_length=160)
    keyword_themes: list[str] = Field(default_factory=list, max_length=12)
    recommended_angle: str = Field(min_length=10, max_length=3000)
    key_messages: list[str] = Field(min_length=1, max_length=10)
    outline: list[ContentOutlineSection] = Field(min_length=1, max_length=12)
    brand_guidance: str | None = Field(default=None, max_length=3000)
    call_to_action: str | None = Field(default=None, max_length=2000)
    seo_considerations: list[str] = Field(default_factory=list, max_length=12)
    internal_link_opportunities: list[str] = Field(default_factory=list, max_length=12)
    assumptions: list[str] = Field(default_factory=list, max_length=12)
    factual_gaps: list[str] = Field(default_factory=list, max_length=12)


class ContentDraftSection(BaseModel):
    heading: str = Field(min_length=3, max_length=300)
    content: str = Field(min_length=20, max_length=12000)


class ContentDraftMetadata(BaseModel):
    meta_title: str = Field(min_length=5, max_length=160)
    meta_description: str = Field(min_length=20, max_length=320)
    suggested_slug: str = Field(min_length=3, max_length=160, pattern=r"^[a-z0-9-]+$")


class ContentDraftContent(BaseModel):
    title: str = Field(min_length=5, max_length=500)
    summary: str = Field(min_length=20, max_length=3000)
    body: str = Field(min_length=50, max_length=50000)
    sections: list[ContentDraftSection] = Field(min_length=1, max_length=12)
    call_to_action: str | None = Field(default=None, max_length=2000)
    metadata: ContentDraftMetadata


class ContentRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    content_type: str
    objective: str
    topic: str
    target_audience: str | None
    target_keyword: str | None
    search_intent: str | None
    desired_call_to_action: str | None
    instructions: str | None
    source_strategy_brief_id: str
    source_seo_strategy_id: str
    status: str
    created_at: datetime
    updated_at: datetime


class ContentBriefRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    content_request_id: str
    source_strategy_brief_id: str
    source_seo_strategy_id: str
    source_task_id: str
    content: ContentBriefContent
    provider_name: str
    created_at: datetime


class ContentDraftRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    content_request_id: str
    content_brief_id: str
    source_strategy_brief_id: str
    source_seo_strategy_id: str
    source_task_id: str
    revision: int
    status: str
    title: str
    summary: str
    body: str
    sections: list[ContentDraftSection]
    call_to_action: str | None
    metadata_json: ContentDraftMetadata
    provider_name: str
    created_at: datetime


class ContentGenerationRead(BaseModel):
    request: ContentRequestRead
    brief: ContentBriefRead
    draft: ContentDraftRead
