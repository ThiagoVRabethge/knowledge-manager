from sqlmodel import SQLModel


class FolderUpdate(SQLModel):
    name: str | None = None
    parent_id: str | None = None
