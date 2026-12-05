from sqlmodel import Session

from src.domain.models import Workspace
from src.schemas.workspaces.workspace_schema import WorkspaceUpdate
from src.services.workspaces.update_workspace_service import (
    update_workspace_service,
)


def update_workspace_controller(
    session: Session, workspace_id: str, data: WorkspaceUpdate, user_id: str
) -> Workspace:
    return update_workspace_service(session, workspace_id, user_id, data.name)
