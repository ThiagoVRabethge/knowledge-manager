from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.collections.create_collection_item_controller import (
    create_collection_item_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.collections.collection_item_create_schema import (
    CollectionItemCreate,
)
from src.schemas.collections.collection_item_read_schema import (
    CollectionItemRead,
)

router = APIRouter(prefix="/collections", tags=["collections"])


@router.post("/{collection_id}/items", response_model=CollectionItemRead)
def create_collection_item_route(
    collection_id: str,
    data: CollectionItemCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    item = create_collection_item_controller(session, collection_id, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return item
