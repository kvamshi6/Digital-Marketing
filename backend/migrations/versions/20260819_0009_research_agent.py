"""Persist source-aware Research Agent requests, artifacts, claims, and evidence.

Revision ID: 20260819_0009
Revises: 20260819_0008
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0009"
down_revision: str | Sequence[str] | None = "20260819_0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "research_requests",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("requested_by_user_id", sa.String(36), nullable=False),
        sa.Column("research_type", sa.String(80), nullable=False),
        sa.Column("objective", sa.Text(), nullable=False),
        sa.Column("questions", sa.JSON(), nullable=False),
        sa.Column("scope", sa.Text(), nullable=True),
        sa.Column("geography", sa.String(500), nullable=True),
        sa.Column("competitor_targets", sa.JSON(), nullable=False),
        sa.Column("audience_focus", sa.Text(), nullable=True),
        sa.Column("constraints", sa.Text(), nullable=True),
        sa.Column("user_context", sa.Text(), nullable=True),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["requested_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
    )
    op.create_index("ix_research_requests_workspace_id", "research_requests", ["workspace_id"])
    op.create_index("ix_research_requests_product_id", "research_requests", ["product_id"])
    op.create_index(
        "ix_research_requests_requested_by_user_id", "research_requests", ["requested_by_user_id"]
    )
    op.create_index("ix_research_requests_research_type", "research_requests", ["research_type"])
    op.create_index(
        "ix_research_requests_source_strategy_brief_id",
        "research_requests",
        ["source_strategy_brief_id"],
    )
    op.create_index("ix_research_requests_status", "research_requests", ["status"])

    op.create_table(
        "research_artifacts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("research_request_id", sa.String(36), nullable=False),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("source_task_id", sa.String(36), nullable=False),
        sa.Column("created_by_user_id", sa.String(36), nullable=False),
        sa.Column("research_type", sa.String(80), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("objective", sa.Text(), nullable=False),
        sa.Column("executive_summary", sa.Text(), nullable=False),
        sa.Column("findings", sa.JSON(), nullable=False),
        sa.Column("opportunities", sa.JSON(), nullable=False),
        sa.Column("risks", sa.JSON(), nullable=False),
        sa.Column("assumptions", sa.JSON(), nullable=False),
        sa.Column("unknowns", sa.JSON(), nullable=False),
        sa.Column("research_gaps", sa.JSON(), nullable=False),
        sa.Column("recommended_next_actions", sa.JSON(), nullable=False),
        sa.Column("generation_metadata", sa.JSON(), nullable=False),
        sa.Column("provider_name", sa.String(80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["research_request_id"], ["research_requests.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
        sa.ForeignKeyConstraint(["source_task_id"], ["task_jobs.id"]),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.UniqueConstraint(
            "product_id",
            "research_type",
            "revision",
            name="uq_research_artifacts_product_type_revision",
        ),
    )
    op.create_index("ix_research_artifacts_workspace_id", "research_artifacts", ["workspace_id"])
    op.create_index("ix_research_artifacts_product_id", "research_artifacts", ["product_id"])
    op.create_index(
        "ix_research_artifacts_research_request_id", "research_artifacts", ["research_request_id"]
    )
    op.create_index(
        "ix_research_artifacts_source_strategy_brief_id",
        "research_artifacts",
        ["source_strategy_brief_id"],
    )
    op.create_index(
        "ix_research_artifacts_source_task_id", "research_artifacts", ["source_task_id"]
    )
    op.create_index(
        "ix_research_artifacts_created_by_user_id", "research_artifacts", ["created_by_user_id"]
    )
    op.create_index(
        "ix_research_artifacts_research_type", "research_artifacts", ["research_type"]
    )
    op.create_index("ix_research_artifacts_status", "research_artifacts", ["status"])

    op.create_table(
        "research_sources",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("research_artifact_id", sa.String(36), nullable=False),
        sa.Column("source_key", sa.String(120), nullable=False),
        sa.Column("source_type", sa.String(80), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("source_url", sa.String(2048), nullable=True),
        sa.Column("publisher", sa.String(500), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("evidence_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["research_artifact_id"], ["research_artifacts.id"]),
        sa.UniqueConstraint(
            "research_artifact_id", "source_key", name="uq_research_sources_artifact_key"
        ),
    )
    op.create_index("ix_research_sources_workspace_id", "research_sources", ["workspace_id"])
    op.create_index("ix_research_sources_product_id", "research_sources", ["product_id"])
    op.create_index(
        "ix_research_sources_research_artifact_id", "research_sources", ["research_artifact_id"]
    )
    op.create_index("ix_research_sources_source_type", "research_sources", ["source_type"])

    op.create_table(
        "research_claims",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("research_artifact_id", sa.String(36), nullable=False),
        sa.Column("claim_key", sa.String(120), nullable=False),
        sa.Column("statement", sa.Text(), nullable=False),
        sa.Column("provenance_type", sa.String(80), nullable=False),
        sa.Column("confidence", sa.String(32), nullable=False),
        sa.Column("evidence_note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["research_artifact_id"], ["research_artifacts.id"]),
        sa.UniqueConstraint(
            "research_artifact_id", "claim_key", name="uq_research_claims_artifact_key"
        ),
    )
    op.create_index("ix_research_claims_workspace_id", "research_claims", ["workspace_id"])
    op.create_index("ix_research_claims_product_id", "research_claims", ["product_id"])
    op.create_index(
        "ix_research_claims_research_artifact_id", "research_claims", ["research_artifact_id"]
    )
    op.create_index(
        "ix_research_claims_provenance_type", "research_claims", ["provenance_type"]
    )

    op.create_table(
        "research_claim_evidence",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("research_claim_id", sa.String(36), nullable=False),
        sa.Column("research_source_id", sa.String(36), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["research_claim_id"], ["research_claims.id"]),
        sa.ForeignKeyConstraint(["research_source_id"], ["research_sources.id"]),
        sa.UniqueConstraint(
            "research_claim_id", "research_source_id", name="uq_research_claim_evidence"
        ),
    )
    op.create_index(
        "ix_research_claim_evidence_research_claim_id",
        "research_claim_evidence",
        ["research_claim_id"],
    )
    op.create_index(
        "ix_research_claim_evidence_research_source_id",
        "research_claim_evidence",
        ["research_source_id"],
    )


def downgrade() -> None:
    op.drop_table("research_claim_evidence")
    op.drop_table("research_claims")
    op.drop_table("research_sources")
    op.drop_table("research_artifacts")
    op.drop_table("research_requests")
