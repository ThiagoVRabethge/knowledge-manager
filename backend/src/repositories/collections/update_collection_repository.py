from sqlmodel import Session

from src.domain.models import Collection


def update_collection_repository(
    session: Session, collection: Collection
) -> Collection:
    session.add(collection)
    session.commit()
    session.refresh(collection)
    return collection
