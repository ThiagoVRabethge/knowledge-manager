from sqlmodel import Session

from src.schemas.notes.note_link_schema import NoteLink
from src.services.notes.get_note_backlinks_service import (
    get_note_backlinks_service,
)


def get_note_backlinks_controller(
    session: Session, note_id: str, user_id: str
) -> list[NoteLink]:
    return get_note_backlinks_service(session, note_id, user_id)
