from sqlmodel import SQLModel


class ShareCreate(SQLModel):
    title: str
    url: str = ""
    text: str = ""
