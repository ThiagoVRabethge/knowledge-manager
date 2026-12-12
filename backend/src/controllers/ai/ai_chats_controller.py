from collections.abc import AsyncIterator

from sqlmodel import Session

from src.domain.models import AIChat, Note
from src.schemas.ai.ai_chat_schema import AIChatSaveNoteCreate
from src.services.ai.ai_chat_action_service import (
    approve_ai_chat_action_service,
    reject_ai_chat_action_service,
)
from src.services.ai.ai_chat_save_note_service import (
    save_ai_message_as_note_service,
)
from src.services.ai.ai_chat_service import (
    create_ai_chat_service,
    delete_ai_chat_service,
    get_ai_chat_detail_service,
    list_ai_chats_service,
    send_ai_chat_message_service,
    stream_ai_chat_message_service,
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


async def stream_ai_chat_message_controller(
    session: Session,
    chat_id: str,
    user_id: str,
    workspace_id: str,
    content: str,
) -> AsyncIterator[dict]:
    async for event in stream_ai_chat_message_service(
        session, chat_id, user_id, workspace_id, content
    ):
        yield event


def save_ai_message_as_note_controller(
    session: Session,
    chat_id: str,
    message_id: str,
    user_id: str,
    workspace_id: str,
    data: AIChatSaveNoteCreate,
) -> Note:
    return save_ai_message_as_note_service(
        session, chat_id, message_id, user_id, workspace_id, data
    )


def approve_ai_chat_action_controller(
    session: Session,
    chat_id: str,
    message_id: str,
    action_id: str,
    user_id: str,
    workspace_id: str,
) -> dict:
    return approve_ai_chat_action_service(
        session, chat_id, message_id, action_id, user_id, workspace_id
    )


def reject_ai_chat_action_controller(
    session: Session,
    chat_id: str,
    message_id: str,
    action_id: str,
    user_id: str,
    workspace_id: str,
) -> dict:
    return reject_ai_chat_action_service(
        session, chat_id, message_id, action_id, user_id, workspace_id
    )
