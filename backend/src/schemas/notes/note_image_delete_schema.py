from sqlmodel import SQLModel


class NoteImageDelete(SQLModel):
    image_id: str