from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SeoStrategyContent(BaseModel):
    seo_objective: str = Field(min_length=10, max_length=2000)
    search_positioning: str = Field(min_length=10, max_length=3000)
    target_search_audiences: list[str] = Field(min_length=1, max_length=8)
    seed_topics: list[str] = Field(min_length=1, max_length=12)
    keyword_themes: list[str] = Field(min_length=1, max_length=12)
    search_intent_categories: list[str] = Field(min_length=1, max_length=8)
    priority_opportunities: list[str] = Field(min_length=1, max_length=12)
    recommended_page_types: list[str] = Field(min_length=1, max_length=12)
    content_opportunities: list[str] = Field(min_length=1, max_length=12)
    technical_considerations: list[str] = Field(min_length=1, max_length=12)
    on_page_recommendations: list[str] = Field(min_length=1, max_length=12)
    internal_linking_direction: str = Field(min_length=10, max_length=3000)
    measurement_recommendations: list[str] = Field(min_length=1, max_length=12)
    assumptions: list[str] = Field(min_length=1, max_length=12)
    risks: list[str] = Field(min_length=1, max_length=12)
    next_actions: list[str] = Field(min_length=1, max_length=12)


class SeoStrategyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    source_strategy_brief_id: str
    source_task_id: str
    revision: int
    status: str
    content: SeoStrategyContent
    provider_name: str
    created_at: datetime
