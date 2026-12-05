"""Add isolated boxes for user workspaces.

Revision ID: 20261205_0001
Revises: add_noteimage_data_column
"""

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision: str = "20261205_0001"
down_revision: str | None = "add_noteimage_data_column"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

BOX_SCOPED_TABLES = (
    "folder",
    "note",
    "noteimage",
    "collection",
    "collectionitem",
    "notetemplate",
)


def upgrade() -> None:
    op.create_table(
        "box",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_box_name", "box", ["name"], unique=False)
    op.create_index("ix_box_user_id", "box", ["user_id"], unique=False)

    for table in BOX_SCOPED_TABLES:
        op.add_column(table, sa.Column("box_id", sa.String(), nullable=True))

    connection = op.get_bind()
    boxes_by_user: dict[str, str] = {}
    for user_id in connection.execute(sa.text('SELECT id FROM "user"')).scalars():
        box_id = str(uuid.uuid4())
        boxes_by_user[user_id] = box_id
        connection.execute(
            sa.text(
                "INSERT INTO box (id, name, user_id, created_at) "
                "VALUES (:id, :name, :user_id, :created_at)"
            ),
            {
                "id": box_id,
                "name": "Meu espaço",
                "user_id": user_id,
                "created_at": datetime.now(UTC),
            },
        )

    for table in ("folder", "note", "collection", "notetemplate"):
        for user_id, box_id in boxes_by_user.items():
            connection.execute(
                sa.text(
                    f"UPDATE {table} SET box_id = :box_id WHERE user_id = :user_id"
                ),
                {"box_id": box_id, "user_id": user_id},
            )

    connection.execute(
        sa.text(
            "UPDATE noteimage SET box_id = "
            "(SELECT note.box_id FROM note WHERE note.id = noteimage.note_id)"
        )
    )
    connection.execute(
        sa.text(
            "UPDATE collectionitem SET box_id = "
            "(SELECT collection.box_id FROM collection "
            "WHERE collection.id = collectionitem.collection_id)"
        )
    )

    for table in BOX_SCOPED_TABLES:
        with op.batch_alter_table(table) as batch_op:
            batch_op.alter_column("box_id", existing_type=sa.String(), nullable=False)
            batch_op.create_foreign_key(
                f"fk_{table}_box_id_box", "box", ["box_id"], ["id"]
            )
        op.create_index(f"ix_{table}_box_id", table, ["box_id"], unique=False)


def downgrade() -> None:
    for table in reversed(BOX_SCOPED_TABLES):
        op.drop_index(f"ix_{table}_box_id", table_name=table)
        with op.batch_alter_table(table) as batch_op:
            batch_op.drop_constraint(f"fk_{table}_box_id_box", type_="foreignkey")
            batch_op.drop_column("box_id")

    op.drop_index("ix_box_user_id", table_name="box")
    op.drop_index("ix_box_name", table_name="box")
    op.drop_table("box")
