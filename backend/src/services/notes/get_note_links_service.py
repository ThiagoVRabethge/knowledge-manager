from sqlmodel import Session

from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)
from src.schemas.notes.note_link_schema import NoteLink
from src.services.notes.find_linked_notes_service import find_linked_notes_service
from src.services.notes.get_note_by_id_service import get_note_by_id_service


def get_note_links_service(
    session: Session, note_id: str, user_id: str
) -> list[NoteLink]:
    note = get_note_by_id_service(session, note_id, user_id)
    all_notes = get_notes_by_user_repository(session, user_id)
    linked_notes = find_linked_notes_service(note.content, all_notes)
    return [NoteLink(id=linked.id, title=linked.title) for linked in linked_notes]
