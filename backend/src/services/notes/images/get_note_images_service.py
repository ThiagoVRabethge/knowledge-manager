from sqlmodel import Session

from src.repositories.notes.images.get_note_images_repository import (
    get_note_images_repository,
)


def get_note_images_service(session: Session, note_id: str) -> list:
    return get_note_images_repository(session, note_id)