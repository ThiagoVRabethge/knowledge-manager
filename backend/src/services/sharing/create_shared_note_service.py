from sqlmodel import Session

from src.domain.models import Note
from src.repositories.notes.create_note_repository import create_note_repository
from src.schemas.sharing.share_create_schema import ShareCreate


def create_shared_note_service(
    session: Session, data: ShareCreate, user_id: str
) -> Note:
    content_parts = []
    if data.url:
        content_parts.append(data.url)
    if data.text:
        content_parts.append(data.text)
    note = Note(
        title=data.title or (data.url or "Conteúdo compartilhado"),
        content="\n\n".join(content_parts),
        user_id=user_id,
    )
    return create_note_repository(session, note)
