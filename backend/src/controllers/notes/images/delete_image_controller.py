from sqlmodel import Session

from src.services.notes.images.delete_image_service import delete_image_service


def delete_image_controller(session: Session, image_id: str, user_id: str):
    return delete_image_service(session, image_id, user_id)