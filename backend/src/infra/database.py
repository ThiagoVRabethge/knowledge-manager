from collections.abc import Generator

from fastapi import HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.orm import with_loader_criteria
from sqlmodel import Session, SQLModel, create_engine, select

from src.domain.models import (
    AIChat,
    AIChatMessage,
    Collection,
    CollectionItem,
    Folder,
    Note,
    NoteImage,
    NoteTemplate,
    Workspace,
)
from src.infra.settings import settings

is_sqlite = settings.database_url.startswith("sqlite")

WORKSPACE_SCOPED_MODELS = (
    AIChat,
    AIChatMessage,
    Folder,
    Note,
    NoteImage,
    Collection,
    CollectionItem,
    NoteTemplate,
)


def database_url_for_driver(database_url: str) -> str:
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


engine = create_engine(
    database_url_for_driver(settings.database_url),
    echo=False,
    connect_args={"check_same_thread": False} if is_sqlite else {},
    pool_pre_ping=True,
)


@event.listens_for(SQLAlchemySession, "do_orm_execute")
def scope_queries_to_workspace(execute_state) -> None:
    workspace_id = execute_state.session.info.get("workspace_id")
    if not workspace_id or not execute_state.is_select:
        return

    execute_state.statement = execute_state.statement.options(
        *(
            with_loader_criteria(
                model,
                lambda row: row.workspace_id == workspace_id,
                include_aliases=True,
            )
            for model in WORKSPACE_SCOPED_MODELS
        )
    )


@event.listens_for(SQLAlchemySession, "before_flush")
def assign_workspace_to_new_records(session, flush_context, instances) -> None:
    workspace_id = session.info.get("workspace_id")
    default_workspaces_by_user: dict[str, Workspace] = {}
    records = list(session.new)

    for record in records:
        if not isinstance(record, WORKSPACE_SCOPED_MODELS):
            continue
        if (
            workspace_id
            and record.workspace_id is not None
            and record.workspace_id != workspace_id
        ):
            raise HTTPException(status_code=404, detail="Resource not found")
        if record.workspace_id is not None:
            continue

        target_workspace_id = workspace_id
        if not target_workspace_id:
            user_id = getattr(record, "user_id", None)
            if not user_id:
                parent_model = Note if isinstance(record, NoteImage) else Collection
                parent_id = (
                    record.note_id
                    if isinstance(record, NoteImage)
                    else record.collection_id
                )
                parent = next(
                    (
                        item
                        for item in session.new
                        if isinstance(item, parent_model) and item.id == parent_id
                    ),
                    None,
                )
                if parent is None:
                    parent = session.get(parent_model, parent_id)
                user_id = parent.user_id if parent else None
            if not user_id:
                raise HTTPException(status_code=404, detail="Parent resource not found")

            default_workspace = default_workspaces_by_user.get(user_id)
            if default_workspace is None:
                default_workspace = (
                    session.execute(
                        select(Workspace)
                        .where(Workspace.user_id == user_id)
                        .order_by(Workspace.created_at, Workspace.id)
                    )
                    .scalars()
                    .first()
                )
            if default_workspace is None:
                default_workspace = Workspace(
                    name="Meu espaço de trabalho", user_id=user_id
                )
                session.add(default_workspace)
            default_workspaces_by_user[user_id] = default_workspace
            target_workspace_id = default_workspace.id

        record.workspace_id = target_workspace_id

    related_fields = (
        (AIChatMessage, "chat_id", AIChat),
        (Folder, "parent_id", Folder),
        (Note, "folder_id", Folder),
        (NoteImage, "note_id", Note),
        (CollectionItem, "collection_id", Collection),
    )
    for record in (*records, *session.dirty):
        if not isinstance(record, WORKSPACE_SCOPED_MODELS):
            continue
        for record_model, field_name, parent_model in related_fields:
            if not isinstance(record, record_model):
                continue
            parent_id = getattr(record, field_name)
            if not parent_id:
                continue
            parent = next(
                (
                    item
                    for item in session.new
                    if isinstance(item, parent_model) and item.id == parent_id
                ),
                None,
            )
            if parent is None:
                parent = session.get(parent_model, parent_id)
            if parent is None or parent.workspace_id != record.workspace_id:
                raise HTTPException(status_code=404, detail="Parent resource not found")


def init_db() -> None:
    from src.domain import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
