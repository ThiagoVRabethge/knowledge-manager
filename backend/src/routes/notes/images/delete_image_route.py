from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlmodel import Session

from src.controllers.notes.images.delete_image_controller import delete_image_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.repositories.notes.get_note_by_id_repository import get_note_by_id_repository
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route

router = APIRouter(prefix="/notes", tags=["notes"])


@router.delete("/images/{image_id}")
def delete_image_route(
    image_id: str,
    background_tasks: BackgroundTasks = None,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> dict[str, Any]:
    deleted_image = delete_image_controller(session, image_id, user.id)
    # Refresh the note to get updated images list
    note = get_note_by_id_repository(session, deleted_image.note_id)
    if background_tasks:
        schedule_github_sync_route(background_tasks, user)
    # Return the updated note with remaining images
    return {
        "ok": True,
        "note": {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            "folder_id": note.folder_id,
            "user_id": note.user_id,
            "created_at": note.created_at.isoformat(),
            "updated_at": note.updated_at.isoformat(),
            "images": [
                {
                    "id": img.id,
                    "note_id": img.note_id,
                    "filename": img.filename,
                    "original_filename": img.original_filename,
                    "content_type": img.content_type,
                    "size": img.size,
                    "created_at": img.created_at.isoformat(),
                }
                for img in note.images
            ],
        }
    }