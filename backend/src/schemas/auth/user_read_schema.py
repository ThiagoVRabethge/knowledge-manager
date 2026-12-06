from datetime import datetime

from pydantic import field_validator
from sqlmodel import Field, SQLModel

from src.schemas.auth.theme_schema import UserTheme


class UserRead(SQLModel):
    id: str
    email: str
    created_at: datetime
    theme: UserTheme = Field(default_factory=UserTheme)

    @field_validator("theme", mode="before")
    @classmethod
    def default_theme_for_existing_users(cls, value):
        return value if value is not None else UserTheme()
