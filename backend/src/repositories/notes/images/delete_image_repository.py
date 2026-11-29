from sqlmodel import Session

from src.domain.models import NoteImage


def delete_image_repository(session: Session, image: NoteImage) -> NoteImage:
    session.delete(image)
    session.commit()
    return image