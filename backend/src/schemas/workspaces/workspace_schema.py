from datetime import datetime
from typing import Literal

from pydantic import field_validator, model_validator
from sqlmodel import SQLModel

WorkspaceSortOrder = Literal[
    "name_asc",
    "created_newest",
    "created_oldest",
    "updated_newest",
    "updated_oldest",
]


class WorkspaceName(SQLModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized or len(normalized) > 100:
            raise ValueError("Workspace name must contain between 1 and 100 characters")
        return normalized


class WorkspaceCreate(WorkspaceName):
    pass


class WorkspaceUpdate(SQLModel):
    name: str | None = None
    sort_order: WorkspaceSortOrder = "name_asc"

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Workspace name cannot be empty")
        normalized = value.strip()
        if not normalized or len(normalized) > 100:
            raise ValueError(
                "Workspace name must contain between 1 and 100 characters"
            )
        return normalized

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one workspace field must be updated")
        return self


class WorkspaceRead(SQLModel):
    id: str
    name: str
    sort_order: WorkspaceSortOrder = "name_asc"
    created_at: datetime
