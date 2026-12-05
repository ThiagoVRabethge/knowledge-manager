from typing import Literal

from pydantic import ConfigDict, Field, field_validator, model_validator
from sqlmodel import SQLModel


class AIActionBase(SQLModel):
    model_config = ConfigDict(extra="forbid")


class CreateNoteAction(AIActionBase):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(default="", max_length=50000)
    folder_id: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("O título da nota não pode estar vazio")
        return normalized


class CreateFolderAction(AIActionBase):
    name: str = Field(min_length=1, max_length=100)
    parent_id: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("O nome da pasta não pode estar vazio")
        return normalized


class UpdateNoteAction(AIActionBase):
    note_id: str
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, max_length=50000)
    folder_id: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("O título da nota não pode estar vazio")
        return normalized

    @model_validator(mode="after")
    def require_changes(self) -> "UpdateNoteAction":
        if not {"title", "content", "folder_id"}.intersection(self.model_fields_set):
            raise ValueError("A alteração precisa informar ao menos um campo")
        if ("title" in self.model_fields_set and self.title is None) or (
            "content" in self.model_fields_set and self.content is None
        ):
            raise ValueError("Título e conteúdo precisam ser valores válidos")
        return self


class UpdateFolderAction(AIActionBase):
    folder_id: str
    name: str | None = Field(default=None, min_length=1, max_length=100)
    parent_id: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("O nome da pasta não pode estar vazio")
        return normalized

    @model_validator(mode="after")
    def require_changes(self) -> "UpdateFolderAction":
        if not {"name", "parent_id"}.intersection(self.model_fields_set):
            raise ValueError("A alteração precisa informar ao menos um campo")
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("O nome da pasta precisa ser válido")
        return self


class AIChatActionRead(SQLModel):
    id: str
    kind: Literal["create_note", "create_folder", "update_note", "update_folder"]
    arguments: dict
    status: Literal["pending", "approved", "rejected"]
    target: str | None = None
    location: str | None = None
    current: dict | None = None
    current_location: str | None = None
    result_id: str | None = None
