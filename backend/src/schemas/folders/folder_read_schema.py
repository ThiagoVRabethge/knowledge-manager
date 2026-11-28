from datetime import datetime

from sqlmodel import SQLModel


class FolderRead(SQLModel):
    id: str
    name: str
    parent_id: str | None = None
    user_id: str
    created_at: datetime
    updated_at: datetime
