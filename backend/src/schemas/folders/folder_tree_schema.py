from pydantic import Field

from src.schemas.folders.folder_read_schema import FolderRead
from src.schemas.notes.note_read_schema import NoteRead


class FolderTree(FolderRead):
    children: list["FolderTree"] = Field(default_factory=list)
    notes: list[NoteRead] = Field(default_factory=list)
