from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.domain.models import User
from src.controllers.notes.search_notes_controller import search_notes_controller
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_read_schema import NoteRead

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("/search", response_model=list[NoteRead])
def search_notes_route(
    q: str = "",
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> list[NoteRead]:
    return search_notes_controller(session, user.id, q)
