from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.domain.models import User
from src.controllers.notes.update_note_controller import update_note_controller
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_read_schema import NoteRead
from src.schemas.notes.note_update_schema import NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])


@router.patch("/{note_id}", response_model=NoteRead)
def update_note_route(
    note_id: str,
    data: NoteUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteRead:
    return update_note_controller(session, note_id, data, user.id)
