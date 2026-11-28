import pytest
from fastapi import HTTPException
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.domain.models import Folder, Note, User
from app.main import app
from app.use_cases.github_sync import GithubSyncUseCase
from src.infra.database import get_session
from src.infra.security import get_current_user
from src.schemas.notes.note_create_schema import NoteCreate
from src.services.notes.create_note_service import create_note_service
from src.services.notes.find_backlinks_service import find_backlinks_service
from src.services.notes.find_linked_notes_service import find_linked_notes_service
from src.services.notes.get_note_by_id_service import get_note_by_id_service
from src.services.notes.get_notes_service import get_notes_service
from src.services.notes.search_notes_service import search_notes_service


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db_session:
        yield db_session
    SQLModel.metadata.drop_all(engine)
    engine.dispose()


def create_user(session: Session, email: str) -> User:
    user = User(email=email, hashed_password="unused")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def test_note_create_search_and_folder_filter(session, monkeypatch):
    monkeypatch.setattr(GithubSyncUseCase, "sync_user_data", lambda self, user_id: None)
    user = create_user(session, "notes@example.com")
    folder = Folder(id="folder-1", name="Folder", user_id=user.id)
    session.add(folder)
    session.commit()

    note = create_note_service(
        NoteCreate(
            title="Python notes",
            content="Useful reference",
            folder_id=folder.id,
        ),
        user.id,
        session,
    )

    assert [item.id for item in get_notes_service(session, user.id, "folder-1")] == [
        note.id
    ]
    assert [
        item.id for item in search_notes_service(session, user.id, "REFERENCE")
    ] == [note.id]


def test_note_lookup_hides_notes_owned_by_another_user(session):
    owner = create_user(session, "owner@example.com")
    other_user = create_user(session, "other@example.com")
    note = Note(title="Private", content="", user_id=owner.id)
    session.add(note)
    session.commit()
    session.refresh(note)

    with pytest.raises(HTTPException) as error:
        get_note_by_id_service(session, note.id, other_user.id)

    assert error.value.status_code == 404


def test_wiki_link_services_deduplicate_links_and_find_backlinks():
    target = Note(id="target", title="Target", content="", user_id="user")
    source = Note(
        id="source",
        title="Source",
        content="[[Target]] and [[target]]",
        user_id="user",
    )

    assert find_linked_notes_service(source.content, [target, source]) == [target]
    assert find_backlinks_service(target, [target, source]) == [source]


def test_note_routes_preserve_http_contract(client, session, monkeypatch):
    user = create_user(session, "routes@example.com")

    def override_session():
        yield session

    monkeypatch.setitem(app.dependency_overrides, get_session, override_session)
    monkeypatch.setitem(app.dependency_overrides, get_current_user, lambda: user)
    monkeypatch.setattr(GithubSyncUseCase, "sync_user_data", lambda self, user_id: None)

    target_response = client.post(
        "/notes", json={"title": "Target", "content": "target body"}
    )
    source_response = client.post(
        "/notes", json={"title": "Source", "content": "See [[Target]]"}
    )
    target_id = target_response.json()["id"]
    source_id = source_response.json()["id"]

    assert target_response.status_code == 200
    assert source_response.status_code == 200
    assert len(client.get("/notes").json()) == 2
    assert len(client.get("/notes/search?q=source").json()) == 1
    assert client.get(f"/notes/{source_id}").status_code == 200
    assert client.get(f"/notes/{source_id}/links").json()[0]["title"] == "Target"
    assert client.get(f"/notes/{target_id}/backlinks").json()[0]["title"] == "Source"

    updated = client.patch(
        f"/notes/{source_id}",
        json={"title": "Source updated"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Source updated"

    deleted = client.delete(f"/notes/{target_id}")
    assert deleted.status_code == 200
    assert deleted.json() == {"ok": True}
