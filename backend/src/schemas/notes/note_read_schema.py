from datetime import datetime

from sqlmodel import SQLModel


class NoteRead(SQLModel):
    id: str
    title: str
    content: str
    folder_id: str | None = None
    user_id: str
    created_at: datetime
    updated_at: datetime
