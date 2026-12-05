from copy import deepcopy
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import HTTPException
from pydantic import ValidationError
from sqlmodel import Session, select

from src.domain.models import AIChat, AIChatMessage, Folder, Note
from src.schemas.ai.ai_action_schema import (
    CreateFolderAction,
    CreateNoteAction,
    UpdateFolderAction,
    UpdateNoteAction,
)

ACTION_SCHEMAS = {
    "create_note": CreateNoteAction,
    "create_folder": CreateFolderAction,
    "update_note": UpdateNoteAction,
    "update_folder": UpdateFolderAction,
}
MAX_PROPOSED_ACTIONS = 5


def _find_folder(
    session: Session, folder_id: str, user_id: str, workspace_id: str
) -> Folder:
    folder = session.exec(
        select(Folder).where(
            Folder.id == folder_id,
            Folder.user_id == user_id,
            Folder.workspace_id == workspace_id,
        )
    ).first()
    if folder is None:
        raise HTTPException(status_code=404, detail="Pasta não encontrada")
    return folder


def _find_note(session: Session, note_id: str, user_id: str, workspace_id: str) -> Note:
    note = session.exec(
        select(Note).where(
            Note.id == note_id,
            Note.user_id == user_id,
            Note.workspace_id == workspace_id,
        )
    ).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Nota não encontrada")
    return note


def prepare_ai_actions_service(
    session: Session,
    proposals: list[dict],
    user_id: str,
    workspace_id: str,
) -> list[dict]:
    if len(proposals) > MAX_PROPOSED_ACTIONS:
        raise HTTPException(
            status_code=502, detail="A IA retornou propostas demais para revisar."
        )

    actions = []
    for proposal in proposals:
        kind = proposal.get("kind")
        if not isinstance(kind, str):
            raise HTTPException(
                status_code=502, detail="A IA retornou uma proposta inválida."
            )
        schema = ACTION_SCHEMAS.get(kind)
        if schema is None or not isinstance(proposal.get("arguments"), dict):
            raise HTTPException(
                status_code=502, detail="A IA retornou uma proposta inválida."
            )
        try:
            parsed = schema.model_validate(proposal["arguments"])
        except ValidationError as error:
            raise HTTPException(
                status_code=502, detail="A IA retornou uma proposta inválida."
            ) from error

        arguments = parsed.model_dump(
            exclude_unset=kind in {"update_note", "update_folder"}
        )
        target = None
        location = None
        current = None
        current_location = None
        if kind in {"create_note", "update_note"}:
            if kind == "update_note":
                note = _find_note(session, arguments["note_id"], user_id, workspace_id)
                target = f"Nota existente: {note.title} ({note.id[:8]})"
                current = {
                    field: getattr(note, field)
                    for field in ("title", "content", "folder_id")
                    if field in arguments
                }
                if note.folder_id:
                    current_location = _find_folder(
                        session, note.folder_id, user_id, workspace_id
                    ).name
                else:
                    current_location = "Sem pasta"
            else:
                target = f"Nova nota: {arguments['title']}"
            folder_id = arguments.get("folder_id")
            if folder_id:
                location = _find_folder(session, folder_id, user_id, workspace_id).name
            elif "folder_id" in arguments or kind == "create_note":
                location = "Sem pasta"
        else:
            if kind == "update_folder":
                folder = _find_folder(
                    session, arguments["folder_id"], user_id, workspace_id
                )
                target = f"Pasta existente: {folder.name} ({folder.id[:8]})"
                current = {
                    field: getattr(folder, field)
                    for field in ("name", "parent_id")
                    if field in arguments
                }
                if folder.parent_id:
                    current_location = _find_folder(
                        session, folder.parent_id, user_id, workspace_id
                    ).name
                else:
                    current_location = "Raiz"
            else:
                target = f"Nova pasta: {arguments['name']}"
            parent_id = arguments.get("parent_id")
            if parent_id:
                location = _find_folder(session, parent_id, user_id, workspace_id).name
            elif "parent_id" in arguments or kind == "create_folder":
                location = "Raiz"

        actions.append(
            {
                "id": str(uuid4()),
                "kind": kind,
                "arguments": arguments,
                "status": "pending",
                "target": target,
                "location": location,
                "current": current,
                "current_location": current_location,
                "result_id": None,
            }
        )
    return actions


def _get_pending_action(
    session: Session,
    chat_id: str,
    message_id: str,
    action_id: str,
    user_id: str,
    workspace_id: str,
) -> tuple[AIChat, AIChatMessage, dict, list[dict]]:
    chat = session.exec(
        select(AIChat).where(
            AIChat.id == chat_id,
            AIChat.user_id == user_id,
            AIChat.workspace_id == workspace_id,
        )
    ).first()
    if chat is None:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")

    message = session.exec(
        select(AIChatMessage)
        .where(
            AIChatMessage.id == message_id,
            AIChatMessage.chat_id == chat.id,
            AIChatMessage.user_id == user_id,
            AIChatMessage.workspace_id == workspace_id,
            AIChatMessage.role == "assistant",
        )
        .with_for_update()
    ).first()
    if message is None:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada")

    actions = deepcopy(message.actions or [])
    action = next((item for item in actions if item.get("id") == action_id), None)
    if action is None:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    if action.get("status") != "pending":
        raise HTTPException(status_code=409, detail="Esta proposta já foi resolvida.")
    return chat, message, action, actions


