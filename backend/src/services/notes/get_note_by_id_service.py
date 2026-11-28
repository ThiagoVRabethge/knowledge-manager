from fastapi import HTTPException
from sqlmodel import Session

from app.domain.models import Note
from src.repositories.notes.get_note_by_id_repository import (
    get_note_by_id_repository,
)


def get_note_by_id_service(session: Session, note_id: str, user_id: str) -> Note:
    note = get_note_by_id_repository(session, note_id)
    if note is None or note.user_id != user_id:
        raise HTTPException(status_code=404, detail="Note not found")
    return note
