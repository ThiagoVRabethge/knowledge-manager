from collections.abc import Generator

from fastapi import HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session as SQLAlchemySession
from sqlalchemy.orm import with_loader_criteria
from sqlmodel import Session, SQLModel, create_engine, select

from src.domain.models import (
    Box,
    Collection,
    CollectionItem,
    Folder,
    Note,
    NoteImage,
    NoteTemplate,
)
from src.infra.settings import settings

is_sqlite = settings.database_url.startswith("sqlite")

BOX_SCOPED_MODELS = (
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
def scope_queries_to_box(execute_state) -> None:
    box_id = execute_state.session.info.get("box_id")
    if not box_id or not execute_state.is_select:
        return

    execute_state.statement = execute_state.statement.options(
        *(
            with_loader_criteria(
                model,
                lambda row: row.box_id == box_id,
                include_aliases=True,
            )
            for model in BOX_SCOPED_MODELS
        )
    )


@event.listens_for(SQLAlchemySession, "before_flush")
def assign_box_to_new_records(session, flush_context, instances) -> None:
    box_id = session.info.get("box_id")
    default_boxes_by_user: dict[str, Box] = {}
    records = list(session.new)

    for record in records:
        if not isinstance(record, BOX_SCOPED_MODELS):
            continue
        if box_id and record.box_id is not None and record.box_id != box_id:
            raise HTTPException(status_code=404, detail="Resource not found")
        if record.box_id is not None:
            continue

        target_box_id = box_id
        if not target_box_id:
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

            default_box = default_boxes_by_user.get(user_id)
            if default_box is None:
                default_box = (
                    session.execute(
                        select(Box)
                        .where(Box.user_id == user_id)
                        .order_by(Box.created_at, Box.id)
                    )
                    .scalars()
                    .first()
                )
            if default_box is None:
                default_box = Box(name="Meu espaço", user_id=user_id)
                session.add(default_box)
            default_boxes_by_user[user_id] = default_box
            target_box_id = default_box.id

        record.box_id = target_box_id

    related_fields = (
        (Folder, "parent_id", Folder),
        (Note, "folder_id", Folder),
        (NoteImage, "note_id", Note),
        (CollectionItem, "collection_id", Collection),
    )
    for record in (*records, *session.dirty):
        if not isinstance(record, BOX_SCOPED_MODELS):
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
            if parent is None or parent.box_id != record.box_id:
                raise HTTPException(status_code=404, detail="Parent resource not found")


def init_db() -> None:
    from src.domain import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
