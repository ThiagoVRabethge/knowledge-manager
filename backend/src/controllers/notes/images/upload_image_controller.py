from fastapi import UploadFile
from sqlmodel import Session

from src.services.notes.images.upload_image_service import upload_image_service


def upload_image_controller(
    session: Session, note_id: str, user_id: str, file: UploadFile
):
    return upload_image_service(session, note_id, user_id, file)