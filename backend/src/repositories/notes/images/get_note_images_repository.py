from sqlmodel import Session, select

from src.domain.models import NoteImage


def get_note_images_repository(session: Session, note_id: str) -> list[NoteImage]:
    statement = select(NoteImage).where(NoteImage.note_id == note_id)
    return list(session.exec(statement).all())