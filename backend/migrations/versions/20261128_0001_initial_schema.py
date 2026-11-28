"""Create the initial SQLModel schema.

Revision ID: 20261128_0001
Revises:
Create Date: 2026-11-28
"""

import sqlalchemy as sa
from alembic import op

from src.domain import models  # noqa: F401

revision = "20261128_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column("github_access_token", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_email", "user", ["email"], unique=True)
    op.create_table(
        "folder",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("parent_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["parent_id"], ["folder.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_folder_name", "folder", ["name"], unique=False)
    op.create_index("ix_folder_parent_id", "folder", ["parent_id"], unique=False)
    op.create_index("ix_folder_user_id", "folder", ["user_id"], unique=False)
    op.create_table(
        "note",
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("content", sa.String(), nullable=False),
        sa.Column("folder_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["folder_id"], ["folder.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_note_folder_id", "note", ["folder_id"], unique=False)
    op.create_index("ix_note_title", "note", ["title"], unique=False)
    op.create_index("ix_note_user_id", "note", ["user_id"], unique=False)
    op.create_table(
        "collection",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_collection_name", "collection", ["name"], unique=False)
    op.create_index("ix_collection_user_id", "collection", ["user_id"], unique=False)
    op.create_table(
        "collectionitem",
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("url", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("collection_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["collection_id"], ["collection.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_collectionitem_collection_id",
        "collectionitem",
        ["collection_id"],
        unique=False,
    )
    op.create_index(
        "ix_collectionitem_title", "collectionitem", ["title"], unique=False
    )
    op.create_table(
        "notetemplate",
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("content", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["user.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_notetemplate_name", "notetemplate", ["name"], unique=False)
    op.create_index(
        "ix_notetemplate_user_id", "notetemplate", ["user_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_notetemplate_user_id", table_name="notetemplate")
    op.drop_index("ix_notetemplate_name", table_name="notetemplate")
    op.drop_table("notetemplate")
    op.drop_index("ix_collectionitem_title", table_name="collectionitem")
    op.drop_index("ix_collectionitem_collection_id", table_name="collectionitem")
    op.drop_table("collectionitem")
    op.drop_index("ix_collection_user_id", table_name="collection")
    op.drop_index("ix_collection_name", table_name="collection")
    op.drop_table("collection")
    op.drop_index("ix_note_user_id", table_name="note")
    op.drop_index("ix_note_title", table_name="note")
    op.drop_index("ix_note_folder_id", table_name="note")
    op.drop_table("note")
    op.drop_index("ix_folder_user_id", table_name="folder")
    op.drop_index("ix_folder_parent_id", table_name="folder")
    op.drop_index("ix_folder_name", table_name="folder")
    op.drop_table("folder")
    op.drop_index("ix_user_email", table_name="user")
    op.drop_table("user")
