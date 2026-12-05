"""Rename boxes as workspaces.

Revision ID: 20261205_0002
Revises: 20261205_0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261205_0002"
down_revision: str | None = "20261205_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

WORKSPACE_SCOPED_TABLES = (
    "folder",
    "note",
    "noteimage",
    "collection",
    "collectionitem",
    "notetemplate",
)


def upgrade() -> None:
    op.drop_index("ix_box_name", table_name="box")
    op.drop_index("ix_box_user_id", table_name="box")
    for table in WORKSPACE_SCOPED_TABLES:
        op.drop_index(f"ix_{table}_box_id", table_name=table)

    op.rename_table("box", "workspace")
    for table in WORKSPACE_SCOPED_TABLES:
        op.alter_column(
            table,
            "box_id",
            new_column_name="workspace_id",
            existing_type=sa.String(),
        )

    op.execute(
        sa.text(
            "UPDATE workspace SET name = 'Meu espaço de trabalho' "
            "WHERE name = 'Meu espaço' "
            "AND id = (SELECT initial.id FROM workspace AS initial "
            "WHERE initial.user_id = workspace.user_id "
            "ORDER BY initial.created_at, initial.id LIMIT 1)"
        )
    )

    op.create_index("ix_workspace_name", "workspace", ["name"], unique=False)
    op.create_index("ix_workspace_user_id", "workspace", ["user_id"], unique=False)
    for table in WORKSPACE_SCOPED_TABLES:
        op.create_index(
            f"ix_{table}_workspace_id", table, ["workspace_id"], unique=False
        )


def downgrade() -> None:
    op.execute(
        sa.text(
            "UPDATE workspace SET name = 'Meu espaço' "
            "WHERE name = 'Meu espaço de trabalho' "
            "AND id = (SELECT initial.id FROM workspace AS initial "
            "WHERE initial.user_id = workspace.user_id "
            "ORDER BY initial.created_at, initial.id LIMIT 1)"
        )
    )
    op.drop_index("ix_workspace_name", table_name="workspace")
    op.drop_index("ix_workspace_user_id", table_name="workspace")
    for table in WORKSPACE_SCOPED_TABLES:
        op.drop_index(f"ix_{table}_workspace_id", table_name=table)

    for table in WORKSPACE_SCOPED_TABLES:
        op.alter_column(
            table,
            "workspace_id",
            new_column_name="box_id",
            existing_type=sa.String(),
        )
    op.rename_table("workspace", "box")

    op.create_index("ix_box_name", "box", ["name"], unique=False)
    op.create_index("ix_box_user_id", "box", ["user_id"], unique=False)
    for table in WORKSPACE_SCOPED_TABLES:
        op.create_index(f"ix_{table}_box_id", table, ["box_id"], unique=False)
