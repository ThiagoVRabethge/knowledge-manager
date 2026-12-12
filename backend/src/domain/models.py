import uuid
from datetime import UTC, datetime
from typing import Optional

from sqlalchemy import JSON
from sqlmodel import Field, Relationship, SQLModel


def generate_uuid() -> str:
    return str(uuid.uuid4())


class User(SQLModel, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    github_access_token: str | None = Field(default=None, nullable=True)
    theme: dict[str, str] | None = Field(default=None, sa_type=JSON)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Workspace(SQLModel, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    name: str = Field(index=True)
    sort_order: str = Field(default="name_asc", max_length=32)
    user_id: str = Field(foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class FolderBase(SQLModel):
    name: str = Field(index=True)
    parent_id: str | None = Field(default=None, foreign_key="folder.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Folder(FolderBase, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    notes: list["Note"] = Relationship(back_populates="folder")
    parent: Optional["Folder"] = Relationship(
        back_populates="children", sa_relationship_kwargs={"remote_side": "Folder.id"}
    )
    children: list["Folder"] = Relationship(back_populates="parent")


class NoteBase(SQLModel):
    title: str = Field(index=True)
    content: str = Field(default="")
    folder_id: str | None = Field(default=None, foreign_key="folder.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Note(NoteBase, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    folder: Folder | None = Relationship(back_populates="notes")
    images: list["NoteImage"] = Relationship(back_populates="note")


class NoteImage(SQLModel, table=True):
    """Image associated with a note."""

    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    note_id: str = Field(foreign_key="note.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    filename: str = Field(index=True)
    original_filename: str
    content_type: str
    size: int
    data: str = Field(default="", nullable=False)  # Base64 encoded image data
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    note: Note | None = Relationship(back_populates="images")


class CollectionBase(SQLModel):
    name: str = Field(index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Collection(CollectionBase, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    items: list["CollectionItem"] = Relationship(back_populates="collection")


class CollectionItemBase(SQLModel):
    title: str = Field(index=True)
    url: str
    description: str = Field(default="")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CollectionItem(CollectionItemBase, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    collection_id: str = Field(foreign_key="collection.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    collection: Collection | None = Relationship(back_populates="items")


class NoteTemplateBase(SQLModel):
    name: str = Field(index=True)
    content: str = Field(default="")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class NoteTemplate(NoteTemplateBase, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)


class AIChat(SQLModel, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    title: str = Field(default="Nova conversa")
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AIChatMessage(SQLModel, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    chat_id: str = Field(foreign_key="aichat.id", index=True)
    user_id: str = Field(foreign_key="user.id", index=True)
    workspace_id: str = Field(foreign_key="workspace.id", index=True)
    role: str
    content: str
    actions: list[dict] = Field(default_factory=list, sa_type=JSON)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class RateLimitHit(SQLModel, table=True):
    id: str | None = Field(default_factory=generate_uuid, primary_key=True)
    key: str = Field(index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), index=True)


# Allowed image MIME types for upload
ALLOWED_IMAGE_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/webp",
}

# Maximum file size per image: 10MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024
