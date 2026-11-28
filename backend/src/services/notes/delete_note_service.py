from sqlmodel import Session

from src.repositories.notes.delete_note_repository import delete_note_repository
from src.services.notes.get_note_by_id_service import get_note_by_id_service
from src.services.notes.sync_github_after_note_change_service import (
    sync_github_after_note_change_service,
)


def delete_note_service(session: Session, note_id: str, user_id: str) -> None:
    note = get_note_by_id_service(session, note_id, user_id)
    delete_note_repository(session, note.id)
    sync_github_after_note_change_service(session, user_id)
