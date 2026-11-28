from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.folders.update_folder_controller import (
    update_folder_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.folders.folder_read_schema import FolderRead
from src.schemas.folders.folder_update_schema import FolderUpdate

router = APIRouter(prefix="/folders", tags=["folders"])


@router.patch("/{folder_id}", response_model=FolderRead)
def update_folder_route(
    folder_id: str,
    data: FolderUpdate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    folder = update_folder_controller(session, folder_id, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return folder
