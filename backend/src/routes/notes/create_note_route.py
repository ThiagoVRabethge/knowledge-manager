from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.domain.models import User
from src.controllers.notes.create_note_controller import create_note_controller
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_create_schema import NoteCreate
from src.schemas.notes.note_read_schema import NoteRead

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteRead)
def create_note_route(
    data: NoteCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteRead:
    return create_note_controller(data, user.id, session)
