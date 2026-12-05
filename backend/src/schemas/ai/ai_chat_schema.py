from datetime import datetime

from pydantic import Field, field_validator, model_validator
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


class AIChatSaveNoteCreate(SQLModel):
    title: str = Field(min_length=1, max_length=200)
    folder_id: str | None = None
    new_path: str | None = Field(default=None, max_length=1000)
    backlink_note_ids: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("O título da nota não pode estar vazio")
        if "\n" in normalized or "\r" in normalized:
            raise ValueError("O título deve ocupar uma única linha")
        return normalized

    @field_validator("folder_id")
    @classmethod
    def normalize_folder_id(cls, value: str | None) -> str | None:
        normalized = value.strip() if value else None
        return normalized or None

    @field_validator("new_path")
    @classmethod
    def normalize_new_path(cls, value: str | None) -> str | None:
        normalized = value.strip() if value else None
        return normalized or None

    @field_validator("backlink_note_ids")
    @classmethod
    def validate_backlink_note_ids(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Uma nota só pode ser selecionada uma vez")
        return value

    @model_validator(mode="after")
    def validate_destination(self):
        if self.folder_id and self.new_path:
            raise ValueError("Escolha uma pasta existente ou um novo caminho")
        return self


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
