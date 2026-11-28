from sqlmodel import SQLModel


class FolderCreate(SQLModel):
    name: str
    parent_id: str | None = None
