from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.folders.create_folder_controller import (
    create_folder_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.folders.folder_create_schema import FolderCreate
from src.schemas.folders.folder_read_schema import FolderRead

router = APIRouter(prefix="/folders", tags=["folders"])


@router.post("", response_model=FolderRead)
def create_folder_route(
    data: FolderCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    folder = create_folder_controller(session, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return folder
