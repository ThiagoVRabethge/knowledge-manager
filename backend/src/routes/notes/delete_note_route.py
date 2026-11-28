from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.notes.delete_note_controller import delete_note_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route

router = APIRouter(prefix="/notes", tags=["notes"])


@router.delete("/{note_id}")
def delete_note_route(
    note_id: str,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> dict[str, bool]:
    delete_note_controller(session, note_id, user.id)
    schedule_github_sync_route(background_tasks, user)
    return {"ok": True}
