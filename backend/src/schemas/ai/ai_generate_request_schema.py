from sqlmodel import SQLModel


class AIGenerateRequest(SQLModel):
    prompt: str
    context: str = ""
