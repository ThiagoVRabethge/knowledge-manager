from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.workspaces.delete_workspace_controller import (
    delete_workspace_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.delete("/{workspace_id}")
def delete_workspace_route(
    workspace_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> dict[str, bool]:
    delete_workspace_controller(session, workspace_id, user.id)
    return {"ok": True}
