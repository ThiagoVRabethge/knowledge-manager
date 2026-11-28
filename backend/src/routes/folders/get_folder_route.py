from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.folders.get_folder_controller import get_folder_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.folders.folder_read_schema import FolderRead

router = APIRouter(prefix="/folders", tags=["folders"])


@router.get("/{folder_id}", response_model=FolderRead)
def get_folder_route(
    folder_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return get_folder_controller(session, folder_id, user.id)
