from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.folders.get_folder_tree_controller import (
    get_folder_tree_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.folders.folder_tree_schema import FolderTree

router = APIRouter(prefix="/folders", tags=["folders"])


@router.get("/tree", response_model=list[FolderTree])
def get_folder_tree_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return get_folder_tree_controller(session, user.id)
