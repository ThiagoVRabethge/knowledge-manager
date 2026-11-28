from datetime import datetime

from sqlmodel import SQLModel


class CollectionRead(SQLModel):
    id: str
    name: str
    user_id: str
    created_at: datetime
    updated_at: datetime
