from datetime import datetime

from pydantic import Field, field_validator
from sqlmodel import SQLModel

from src.schemas.ai.ai_action_schema import AIChatActionRead


class AIChatMessageCreate(SQLModel):
    content: str = Field(min_length=1, max_length=8000)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("A mensagem não pode estar vazia")
        return normalized


class AIChatMessageRead(SQLModel):
    id: str
    role: str
    content: str
    actions: list[AIChatActionRead] = Field(default_factory=list)
    created_at: datetime


class AIChatRead(SQLModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class AIChatDetail(AIChatRead):
    messages: list[AIChatMessageRead] = Field(default_factory=list)
