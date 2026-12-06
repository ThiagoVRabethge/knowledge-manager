from fastapi import HTTPException
from sqlmodel import Session, select

from src.domain.models import Workspace
from src.schemas.workspaces.workspace_schema import WorkspaceUpdate


def update_workspace_service(
    session: Session, workspace_id: str, user_id: str, data: WorkspaceUpdate
) -> Workspace:
    workspace = session.exec(
        select(Workspace).where(
            Workspace.id == workspace_id,
            Workspace.user_id == user_id,
        )
    ).first()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Espaço de trabalho não encontrado")

    updates = data.model_dump(exclude_unset=True)
    if "name" in updates:
        workspace.name = updates["name"]
    if "sort_order" in updates:
        workspace.sort_order = updates["sort_order"]
    session.add(workspace)
    session.commit()
    session.refresh(workspace)
    return workspace
