from sqlmodel import SQLModel


class CollectionItemUpdate(SQLModel):
    title: str | None = None
    url: str | None = None
    description: str | None = None
