from sqlmodel import SQLModel


class NoteTemplateUpdate(SQLModel):
    name: str | None = None
    content: str | None = None
