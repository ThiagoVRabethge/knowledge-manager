from typing import Literal

from pydantic import Field, field_validator
from sqlmodel import SQLModel


class UserTheme(SQLModel):
    name: str = Field(default="Meu tema", max_length=40)
    font_family: Literal["system", "sans", "serif", "mono"] = "system"
    accent_color: str = Field(default="#8b5cf6", pattern=r"^#[0-9A-Fa-f]{6}$")
    background_color: str = Field(default="#0b0b0b", pattern=r"^#[0-9A-Fa-f]{6}$")
    surface_color: str = Field(default="#101010", pattern=r"^#[0-9A-Fa-f]{6}$")
    text_color: str = Field(default="#f5f5f5", pattern=r"^#[0-9A-Fa-f]{6}$")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("O nome do tema não pode ficar vazio.")
        return normalized
