from fastapi import HTTPException
from sqlmodel import Session, select

from src.domain.models import Workspace


def update_workspace_service(
    session: Session, workspace_id: str, user_id: str, name: str
) -> Workspace:
    workspace = session.exec(
        select(Workspace).where(
            Workspace.id == workspace_id,
            Workspace.user_id == user_id,
        )
    ).first()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Espaço de trabalho não encontrado")

    workspace.name = name
    session.add(workspace)
    session.commit()
    session.refresh(workspace)
    return workspace
