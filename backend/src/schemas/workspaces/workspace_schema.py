from datetime import datetime

from pydantic import field_validator
from sqlmodel import SQLModel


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


class WorkspaceUpdate(WorkspaceName):
    pass


class WorkspaceRead(SQLModel):
    id: str
    name: str
    created_at: datetime
