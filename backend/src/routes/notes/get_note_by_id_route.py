from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.domain.models import User
from src.controllers.notes.get_note_by_id_controller import (
    get_note_by_id_controller,
)
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_read_schema import NoteRead

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/{note_id}", response_model=NoteRead)
def get_note_by_id_route(
    note_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteRead:
    return get_note_by_id_controller(session, note_id, user.id)
