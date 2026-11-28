from sqlmodel import Session

from src.services.notes.delete_note_service import delete_note_service


def delete_note_controller(session: Session, note_id: str, user_id: str) -> None:
    delete_note_service(session, note_id, user_id)
