from datetime import UTC, datetime

from fastapi import HTTPException
from sqlmodel import Session, select

from src.domain.models import AIChatMessage, Folder, Note
from src.schemas.ai.ai_chat_schema import AIChatSaveNoteCreate
from src.services.ai.ai_chat_service import get_ai_chat_service
from src.services.notes.extract_wiki_links_service import extract_wiki_links_service


def _new_path_segments(path: str) -> list[str]:
    if path.startswith("/") or path.endswith("/") or "\\" in path:
        raise HTTPException(
            status_code=422,
            detail="Informe um caminho relativo à raiz usando / entre as pastas.",
        )

    segments = [segment.strip() for segment in path.split("/")]
    if len(segments) > 20 or any(
        not segment or segment in {".", ".."} or len(segment) > 200
        for segment in segments
    ):
        raise HTTPException(
            status_code=422,
            detail="O caminho contém uma pasta vazia, inválida ou longa demais.",
        )
    return segments


def _resolve_new_path(
    session: Session, path: str, user_id: str, workspace_id: str
) -> Folder:
    folders = list(
        session.exec(
            select(Folder).where(
                Folder.user_id == user_id,
                Folder.workspace_id == workspace_id,
            )
        ).all()
    )
    parent_id = None
    current_folder = None

    for segment in _new_path_segments(path):
        matches = [
            folder
            for folder in folders
            if folder.parent_id == parent_id
            and folder.name.casefold() == segment.casefold()
        ]
        if len(matches) > 1:
            raise HTTPException(
                status_code=409,
                detail=f"Há mais de uma pasta chamada “{segment}” neste caminho.",
            )
        if matches:
            current_folder = matches[0]
        else:
            current_folder = Folder(
                name=segment,
                parent_id=parent_id,
                user_id=user_id,
                workspace_id=workspace_id,
            )
            session.add(current_folder)
            session.flush()
            folders.append(current_folder)
        parent_id = current_folder.id

    if current_folder is None:
        raise HTTPException(status_code=422, detail="O caminho não pode estar vazio.")
    return current_folder


def save_ai_message_as_note_service(
    session: Session,
    chat_id: str,
    message_id: str,
    user_id: str,
    workspace_id: str,
    data: AIChatSaveNoteCreate,
) -> Note:
    chat = get_ai_chat_service(session, chat_id, user_id, workspace_id)
    assistant_message = session.exec(
        select(AIChatMessage).where(
            AIChatMessage.id == message_id,
            AIChatMessage.chat_id == chat.id,
            AIChatMessage.user_id == user_id,
            AIChatMessage.workspace_id == workspace_id,
            AIChatMessage.role == "assistant",
        )
    ).first()
    if assistant_message is None:
        raise HTTPException(status_code=404, detail="Resposta da IA não encontrada")

    selected_ids = data.backlink_note_ids
    backlink_notes = []
    if selected_ids:
        backlink_notes = list(
            session.exec(
                select(Note).where(
                    Note.id.in_(selected_ids),
                    Note.user_id == user_id,
                    Note.workspace_id == workspace_id,
                )
            ).all()
        )
        if len(backlink_notes) != len(selected_ids):
            raise HTTPException(
                status_code=404,
                detail="Uma ou mais notas selecionadas não foram encontradas.",
            )

        all_notes = list(
            session.exec(
                select(Note).where(
                    Note.user_id == user_id,
                    Note.workspace_id == workspace_id,
                )
            ).all()
        )
        title_key = data.title.casefold()
        if any(note.title.casefold() == title_key for note in all_notes):
            raise HTTPException(
                status_code=409,
                detail=(
                    "Já existe uma nota com esse título; altere o título para "
                    "criar o backlink."
                ),
            )
        if "[[" in data.title or "]]" in data.title:
            raise HTTPException(
                status_code=422,
                detail="O título não pode conter delimitadores de backlink.",
            )
        title_counts: dict[str, int] = {}
        for note in all_notes:
            key = note.title.casefold()
            title_counts[key] = title_counts.get(key, 0) + 1
        if any(title_counts[note.title.casefold()] > 1 for note in backlink_notes):
            raise HTTPException(
                status_code=409,
                detail=(
                    "Não é possível adicionar backlink a uma nota com título duplicado."
                ),
            )

    folder_id = data.folder_id
    if data.new_path:
        folder_id = _resolve_new_path(session, data.new_path, user_id, workspace_id).id
    elif folder_id:
        folder = session.exec(
            select(Folder).where(
                Folder.id == folder_id,
                Folder.user_id == user_id,
                Folder.workspace_id == workspace_id,
            )
        ).first()
        if folder is None:
            raise HTTPException(status_code=404, detail="Pasta não encontrada")

    note = Note(
        title=data.title,
        content=assistant_message.content,
        folder_id=folder_id,
        user_id=user_id,
        workspace_id=workspace_id,
    )
    session.add(note)

    now = datetime.now(UTC)
    for backlink_note in backlink_notes:
        links = {
            title.casefold()
            for title in extract_wiki_links_service(backlink_note.content)
        }
        if data.title.casefold() in links:
            continue
        backlink_note.content = (
            f"{backlink_note.content.rstrip()}\n\n[[{data.title}]]"
            if backlink_note.content.strip()
            else f"[[{data.title}]]"
        )
        backlink_note.updated_at = now
        session.add(backlink_note)

    session.commit()
    session.refresh(note)
    return note
