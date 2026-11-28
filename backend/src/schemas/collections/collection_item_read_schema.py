from datetime import datetime

from sqlmodel import SQLModel


class CollectionItemRead(SQLModel):
    id: str
    title: str
    url: str
    description: str
    collection_id: str
    created_at: datetime
    updated_at: datetime
