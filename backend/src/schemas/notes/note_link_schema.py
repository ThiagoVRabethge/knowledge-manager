from sqlmodel import SQLModel


class NoteLink(SQLModel):
    id: str
    title: str
