from fastapi import Depends, HTTPException, Request
from sqlmodel import Session, select

from src.domain.models import Box, User
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.services.boxes.boxes_service import list_boxes_service


def get_current_box(
    request: Request,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
) -> Box:
    box_id = request.headers.get("X-Box-ID") or request.query_params.get("box_id")
    if box_id:
        box = session.exec(
            select(Box).where(Box.id == box_id, Box.user_id == user.id)
        ).first()
        if box is None:
            raise HTTPException(status_code=404, detail="Box not found")
    else:
        box = list_boxes_service(session, user.id)[0]

    session.info["box_id"] = box.id
    return box
