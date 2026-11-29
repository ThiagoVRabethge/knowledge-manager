from datetime import datetime

from sqlmodel import Field, SQLModel

from src.schemas.notes.note_image_read_schema import NoteImageRead


class NoteRead(SQLModel):
    id: str
    title: str
    content: str
    folder_id: str | None = None
    user_id: str
    created_at: datetime
    updated_at: datetime
    images: list[NoteImageRead] = Field(default_factory=list)
