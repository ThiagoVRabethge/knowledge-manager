"""Persist pending AI workspace actions.

Revision ID: 20261205_0004
Revises: 20261205_0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261205_0004"
down_revision: str | None = "20261205_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "aichatmessage",
        sa.Column(
            "actions",
            sa.JSON(),
            server_default=sa.text("'[]'"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("aichatmessage", "actions")
