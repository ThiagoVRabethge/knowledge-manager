from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.domain.models import User
from src.controllers.notes.delete_note_controller import delete_note_controller
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/notes", tags=["notes"])


@router.delete("/{note_id}")
def delete_note_route(
    note_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> dict[str, bool]:
    delete_note_controller(session, note_id, user.id)
    return {"ok": True}
