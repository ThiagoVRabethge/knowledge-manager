from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.workspaces.create_workspace_controller import (
    create_workspace_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.workspaces.workspace_schema import WorkspaceCreate, WorkspaceRead

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.post("", response_model=WorkspaceRead)
def create_workspace_route(
    data: WorkspaceCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> WorkspaceRead:
    return create_workspace_controller(session, data, user.id)
