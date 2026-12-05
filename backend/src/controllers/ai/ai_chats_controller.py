from sqlmodel import Session

from src.domain.models import AIChat
from src.services.ai.ai_chat_service import (
    create_ai_chat_service,
    delete_ai_chat_service,
    get_ai_chat_detail_service,
    list_ai_chats_service,
    send_ai_chat_message_service,
)


def list_ai_chats_controller(
    session: Session, user_id: str, workspace_id: str
) -> list[AIChat]:
    return list_ai_chats_service(session, user_id, workspace_id)


def create_ai_chat_controller(
    session: Session, user_id: str, workspace_id: str
) -> AIChat:
    return create_ai_chat_service(session, user_id, workspace_id)


def get_ai_chat_controller(
    session: Session, chat_id: str, user_id: str, workspace_id: str
) -> dict:
    return get_ai_chat_detail_service(session, chat_id, user_id, workspace_id)


def delete_ai_chat_controller(
    session: Session, chat_id: str, user_id: str, workspace_id: str
) -> None:
    delete_ai_chat_service(session, chat_id, user_id, workspace_id)


async def send_ai_chat_message_controller(
    session: Session,
    chat_id: str,
    user_id: str,
    workspace_id: str,
    content: str,
) -> dict:
    return await send_ai_chat_message_service(
        session, chat_id, user_id, workspace_id, content
    )
