from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.folders.delete_folder_controller import (
    delete_folder_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route

router = APIRouter(prefix="/folders", tags=["folders"])


@router.delete("/{folder_id}")
def delete_folder_route(
    folder_id: str,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    delete_folder_controller(session, folder_id, user.id)
    schedule_github_sync_route(background_tasks, user)
    return {"ok": True}
