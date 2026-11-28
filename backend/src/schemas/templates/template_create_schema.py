from sqlmodel import SQLModel


class NoteTemplateCreate(SQLModel):
    name: str
    content: str = ""
