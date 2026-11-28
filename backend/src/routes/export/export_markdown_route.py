from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from src.controllers.export.export_markdown_controller import (
    export_markdown_controller,
)
from src.domain.models import User
from src.infra.database import get_session
from src.infra.security import get_current_user

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/markdown")
def export_markdown_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    buffer = export_markdown_controller(session, user.id)
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=knowledge-backup.zip"},
    )
