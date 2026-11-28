from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.sharing.create_shared_note_controller import (
    create_shared_note_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_read_schema import NoteRead
from src.schemas.sharing.share_create_schema import ShareCreate

router = APIRouter(prefix="/share", tags=["share"])


@router.post("/note", response_model=NoteRead)
def create_shared_note_route(
    data: ShareCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return create_shared_note_controller(session, data, user.id)
