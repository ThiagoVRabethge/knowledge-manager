import re
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import delete
from sqlmodel import Session, select

from src.domain.models import AIChat, AIChatMessage, Folder, Note
from src.services.ai.ai_chat_completion_service import (
    ai_chat_completion_service,
    stream_ai_chat_completion_service,
)

MAX_CONTEXT_CHARS = 24000
MAX_NOTE_CONTENT_CHARS = 4500
HISTORY_MESSAGE_COUNT = 12


def list_ai_chats_service(
    session: Session, user_id: str, workspace_id: str
) -> list[AIChat]:
    return list(
        session.exec(
            select(AIChat)
            .where(
                AIChat.user_id == user_id,
                AIChat.workspace_id == workspace_id,
            )
            .order_by(AIChat.updated_at.desc())
        ).all()
    )


def create_ai_chat_service(session: Session, user_id: str, workspace_id: str) -> AIChat:
    chat = AIChat(user_id=user_id, workspace_id=workspace_id)
    session.add(chat)
    session.commit()
    session.refresh(chat)
    return chat


def get_ai_chat_service(
    session: Session, chat_id: str, user_id: str, workspace_id: str
) -> AIChat:
    chat = session.exec(
        select(AIChat).where(
            AIChat.id == chat_id,
            AIChat.user_id == user_id,
            AIChat.workspace_id == workspace_id,
        )
    ).first()
    if chat is None:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")
    return chat


def get_ai_chat_detail_service(
    session: Session, chat_id: str, user_id: str, workspace_id: str
) -> dict:
    chat = get_ai_chat_service(session, chat_id, user_id, workspace_id)
    messages = session.exec(
        select(AIChatMessage)
        .where(
            AIChatMessage.chat_id == chat.id,
            AIChatMessage.user_id == user_id,
            AIChatMessage.workspace_id == workspace_id,
        )
        .order_by(AIChatMessage.created_at, AIChatMessage.id)
    ).all()
    return _chat_detail_payload(chat, messages)


def _chat_detail_payload(chat: AIChat, messages: list[AIChatMessage]) -> dict:
    return {
        "id": chat.id,
        "title": chat.title,
        "created_at": chat.created_at,
        "updated_at": chat.updated_at,
        "messages": messages,
    }


def delete_ai_chat_service(
    session: Session, chat_id: str, user_id: str, workspace_id: str
) -> None:
    chat = get_ai_chat_service(session, chat_id, user_id, workspace_id)
    session.exec(
        delete(AIChatMessage).where(
            AIChatMessage.chat_id == chat.id,
            AIChatMessage.workspace_id == workspace_id,
        )
    )
    session.delete(chat)
    session.commit()


def _folder_paths(folders: list[Folder]) -> dict[str, str]:
    by_id = {folder.id: folder for folder in folders}
    paths: dict[str, str] = {}

    def path_for(folder_id: str, visiting: set[str] | None = None) -> str:
        if folder_id in paths:
            return paths[folder_id]
        visiting = visiting or set()
        if folder_id in visiting:
            return by_id[folder_id].name
        visiting.add(folder_id)
        folder = by_id[folder_id]
        parent_path = (
            path_for(folder.parent_id, visiting)
            if folder.parent_id in by_id and folder.parent_id != folder_id
            else ""
        )
        paths[folder_id] = (
            f"{parent_path}/{folder.name}" if parent_path else folder.name
        )
        return paths[folder_id]

    for folder in folders:
        path_for(folder.id)
    return paths


def _build_workspace_context(
    folders: list[Folder], notes: list[Note], query: str
) -> str:
    folder_paths = _folder_paths(folders)
    note_paths = {
        note.id: folder_paths.get(note.folder_id, "Sem pasta") for note in notes
    }

    catalog = ["ESTRUTURA DO ESPAÇO:", "Pastas:"]
    catalog.extend(
        f"- {folder_paths[folder.id]} [ID: {folder.id}]"
        for folder in sorted(folders, key=lambda folder: folder.name)
    )
    catalog.append("Notas:")
    catalog.extend(
        f"- {note_paths[note.id]} / {note.title} [ID: {note.id}]"
        for note in sorted(notes, key=lambda x: x.title.lower())
    )
    context = "\n".join(catalog)[:9000]

    query_terms = set(re.findall(r"[\wÀ-ÿ]{3,}", query.lower()))

    def relevance(note: Note) -> int:
        words = re.findall(
            r"[\wÀ-ÿ]{3,}",
            f"{note.title} {note_paths[note.id]} {note.content}".lower(),
        )
        return sum(1 for word in words if word in query_terms)

    ranked_notes = sorted(
        ((relevance(note), note) for note in notes),
        key=lambda item: (item[0], item[1].updated_at),
        reverse=True,
    )
    selected = [note for score, note in ranked_notes if score > 0][:5]
    if not selected:
        selected = [note for _, note in ranked_notes[:3]]

    snippets = ["\nCONTEÚDO DAS NOTAS MAIS RELEVANTES:"]
    remaining = max(0, MAX_CONTEXT_CHARS - len(context))
    for note in selected:
        lowered_content = note.content.lower()
        match_positions = [
            position
            for term in query_terms
            if (position := lowered_content.find(term)) >= 0
        ]
        start = max(0, min(match_positions, default=0) - 1000)
        end = start + MAX_NOTE_CONTENT_CHARS
        excerpt = note.content[start:end]
        if start:
            excerpt = f"...\n{excerpt}"
        if end < len(note.content):
            excerpt = f"{excerpt}\n..."
        section = f"\n[{note_paths[note.id]} / {note.title}; ID: {note.id}]\n{excerpt}"
        if len(section) > remaining:
            section = section[:remaining]
        if not section:
            break
        snippets.append(section)
        remaining -= len(section)
    return context + "".join(snippets)


