from sqlmodel import Session

from src.domain.models import Workspace
from src.services.workspaces.list_workspaces_service import list_workspaces_service


def list_workspaces_controller(session: Session, user_id: str) -> list[Workspace]:
    return list_workspaces_service(session, user_id)
