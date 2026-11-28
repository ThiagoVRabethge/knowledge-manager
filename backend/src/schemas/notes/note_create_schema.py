from sqlmodel import SQLModel


class NoteCreate(SQLModel):
    title: str
    content: str = ""
    folder_id: str | None = None
