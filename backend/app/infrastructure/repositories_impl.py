from typing import List, Optional

from sqlmodel import Session, select

from app.domain.models import (
    Collection,
    CollectionItem,
    Folder,
    Note,
    NoteTemplate,
    User,
)
from app.domain.repositories import (
    ICollectionItemRepository,
    ICollectionRepository,
    IFolderRepository,
    INoteRepository,
    IUserRepository,
)
from src.repositories.notes.create_note_repository import create_note_repository
from src.repositories.notes.delete_note_repository import delete_note_repository
from src.repositories.notes.get_note_by_id_repository import (
    get_note_by_id_repository,
)
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)
from src.repositories.notes.update_note_repository import update_note_repository


class UserRepository(IUserRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        return self.session.exec(select(User).where(User.email == email)).first()

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self.session.get(User, user_id)

    def update(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user


class FolderRepository(IFolderRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, folder: Folder) -> Folder:
        self.session.add(folder)
        self.session.commit()
        self.session.refresh(folder)
        return folder

    def get_by_id(self, folder_id: str) -> Optional[Folder]:
        return self.session.get(Folder, folder_id)

    def list_by_user(self, user_id: str) -> List[Folder]:
        return self.session.exec(select(Folder).where(Folder.user_id == user_id)).all()

    def delete(self, folder_id: str) -> None:
        folder = self.session.get(Folder, folder_id)
        if folder:
            self.session.delete(folder)
            self.session.commit()

    def update(self, folder: Folder) -> Folder:
        self.session.add(folder)
        self.session.commit()
        self.session.refresh(folder)
        return folder


class NoteRepository(INoteRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, note: Note) -> Note:
        return create_note_repository(self.session, note)

    def get_by_id(self, note_id: str) -> Optional[Note]:
        return get_note_by_id_repository(self.session, note_id)

    def list_by_user(self, user_id: str) -> List[Note]:
        return get_notes_by_user_repository(self.session, user_id)

    def delete(self, note_id: str) -> None:
        delete_note_repository(self.session, note_id)

    def update(self, note: Note) -> Note:
        return update_note_repository(self.session, note)


# ========== COLEÇÕES ==========
class CollectionRepository(ICollectionRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, collection: Collection) -> Collection:
        self.session.add(collection)
        self.session.commit()
        self.session.refresh(collection)
        return collection

    def get_by_id(self, collection_id: str) -> Optional[Collection]:
        return self.session.get(Collection, collection_id)

    def list_by_user(self, user_id: str) -> List[Collection]:
        return self.session.exec(
            select(Collection).where(Collection.user_id == user_id)
        ).all()

    def delete(self, collection_id: str) -> None:
        collection = self.session.get(Collection, collection_id)
        if collection:
            self.session.delete(collection)
            self.session.commit()

    def update(self, collection: Collection) -> Collection:
        self.session.add(collection)
        self.session.commit()
        self.session.refresh(collection)
        return collection


class CollectionItemRepository(ICollectionItemRepository):
    def __init__(self, session: Session):
        self.session = session

    def create(self, item: CollectionItem) -> CollectionItem:
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item

    def get_by_id(self, item_id: str) -> Optional[CollectionItem]:
        return self.session.get(CollectionItem, item_id)

    def list_by_collection(self, collection_id: str) -> List[CollectionItem]:
        return self.session.exec(
            select(CollectionItem).where(CollectionItem.collection_id == collection_id)
        ).all()

    def delete(self, item_id: str) -> None:
        item = self.session.get(CollectionItem, item_id)
        if item:
            self.session.delete(item)
            self.session.commit()

    def update(self, item: CollectionItem) -> CollectionItem:
        self.session.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item


class NoteTemplateRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, template: NoteTemplate) -> NoteTemplate:
        self.session.add(template)
        self.session.commit()
        self.session.refresh(template)
        return template

    def list_by_user(self, user_id: str) -> List[NoteTemplate]:
        return self.session.exec(
            select(NoteTemplate).where(NoteTemplate.user_id == user_id)
        ).all()

    def get_by_id(self, template_id: str) -> Optional[NoteTemplate]:
        return self.session.get(NoteTemplate, template_id)

    def update(self, template: NoteTemplate) -> NoteTemplate:
        self.session.add(template)
        self.session.commit()
        self.session.refresh(template)
        return template

    def delete(self, template_id: str) -> None:
        template = self.session.get(NoteTemplate, template_id)
        if template:
            self.session.delete(template)
            self.session.commit()
