from fastapi import HTTPException
from sqlalchemy import delete, func, update
from sqlmodel import Session, select

from src.domain.models import (
    AIChat,
    AIChatMessage,
    Collection,
    CollectionItem,
    Folder,
    Note,
    NoteImage,
    NoteTemplate,
    User,
    Workspace,
)


def delete_workspace_service(session: Session, workspace_id: str, user_id: str) -> None:
    session.exec(select(User.id).where(User.id == user_id).with_for_update()).first()
    workspace = session.exec(
        select(Workspace).where(
            Workspace.id == workspace_id,
            Workspace.user_id == user_id,
        )
    ).first()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Espaço de trabalho não encontrado")

    workspace_count = session.exec(
        select(func.count()).select_from(Workspace).where(Workspace.user_id == user_id)
    ).one()
    if workspace_count <= 1:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir o último espaço de trabalho",
        )

    session.exec(
        delete(AIChatMessage).where(AIChatMessage.workspace_id == workspace.id)
    )
    session.exec(delete(AIChat).where(AIChat.workspace_id == workspace.id))
    session.exec(delete(NoteImage).where(NoteImage.workspace_id == workspace.id))
    session.exec(
        delete(CollectionItem).where(CollectionItem.workspace_id == workspace.id)
    )
    session.exec(delete(Note).where(Note.workspace_id == workspace.id))
    session.exec(
        update(Folder).where(Folder.workspace_id == workspace.id).values(parent_id=None)
    )
    session.exec(delete(Folder).where(Folder.workspace_id == workspace.id))
    session.exec(delete(Collection).where(Collection.workspace_id == workspace.id))
    session.exec(delete(NoteTemplate).where(NoteTemplate.workspace_id == workspace.id))
    session.delete(workspace)
    session.commit()
