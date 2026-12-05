from fastapi import APIRouter, Depends
from sqlmodel import Session

from src.controllers.ai.ai_chats_controller import (
    create_ai_chat_controller,
    delete_ai_chat_controller,
    get_ai_chat_controller,
    list_ai_chats_controller,
    send_ai_chat_message_controller,
)
from src.domain.models import User, Workspace
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.infra.workspace_context import get_current_workspace
from src.schemas.ai.ai_chat_schema import AIChatDetail, AIChatMessageCreate, AIChatRead

router = APIRouter(prefix="/ai/chats", tags=["ai"])


@router.get("", response_model=list[AIChatRead])
def list_ai_chats_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> list[AIChatRead]:
    return list_ai_chats_controller(session, user.id, workspace.id)


@router.post("", response_model=AIChatRead)
def create_ai_chat_route(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> AIChatRead:
    return create_ai_chat_controller(session, user.id, workspace.id)


@router.get("/{chat_id}", response_model=AIChatDetail)
def get_ai_chat_route(
    chat_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> dict:
    return get_ai_chat_controller(session, chat_id, user.id, workspace.id)


@router.post("/{chat_id}/messages", response_model=AIChatDetail)
async def send_ai_chat_message_route(
    chat_id: str,
    data: AIChatMessageCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> dict:
    return await send_ai_chat_message_controller(
        session, chat_id, user.id, workspace.id, data.content
    )


@router.delete("/{chat_id}")
def delete_ai_chat_route(
    chat_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> dict[str, bool]:
    delete_ai_chat_controller(session, chat_id, user.id, workspace.id)
    return {"ok": True}
