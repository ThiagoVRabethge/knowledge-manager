from sqlmodel import Session

from src.domain.models import Workspace
from src.schemas.workspaces.workspace_schema import WorkspaceCreate
from src.services.workspaces.create_workspace_service import (
    create_workspace_service,
)


def create_workspace_controller(
    session: Session, data: WorkspaceCreate, user_id: str
) -> Workspace:
    return create_workspace_service(session, user_id, data.name)
