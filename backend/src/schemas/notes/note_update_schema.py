from sqlmodel import SQLModel


class NoteUpdate(SQLModel):
    title: str | None = None
    content: str | None = None
    folder_id: str | None = None
