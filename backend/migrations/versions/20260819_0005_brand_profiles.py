"""Create product brand profiles.

Revision ID: 20260819_0005
Revises: 20260819_0004
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0005"
down_revision: str | Sequence[str] | None = "20260819_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "brand_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(36), nullable=False, unique=True),
        sa.Column("brand_name", sa.String(160), nullable=False),
        sa.Column("positioning", sa.Text(), nullable=False),
        sa.Column("voice", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
    )
    op.create_index("ix_brand_profiles_workspace_id", "brand_profiles", ["workspace_id"])
    op.create_index("ix_brand_profiles_product_id", "brand_profiles", ["product_id"])


def downgrade() -> None:
    op.drop_table("brand_profiles")
