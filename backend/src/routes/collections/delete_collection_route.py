from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.collections.delete_collection_controller import (
    delete_collection_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route

router = APIRouter(prefix="/collections", tags=["collections"])


@router.delete("/{collection_id}")
def delete_collection_route(
    collection_id: str,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    delete_collection_controller(session, collection_id, user.id)
    schedule_github_sync_route(background_tasks, user)
    return {"ok": True}
