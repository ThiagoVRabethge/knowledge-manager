from sqlmodel import Session

from src.services.workspaces.delete_workspace_service import (
    delete_workspace_service,
)


def delete_workspace_controller(
    session: Session, workspace_id: str, user_id: str
) -> None:
    delete_workspace_service(session, workspace_id, user_id)
