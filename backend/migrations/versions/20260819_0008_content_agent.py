"""Persist typed Content Agent requests, briefs, and reviewable drafts.

Revision ID: 20260819_0008
Revises: 20260819_0007
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0008"
down_revision: str | Sequence[str] | None = "20260819_0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "content_requests",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("requested_by_user_id", sa.String(36), nullable=False),
        sa.Column("content_type", sa.String(80), nullable=False),
        sa.Column("objective", sa.Text(), nullable=False),
        sa.Column("topic", sa.String(500), nullable=False),
        sa.Column("target_audience", sa.Text(), nullable=True),
        sa.Column("target_keyword", sa.String(500), nullable=True),
        sa.Column("search_intent", sa.String(160), nullable=True),
        sa.Column("desired_call_to_action", sa.Text(), nullable=True),
        sa.Column("instructions", sa.Text(), nullable=True),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("source_seo_strategy_id", sa.String(36), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["requested_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
        sa.ForeignKeyConstraint(["source_seo_strategy_id"], ["seo_strategies.id"]),
    )
    op.create_index("ix_content_requests_workspace_id", "content_requests", ["workspace_id"])
    op.create_index("ix_content_requests_product_id", "content_requests", ["product_id"])
    op.create_index(
        "ix_content_requests_requested_by_user_id", "content_requests", ["requested_by_user_id"]
    )
    op.create_index(
        "ix_content_requests_source_strategy_brief_id",
        "content_requests",
        ["source_strategy_brief_id"],
    )
    op.create_index(
        "ix_content_requests_source_seo_strategy_id",
        "content_requests",
        ["source_seo_strategy_id"],
    )
    op.create_index("ix_content_requests_status", "content_requests", ["status"])

    op.create_table(
        "content_briefs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("content_request_id", sa.String(36), nullable=False),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("source_seo_strategy_id", sa.String(36), nullable=False),
        sa.Column("source_task_id", sa.String(36), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("provider_name", sa.String(80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["content_request_id"], ["content_requests.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
        sa.ForeignKeyConstraint(["source_seo_strategy_id"], ["seo_strategies.id"]),
        sa.ForeignKeyConstraint(["source_task_id"], ["task_jobs.id"]),
    )
    op.create_index("ix_content_briefs_workspace_id", "content_briefs", ["workspace_id"])
    op.create_index("ix_content_briefs_product_id", "content_briefs", ["product_id"])
    op.create_index(
        "ix_content_briefs_content_request_id", "content_briefs", ["content_request_id"]
    )
    op.create_index(
        "ix_content_briefs_source_strategy_brief_id",
        "content_briefs",
        ["source_strategy_brief_id"],
    )
    op.create_index(
        "ix_content_briefs_source_seo_strategy_id", "content_briefs", ["source_seo_strategy_id"]
    )
    op.create_index("ix_content_briefs_source_task_id", "content_briefs", ["source_task_id"])

    op.create_table(
        "content_drafts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("content_request_id", sa.String(36), nullable=False),
        sa.Column("content_brief_id", sa.String(36), nullable=False),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("source_seo_strategy_id", sa.String(36), nullable=False),
        sa.Column("source_task_id", sa.String(36), nullable=False),
        sa.Column("created_by_user_id", sa.String(36), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("sections", sa.JSON(), nullable=False),
        sa.Column("call_to_action", sa.Text(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("provider_name", sa.String(80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["content_request_id"], ["content_requests.id"]),
        sa.ForeignKeyConstraint(["content_brief_id"], ["content_briefs.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
        sa.ForeignKeyConstraint(["source_seo_strategy_id"], ["seo_strategies.id"]),
        sa.ForeignKeyConstraint(["source_task_id"], ["task_jobs.id"]),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.UniqueConstraint("product_id", "revision", name="uq_content_drafts_product_revision"),
    )
    op.create_index("ix_content_drafts_workspace_id", "content_drafts", ["workspace_id"])
    op.create_index("ix_content_drafts_product_id", "content_drafts", ["product_id"])
    op.create_index(
        "ix_content_drafts_content_request_id", "content_drafts", ["content_request_id"]
    )
    op.create_index("ix_content_drafts_content_brief_id", "content_drafts", ["content_brief_id"])
    op.create_index(
        "ix_content_drafts_source_strategy_brief_id",
        "content_drafts",
        ["source_strategy_brief_id"],
    )
    op.create_index(
        "ix_content_drafts_source_seo_strategy_id", "content_drafts", ["source_seo_strategy_id"]
    )
    op.create_index("ix_content_drafts_source_task_id", "content_drafts", ["source_task_id"])
    op.create_index(
        "ix_content_drafts_created_by_user_id", "content_drafts", ["created_by_user_id"]
    )
    op.create_index("ix_content_drafts_status", "content_drafts", ["status"])


def downgrade() -> None:
    op.drop_table("content_drafts")
    op.drop_table("content_briefs")
    op.drop_table("content_requests")
