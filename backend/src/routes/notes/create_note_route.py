from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.notes.create_note_controller import create_note_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.notes.note_create_schema import NoteCreate
from src.schemas.notes.note_read_schema import NoteRead

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteRead)
def create_note_route(
    data: NoteCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteRead:
    note = create_note_controller(data, user.id, session)
    schedule_github_sync_route(background_tasks, user)
    return note
