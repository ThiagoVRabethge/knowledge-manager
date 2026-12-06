"""Persist workspace sorting preference.

Revision ID: 20261206_0002
Revises: 20261206_0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261206_0002"
down_revision: str | None = "20261206_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "workspace",
        sa.Column(
            "sort_order",
            sa.String(length=32),
            nullable=False,
            server_default="name_asc",
        ),
    )


def downgrade() -> None:
    op.drop_column("workspace", "sort_order")
