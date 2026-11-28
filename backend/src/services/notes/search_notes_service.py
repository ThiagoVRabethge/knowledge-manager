from sqlmodel import Session

from app.domain.models import Note
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)


def search_notes_service(session: Session, user_id: str, query: str) -> list[Note]:
    query_lower = query.lower()
    return [
        note
        for note in get_notes_by_user_repository(session, user_id)
        if query_lower in note.title.lower() or query_lower in note.content.lower()
    ]
