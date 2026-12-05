from sqlmodel import Session, select

from src.domain.models import Box


def list_boxes_service(session: Session, user_id: str) -> list[Box]:
    boxes = list(
        session.exec(
            select(Box).where(Box.user_id == user_id).order_by(Box.created_at, Box.id)
        ).all()
    )
    if boxes:
        return boxes

    default_box = Box(name="Meu espaço", user_id=user_id)
    session.add(default_box)
    session.commit()
    session.refresh(default_box)
    return [default_box]


def create_box_service(session: Session, user_id: str, name: str) -> Box:
    box = Box(name=name.strip(), user_id=user_id)
    session.add(box)
    session.commit()
    session.refresh(box)
    return box
