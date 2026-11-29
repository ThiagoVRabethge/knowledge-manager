from sqlmodel import Session

from src.domain.models import NoteImage


def create_image_repository(session: Session, image: NoteImage) -> NoteImage:
    session.add(image)
    session.commit()
    session.refresh(image)
    return image