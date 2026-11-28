from sqlmodel import Session

from src.domain.models import Folder, Note
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)
from src.schemas.folders.folder_tree_schema import FolderTree
from src.schemas.notes.note_read_schema import NoteRead
from src.services.folders.list_folders_service import list_folders_service


def get_folder_tree_service(session: Session, user_id: str) -> list[FolderTree]:
    folders: list[Folder] = list_folders_service(session, user_id)
    folder_map = {
        folder.id: FolderTree(
            id=folder.id,
            name=folder.name,
            parent_id=folder.parent_id,
            user_id=folder.user_id,
            created_at=folder.created_at,
            updated_at=folder.updated_at,
            children=[],
            notes=[],
        )
        for folder in folders
    }
    roots = []
    for folder in folders:
        node = folder_map[folder.id]
        if folder.parent_id and folder.parent_id in folder_map:
            folder_map[folder.parent_id].children.append(node)
        else:
            roots.append(node)

    notes: list[Note] = get_notes_by_user_repository(session, user_id)
    for note in notes:
        if note.folder_id and note.folder_id in folder_map:
            folder_map[note.folder_id].notes.append(
                NoteRead(
                    id=note.id,
                    title=note.title,
                    content=note.content,
                    folder_id=note.folder_id,
                    user_id=note.user_id,
                    created_at=note.created_at,
                    updated_at=note.updated_at,
                )
            )
    return roots
