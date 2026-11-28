from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.folders.list_folders_controller import (
    list_folders_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.folders.folder_read_schema import FolderRead

router = APIRouter(prefix="/folders", tags=["folders"])


@router.get("", response_model=list[FolderRead])
def list_folders_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return list_folders_controller(session, user.id)
