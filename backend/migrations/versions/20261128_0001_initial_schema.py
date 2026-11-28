"""Create the initial SQLModel schema.

Revision ID: 20261128_0001
Revises:
Create Date: 2026-11-28
"""

from alembic import op
from sqlmodel import SQLModel

from app.domain import models  # noqa: F401

revision = "20261128_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    SQLModel.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    SQLModel.metadata.drop_all(bind=op.get_bind())
