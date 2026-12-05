from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.workspaces.update_workspace_controller import (
    update_workspace_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.workspaces.workspace_schema import WorkspaceRead, WorkspaceUpdate

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.patch("/{workspace_id}", response_model=WorkspaceRead)
def update_workspace_route(
    workspace_id: str,
    data: WorkspaceUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> WorkspaceRead:
    return update_workspace_controller(session, workspace_id, data, user.id)
