from sqlmodel import Session

from src.domain.models import Note
from src.schemas.sharing.share_create_schema import ShareCreate
from src.services.sharing.create_shared_note_service import (
    create_shared_note_service,
)


def create_shared_note_controller(
    session: Session, data: ShareCreate, user_id: str
) -> Note:
    return create_shared_note_service(session, data, user_id)
