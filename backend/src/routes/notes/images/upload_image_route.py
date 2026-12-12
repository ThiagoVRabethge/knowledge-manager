from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile
from sqlmodel import Session

from src.controllers.notes.images.upload_image_controller import upload_image_controller
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.notes.note_image_read_schema import NoteImageRead

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("/{note_id}/images", response_model=NoteImageRead)
def upload_image_route(
    note_id: str,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> NoteImageRead:
    image = upload_image_controller(session, note_id, user.id, file)
    if background_tasks:
        schedule_github_sync_route(background_tasks, user)
    return image
