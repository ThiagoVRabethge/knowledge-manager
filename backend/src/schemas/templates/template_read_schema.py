from datetime import datetime

from sqlmodel import SQLModel


class NoteTemplateRead(SQLModel):
    id: str
    name: str
    content: str
    user_id: str
    created_at: datetime
    updated_at: datetime
