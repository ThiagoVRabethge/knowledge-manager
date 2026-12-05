from fastapi import Depends, HTTPException, Request
from sqlmodel import Session, select

from src.domain.models import User, Workspace
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.services.workspaces.list_workspaces_service import list_workspaces_service


def get_current_workspace(
    request: Request,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Workspace:
    workspace_id = request.headers.get("X-Workspace-ID") or request.query_params.get(
        "workspace_id"
    )
    if workspace_id:
        workspace = session.exec(
            select(Workspace).where(
                Workspace.id == workspace_id,
                Workspace.user_id == user.id,
            )
        ).first()
        if workspace is None:
            raise HTTPException(status_code=404, detail="Workspace not found")
    else:
        workspace = list_workspaces_service(session, user.id)[0]

    session.info["workspace_id"] = workspace.id
    return workspace
