from sqlmodel import SQLModel


class CollectionUpdate(SQLModel):
    name: str | None = None
