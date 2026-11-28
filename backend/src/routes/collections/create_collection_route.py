from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.collections.create_collection_controller import (
    create_collection_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.collections.collection_create_schema import CollectionCreate
from src.schemas.collections.collection_read_schema import CollectionRead

router = APIRouter(prefix="/collections", tags=["collections"])


@router.post("", response_model=CollectionRead)
def create_collection_route(
    data: CollectionCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    collection = create_collection_controller(session, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return collection
