from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.notes.get_note_backlinks_controller import (
    get_note_backlinks_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_link_schema import NoteLink

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/{note_id}/backlinks", response_model=list[NoteLink])
def get_note_backlinks_route(
    note_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[NoteLink]:
    return get_note_backlinks_controller(session, note_id, user.id)
