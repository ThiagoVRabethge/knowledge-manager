import json

from fastapi import APIRouter, BackgroundTasks, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from src.controllers.ai.ai_chats_controller import (
    approve_ai_chat_action_controller,
    create_ai_chat_controller,
    delete_ai_chat_controller,
    get_ai_chat_controller,
    list_ai_chats_controller,
    reject_ai_chat_action_controller,
    save_ai_message_as_note_controller,
    send_ai_chat_message_controller,
    stream_ai_chat_message_controller,
)
from src.domain.models import User, Workspace
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.infra.workspace_context import get_current_workspace
from src.routes.shared.schedule_github_sync_route import schedule_github_sync_route
from src.schemas.ai.ai_chat_schema import (
    AIChatDetail,
    AIChatMessageCreate,
    AIChatRead,
    AIChatSaveNoteCreate,
)
from src.schemas.notes.note_read_schema import NoteRead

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


@router.post("/{chat_id}/messages/stream")
async def stream_ai_chat_message_route(
    chat_id: str,
    data: AIChatMessageCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> StreamingResponse:
    async def event_stream():
        async for event in stream_ai_chat_message_controller(
            session, chat_id, user.id, workspace.id, data.content
        ):
            event_type = event["type"]
            payload = (
                {"text": event["text"]}
                if event_type == "chunk"
                else (
                    {"detail": jsonable_encoder(event["detail"])}
                    if event_type == "done"
                    else {"message": event["message"]}
                )
            )
            yield (
                f"event: {event_type}\n"
                f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
            )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post(
    "/{chat_id}/messages/{message_id}/save-as-note",
    response_model=NoteRead,
)
def save_ai_message_as_note_route(
    chat_id: str,
    message_id: str,
    data: AIChatSaveNoteCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> NoteRead:
    note = save_ai_message_as_note_controller(
        session, chat_id, message_id, user.id, workspace.id, data
    )
    schedule_github_sync_route(background_tasks, user)
    return note


@router.post(
    "/{chat_id}/messages/{message_id}/actions/{action_id}/approve",
    response_model=AIChatDetail,
)
def approve_ai_chat_action_route(
    chat_id: str,
    message_id: str,
    action_id: str,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> dict:
    detail = approve_ai_chat_action_controller(
        session,
        chat_id,
        message_id,
        action_id,
        user.id,
        workspace.id,
    )
    schedule_github_sync_route(background_tasks, user)
    return detail


@router.post(
    "/{chat_id}/messages/{message_id}/actions/{action_id}/reject",
    response_model=AIChatDetail,
)
def reject_ai_chat_action_route(
    chat_id: str,
    message_id: str,
    action_id: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
    workspace: Workspace = Depends(get_current_workspace),
) -> dict:
    return reject_ai_chat_action_controller(
        session,
        chat_id,
        message_id,
        action_id,
        user.id,
        workspace.id,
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
