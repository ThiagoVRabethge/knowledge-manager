import io
import os
import zipfile

from sqlmodel import Session

from src.domain.models import Folder, Note
from src.repositories.folders.list_folders_by_user_repository import (
    list_folders_by_user_repository,
)
from src.repositories.notes.get_notes_by_user_repository import (
    get_notes_by_user_repository,
)


def export_markdown_service(session: Session, user_id: str) -> io.BytesIO:
    folders: list[Folder] = list_folders_by_user_repository(session, user_id)
    notes: list[Note] = get_notes_by_user_repository(session, user_id)
    folder_map = {folder.id: folder for folder in folders}
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for note in notes:
            path_parts = []
            current = folder_map.get(note.folder_id) if note.folder_id else None
            while current:
                safe_name = "".join(
                    character
                    for character in current.name
                    if character.isalnum() or character in " -_"
                ).strip()
                path_parts.insert(0, safe_name)
                current = (
                    folder_map.get(current.parent_id) if current.parent_id else None
                )

            safe_title = "".join(
                character
                for character in note.title
                if character.isalnum() or character in " -_"
            ).strip()
            filename = f"{safe_title}.md"
            filepath = os.path.join(*path_parts, filename) if path_parts else filename
            archive.writestr(filepath, f"# {note.title}\n\n{note.content}")

    buffer.seek(0)
    return buffer
