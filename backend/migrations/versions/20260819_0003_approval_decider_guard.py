"""Record approval requesters for self-review prevention.

Revision ID: 20260819_0003
Revises: 20260819_0002
Create Date: 2026-08-19 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260819_0003"
down_revision: str | Sequence[str] | None = "20260819_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "approval_requests",
        sa.Column("requested_by_user_id", sa.String(length=36), nullable=False),
    )
    op.create_foreign_key(
        "fk_approval_requests_requested_by_user",
        "approval_requests",
        "users",
        ["requested_by_user_id"],
        ["id"],
    )
    op.create_index(
        "ix_approval_requests_requested_by_user_id",
        "approval_requests",
        ["requested_by_user_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_approval_requests_requested_by_user_id", table_name="approval_requests")
    op.drop_constraint(
        "fk_approval_requests_requested_by_user",
        "approval_requests",
        type_="foreignkey",
    )
    op.drop_column("approval_requests", "requested_by_user_id")
