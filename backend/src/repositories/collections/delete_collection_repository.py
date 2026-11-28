from sqlmodel import Session

from src.domain.models import Collection


def delete_collection_repository(session: Session, collection_id: str) -> None:
    collection = session.get(Collection, collection_id)
    if collection:
        session.delete(collection)
        session.commit()
