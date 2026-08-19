"""Create versioned SEO strategy artifacts.

Revision ID: 20260819_0006
Revises: 20260819_0005
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0006"
down_revision: str | Sequence[str] | None = "20260819_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "seo_strategies",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False),
        sa.Column("source_strategy_brief_id", sa.String(36), nullable=False),
        sa.Column("source_task_id", sa.String(36), nullable=False),
        sa.Column("created_by_user_id", sa.String(36), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("provider_name", sa.String(80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["source_strategy_brief_id"], ["strategy_briefs.id"]),
        sa.ForeignKeyConstraint(["source_task_id"], ["task_jobs.id"]),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.UniqueConstraint("product_id", "revision", name="uq_seo_strategies_product_revision"),
    )
    op.create_index("ix_seo_strategies_workspace_id", "seo_strategies", ["workspace_id"])
    op.create_index("ix_seo_strategies_product_id", "seo_strategies", ["product_id"])
    op.create_index(
        "ix_seo_strategies_source_strategy_brief_id",
        "seo_strategies",
        ["source_strategy_brief_id"],
    )
    op.create_index("ix_seo_strategies_source_task_id", "seo_strategies", ["source_task_id"])
    op.create_index(
        "ix_seo_strategies_created_by_user_id", "seo_strategies", ["created_by_user_id"]
    )


def downgrade() -> None:
    op.drop_table("seo_strategies")
