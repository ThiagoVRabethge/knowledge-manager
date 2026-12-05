from sqlmodel import Session, select

from src.domain.models import Workspace


def list_workspaces_service(session: Session, user_id: str) -> list[Workspace]:
    workspaces = list(
        session.exec(
            select(Workspace)
            .where(Workspace.user_id == user_id)
            .order_by(Workspace.created_at, Workspace.id)
        ).all()
    )
    if workspaces:
        return workspaces

    default_workspace = Workspace(name="Meu espaço de trabalho", user_id=user_id)
    session.add(default_workspace)
    session.commit()
    session.refresh(default_workspace)
    return [default_workspace]