def _validate_folder_move(
    session: Session,
    folder: Folder,
    parent_id: str | None,
    user_id: str,
    workspace_id: str,
) -> None:
    visited: set[str] = set()
    current_id = parent_id
    while current_id:
        if current_id == folder.id:
            raise HTTPException(
                status_code=422,
                detail="Uma pasta não pode ser movida para dentro de si.",
            )
        if current_id in visited:
            raise HTTPException(
                status_code=409, detail="A estrutura de pastas contém um ciclo."
            )
        visited.add(current_id)
        current_id = _find_folder(session, current_id, user_id, workspace_id).parent_id


def _apply_ai_action(
    session: Session,
    action: dict,
    user_id: str,
    workspace_id: str,
) -> str:
    schema = ACTION_SCHEMAS.get(action.get("kind"))
    if schema is None:
        raise HTTPException(status_code=409, detail="A proposta não é válida.")
    try:
        parsed = schema.model_validate(action.get("arguments", {}))
    except ValidationError as error:
        raise HTTPException(
            status_code=409, detail="A proposta não é válida."
        ) from error
    kind = action["kind"]
    arguments = parsed.model_dump(
        exclude_unset=kind in {"update_note", "update_folder"}
    )

    if kind == "create_note":
        folder_id = arguments.get("folder_id")
        if folder_id:
            _find_folder(session, folder_id, user_id, workspace_id)
        note = Note(
            user_id=user_id,
            workspace_id=workspace_id,
            title=arguments["title"],
            content=arguments["content"],
            folder_id=folder_id,
        )
        session.add(note)
        return note.id

    if kind == "create_folder":
        parent_id = arguments.get("parent_id")
        if parent_id:
            _find_folder(session, parent_id, user_id, workspace_id)
        folder = Folder(
            user_id=user_id,
            workspace_id=workspace_id,
            name=arguments["name"],
            parent_id=parent_id,
        )
        session.add(folder)
        return folder.id

    if kind == "update_note":
        note = _find_note(session, arguments["note_id"], user_id, workspace_id)
        if "folder_id" in arguments and arguments["folder_id"]:
            _find_folder(session, arguments["folder_id"], user_id, workspace_id)
        if "title" in arguments:
            note.title = arguments["title"]
        if "content" in arguments:
            note.content = arguments["content"]
        if "folder_id" in arguments:
            note.folder_id = arguments["folder_id"]
        note.updated_at = datetime.now(UTC)
        session.add(note)
        return note.id

    folder = _find_folder(session, arguments["folder_id"], user_id, workspace_id)
    if "parent_id" in arguments:
        if arguments["parent_id"]:
            _find_folder(session, arguments["parent_id"], user_id, workspace_id)
        _validate_folder_move(
            session, folder, arguments["parent_id"], user_id, workspace_id
        )
        folder.parent_id = arguments["parent_id"]
    if "name" in arguments:
        folder.name = arguments["name"]
    folder.updated_at = datetime.now(UTC)
    session.add(folder)
    return folder.id


def _chat_detail_payload(
    session: Session, chat: AIChat, user_id: str, workspace_id: str
) -> dict:
    messages = session.exec(
        select(AIChatMessage)
        .where(
            AIChatMessage.chat_id == chat.id,
            AIChatMessage.user_id == user_id,
            AIChatMessage.workspace_id == workspace_id,
        )
        .order_by(AIChatMessage.created_at, AIChatMessage.id)
    ).all()
    return {
        "id": chat.id,
        "title": chat.title,
        "created_at": chat.created_at,
        "updated_at": chat.updated_at,
        "messages": messages,
    }


def approve_ai_chat_action_service(
    session: Session,
    chat_id: str,
    message_id: str,
    action_id: str,
    user_id: str,
    workspace_id: str,
) -> dict:
    chat, message, action, actions = _get_pending_action(
        session, chat_id, message_id, action_id, user_id, workspace_id
    )
    result_id = _apply_ai_action(session, action, user_id, workspace_id)
    action["status"] = "approved"
    action["result_id"] = result_id
    message.actions = actions
    session.add(message)
    session.commit()
    return _chat_detail_payload(session, chat, user_id, workspace_id)


def reject_ai_chat_action_service(
    session: Session,
    chat_id: str,
    message_id: str,
    action_id: str,
    user_id: str,
    workspace_id: str,
) -> dict:
    chat, message, action, actions = _get_pending_action(
        session, chat_id, message_id, action_id, user_id, workspace_id
    )
    action["status"] = "rejected"
    message.actions = actions
    session.add(message)
    session.commit()
    return _chat_detail_payload(session, chat, user_id, workspace_id)
