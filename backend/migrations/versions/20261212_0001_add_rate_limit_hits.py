"""Add persistent rate limit hits.

Revision ID: 20261212_0001
Revises: 20261206_0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261212_0001"
down_revision: str | None = "20261206_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ratelimithit",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("key", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ratelimithit_key", "ratelimithit", ["key"])
    op.create_index("ix_ratelimithit_created_at", "ratelimithit", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_ratelimithit_created_at", table_name="ratelimithit")
    op.drop_index("ix_ratelimithit_key", table_name="ratelimithit")
    op.drop_table("ratelimithit")
