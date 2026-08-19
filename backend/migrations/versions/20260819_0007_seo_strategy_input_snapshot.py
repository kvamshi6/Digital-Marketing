"""Persist SEO generation input snapshots.

Revision ID: 20260819_0007
Revises: 20260819_0006
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0007"
down_revision: str | Sequence[str] | None = "20260819_0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "seo_strategies",
        sa.Column(
            "input_snapshot",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
    )
    op.alter_column("seo_strategies", "input_snapshot", server_default=None)


def downgrade() -> None:
    op.drop_column("seo_strategies", "input_snapshot")
