"""Add workspace-scoped AI chats.

Revision ID: 20261205_0003
Revises: 20261205_0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261205_0003"
down_revision: str | None = "20261205_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "aichat",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("workspace_id", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspace.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_aichat_user_id", "aichat", ["user_id"], unique=False)
    op.create_index(
        "ix_aichat_workspace_id", "aichat", ["workspace_id"], unique=False
    )
    op.create_table(
        "aichatmessage",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("chat_id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("workspace_id", sa.String(), nullable=False),
        sa.Column("role", sa.String(), nullable=False),
        sa.Column("content", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["chat_id"], ["aichat.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspace.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_aichatmessage_chat_id", "aichatmessage", ["chat_id"], unique=False
    )
    op.create_index(
        "ix_aichatmessage_user_id", "aichatmessage", ["user_id"], unique=False
    )
    op.create_index(
        "ix_aichatmessage_workspace_id",
        "aichatmessage",
        ["workspace_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_aichatmessage_workspace_id", table_name="aichatmessage")
    op.drop_index("ix_aichatmessage_user_id", table_name="aichatmessage")
    op.drop_index("ix_aichatmessage_chat_id", table_name="aichatmessage")
    op.drop_table("aichatmessage")
    op.drop_index("ix_aichat_workspace_id", table_name="aichat")
    op.drop_index("ix_aichat_user_id", table_name="aichat")
    op.drop_table("aichat")
