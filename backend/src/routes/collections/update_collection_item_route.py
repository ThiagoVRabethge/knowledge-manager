from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.collections.update_collection_item_controller import (
    update_collection_item_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.collections.collection_item_read_schema import (
    CollectionItemRead,
)
from src.schemas.collections.collection_item_update_schema import (
    CollectionItemUpdate,
)

router = APIRouter(prefix="/collections", tags=["collections"])


@router.patch("/items/{item_id}", response_model=CollectionItemRead)
def update_collection_item_route(
    item_id: str,
    data: CollectionItemUpdate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    item = update_collection_item_controller(session, item_id, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return item
