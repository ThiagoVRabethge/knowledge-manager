from sqlmodel import SQLModel


class CollectionItemCreate(SQLModel):
    title: str
    url: str
    description: str = ""
