from sqlmodel import SQLModel


class AIGenerateResponse(SQLModel):
    text: str
