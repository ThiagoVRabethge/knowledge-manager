from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.notes.update_note_controller import update_note_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.notes.note_read_schema import NoteRead
from src.schemas.notes.note_update_schema import NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])


@router.patch("/{note_id}", response_model=NoteRead)
def update_note_route(
    note_id: str,
    data: NoteUpdate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteRead:
    note = update_note_controller(session, note_id, data, user.id)
    schedule_github_sync_route(background_tasks, user)
    return note
