from sqlmodel import Session

from src.domain.models import Workspace


def create_workspace_service(session: Session, user_id: str, name: str) -> Workspace:
    workspace = Workspace(name=name, user_id=user_id)
    session.add(workspace)
    session.commit()
    session.refresh(workspace)
    return workspace
