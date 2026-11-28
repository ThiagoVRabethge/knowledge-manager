from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.collections.update_collection_controller import (
    update_collection_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.collections.collection_read_schema import CollectionRead
from src.schemas.collections.collection_update_schema import CollectionUpdate

router = APIRouter(prefix="/collections", tags=["collections"])


@router.patch("/{collection_id}", response_model=CollectionRead)
def update_collection_route(
    collection_id: str,
    data: CollectionUpdate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    collection = update_collection_controller(session, collection_id, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return collection
