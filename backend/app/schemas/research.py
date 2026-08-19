"""Typed contracts for source-aware, product-scoped research artifacts."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

ResearchType = Literal["market", "competitor", "audience"]
ProvenanceType = Literal[
    "persisted_product_fact",
    "user_provided_fact",
    "ai_inference",
    "external_source",
    "measured_platform_data",
]
ConfidenceLevel = Literal["low", "medium", "high"]


class ResearchRequestCreate(BaseModel):
    """An explicit request; product context is loaded only from authorized persistence."""

    research_type: ResearchType
    objective: str = Field(min_length=10, max_length=3000)
    questions: list[str] = Field(default_factory=list, max_length=12)
    scope: str | None = Field(default=None, max_length=3000)
    geography: str | None = Field(default=None, max_length=500)
    competitor_targets: list[str] = Field(default_factory=list, max_length=12)
    audience_focus: str | None = Field(default=None, max_length=2000)
    constraints: str | None = Field(default=None, max_length=3000)
    user_context: str | None = Field(default=None, max_length=3000)


class ResearchFindingContent(BaseModel):
    category: str = Field(min_length=2, max_length=120)
    heading: str = Field(min_length=3, max_length=300)
    summary: str = Field(min_length=10, max_length=3000)
    claim_keys: list[str] = Field(default_factory=list, max_length=12)


class ResearchSourceContent(BaseModel):
    """Provider-normalized source metadata; URLs are mandatory only for external evidence."""

    source_key: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    source_type: ProvenanceType
    title: str = Field(min_length=2, max_length=500)
    source_url: HttpUrl | None = None
    publisher: str | None = Field(default=None, max_length=500)
    retrieved_at: datetime | None = None
    evidence_notes: str | None = Field(default=None, max_length=3000)

    @model_validator(mode="after")
    def require_external_source_metadata(self) -> "ResearchSourceContent":
        if self.source_type == "external_source" and (
            self.source_url is None or self.retrieved_at is None
        ):
            raise ValueError("External sources require a URL and retrieval timestamp")
        return self


class ResearchClaimContent(BaseModel):
    claim_key: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    statement: str = Field(min_length=10, max_length=4000)
    provenance_type: ProvenanceType
    confidence: ConfidenceLevel
    source_keys: list[str] = Field(default_factory=list, max_length=12)
    evidence_note: str | None = Field(default=None, max_length=3000)


class ResearchArtifactContent(BaseModel):
    """Provider output validated before any research artifact or evidence is persisted."""

    executive_summary: str = Field(min_length=20, max_length=5000)
    findings: list[ResearchFindingContent] = Field(min_length=1, max_length=20)
    claims: list[ResearchClaimContent] = Field(min_length=1, max_length=40)
    sources: list[ResearchSourceContent] = Field(min_length=1, max_length=40)
    opportunities: list[str] = Field(default_factory=list, max_length=20)
    risks: list[str] = Field(default_factory=list, max_length=20)
    assumptions: list[str] = Field(default_factory=list, max_length=20)
    unknowns: list[str] = Field(default_factory=list, max_length=20)
    research_gaps: list[str] = Field(default_factory=list, max_length=20)
    recommended_next_actions: list[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_provenance_references(self) -> "ResearchArtifactContent":
        source_keys = [source.source_key for source in self.sources]
        claim_keys = [claim.claim_key for claim in self.claims]
        if len(source_keys) != len(set(source_keys)):
            raise ValueError("Research source keys must be unique")
        if len(claim_keys) != len(set(claim_keys)):
            raise ValueError("Research claim keys must be unique")
        sources = {source.source_key: source for source in self.sources}
        for claim in self.claims:
            if len(claim.source_keys) != len(set(claim.source_keys)):
                raise ValueError("Research claim source keys must be unique")
            if any(source_key not in sources for source_key in claim.source_keys):
                raise ValueError("Research claim references an unknown source")
            if claim.provenance_type == "external_source":
                if not claim.source_keys or not any(
                    sources[source_key].source_type == "external_source"
                    for source_key in claim.source_keys
                ):
                    raise ValueError("External claims require linked external evidence")
        for finding in self.findings:
            if any(claim_key not in claim_keys for claim_key in finding.claim_keys):
                raise ValueError("Research finding references an unknown claim")
        return self


class ResearchRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    research_type: ResearchType
    objective: str
    questions: list[str]
    scope: str | None
    geography: str | None
    competitor_targets: list[str]
    audience_focus: str | None
    constraints: str | None
    user_context: str | None
    source_strategy_brief_id: str
    status: str
    created_at: datetime
    updated_at: datetime


class ResearchSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    source_key: str
    source_type: ProvenanceType
    title: str
    source_url: str | None
    publisher: str | None
    retrieved_at: datetime | None
    evidence_notes: str | None


class ResearchClaimRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    claim_key: str
    statement: str
    provenance_type: ProvenanceType
    confidence: ConfidenceLevel
    evidence_note: str | None
    source_ids: list[str]


class ResearchArtifactRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    product_id: str
    research_request_id: str
    source_strategy_brief_id: str
    source_task_id: str
    research_type: ResearchType
    revision: int
    status: str
    objective: str
    executive_summary: str
    findings: list[ResearchFindingContent]
    opportunities: list[str]
    risks: list[str]
    assumptions: list[str]
    unknowns: list[str]
    research_gaps: list[str]
    recommended_next_actions: list[str]
    generation_metadata: dict[str, object]
    provider_name: str
    created_at: datetime
    claims: list[ResearchClaimRead]
    sources: list[ResearchSourceRead]


class ResearchGenerationRead(BaseModel):
    request: ResearchRequestRead
    artifact: ResearchArtifactRead
