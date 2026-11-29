from datetime import datetime

from sqlmodel import SQLModel


class NoteImageRead(SQLModel):
    id: str
    note_id: str
    filename: str
    original_filename: str
    content_type: str
    size: int
    created_at: datetime