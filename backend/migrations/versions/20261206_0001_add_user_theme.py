"""Persist user theme preferences.

Revision ID: 20261206_0001
Revises: 20261205_0004
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261206_0001"
down_revision: str | None = "20261205_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("user", sa.Column("theme", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("user", "theme")
