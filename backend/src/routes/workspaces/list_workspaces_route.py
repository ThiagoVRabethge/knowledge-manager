from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.workspaces.list_workspaces_controller import (
    list_workspaces_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.workspaces.workspace_schema import WorkspaceRead

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.get("", response_model=list[WorkspaceRead])
def list_workspaces_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[WorkspaceRead]:
    return list_workspaces_controller(session, user.id)
