from sqlmodel import Session

from src.domain.models import NoteImage


def get_image_by_id_repository(session: Session, image_id: str) -> NoteImage | None:
    return session.get(NoteImage, image_id)