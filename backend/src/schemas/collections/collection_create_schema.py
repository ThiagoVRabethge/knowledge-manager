from sqlmodel import SQLModel


class CollectionCreate(SQLModel):
    name: str