async def send_ai_chat_message_service(
    session: Session,
    chat_id: str,
    user_id: str,
    workspace_id: str,
    content: str,
) -> dict:
    chat = get_ai_chat_service(session, chat_id, user_id, workspace_id)
    existing_messages = list(
        session.exec(
            select(AIChatMessage)
            .where(
                AIChatMessage.chat_id == chat.id,
                AIChatMessage.user_id == user_id,
                AIChatMessage.workspace_id == workspace_id,
            )
            .order_by(AIChatMessage.created_at, AIChatMessage.id)
        ).all()
    )
    folders = list(
        session.exec(
            select(Folder).where(
                Folder.user_id == user_id,
                Folder.workspace_id == workspace_id,
            )
        ).all()
    )
    notes = list(
        session.exec(
            select(Note).where(
                Note.user_id == user_id,
                Note.workspace_id == workspace_id,
            )
        ).all()
    )
    context = _build_workspace_context(folders, notes, content)
    history = [
        {"role": message.role, "content": message.content}
        for message in existing_messages[-HISTORY_MESSAGE_COUNT:]
    ]
    answer = (await ai_chat_completion_service(history, content, context)).strip()
    if not answer:
        raise HTTPException(
            status_code=502, detail="O provedor de IA retornou uma resposta vazia."
        )

    message_time = datetime.now(UTC)
    user_message = AIChatMessage(
        chat_id=chat.id,
        user_id=user_id,
        workspace_id=workspace_id,
        role="user",
        content=content,
        created_at=message_time,
    )
    assistant_message = AIChatMessage(
        chat_id=chat.id,
        user_id=user_id,
        workspace_id=workspace_id,
        role="assistant",
        content=answer,
        actions=[],
        created_at=message_time + timedelta(microseconds=1),
    )
    session.add(user_message)
    session.add(assistant_message)
    if not existing_messages:
        chat.title = content[:80].strip() or "Nova conversa"
    chat.updated_at = assistant_message.created_at
    session.add(chat)
    session.commit()
    session.refresh(chat)
    session.refresh(user_message)
    session.refresh(assistant_message)
    return _chat_detail_payload(
        chat, [*existing_messages, user_message, assistant_message]
    )


async def stream_ai_chat_message_service(
    session: Session,
    chat_id: str,
    user_id: str,
    workspace_id: str,
    content: str,
) -> AsyncIterator[dict]:
    chat = get_ai_chat_service(session, chat_id, user_id, workspace_id)
    existing_messages = list(
        session.exec(
            select(AIChatMessage)
            .where(
                AIChatMessage.chat_id == chat.id,
                AIChatMessage.user_id == user_id,
                AIChatMessage.workspace_id == workspace_id,
            )
            .order_by(AIChatMessage.created_at, AIChatMessage.id)
        ).all()
    )
    folders = list(
        session.exec(
            select(Folder).where(
                Folder.user_id == user_id,
                Folder.workspace_id == workspace_id,
            )
        ).all()
    )
    notes = list(
        session.exec(
            select(Note).where(
                Note.user_id == user_id,
                Note.workspace_id == workspace_id,
            )
        ).all()
    )
    context = _build_workspace_context(folders, notes, content)
    history = [
        {"role": message.role, "content": message.content}
        for message in existing_messages[-HISTORY_MESSAGE_COUNT:]
    ]

    message_time = datetime.now(UTC)
    user_message = AIChatMessage(
        chat_id=chat.id,
        user_id=user_id,
        workspace_id=workspace_id,
        role="user",
        content=content,
        created_at=message_time,
    )
    session.add(user_message)
    if not existing_messages:
        chat.title = content[:80].strip() or "Nova conversa"
    session.add(chat)
    session.commit()

    answer_parts: list[str] = []
    try:
        async for text in stream_ai_chat_completion_service(history, content, context):
            answer_parts.append(text)
            yield {"type": "chunk", "text": text}
    except HTTPException as error:
        yield {"type": "error", "message": str(error.detail)}
        return

    answer = "".join(answer_parts).strip()
    if not answer:
        yield {
            "type": "error",
            "message": "O provedor de IA retornou uma resposta vazia.",
        }
        return

    assistant_message = AIChatMessage(
        chat_id=chat.id,
        user_id=user_id,
        workspace_id=workspace_id,
        role="assistant",
        content=answer,
        actions=[],
        created_at=message_time + timedelta(microseconds=1),
    )
    session.add(assistant_message)
    chat.updated_at = assistant_message.created_at
    session.add(chat)
    session.commit()
    session.refresh(chat)
    session.refresh(user_message)
    session.refresh(assistant_message)
    yield {
        "type": "done",
        "detail": _chat_detail_payload(
            chat, [*existing_messages, user_message, assistant_message]
        ),
    }
