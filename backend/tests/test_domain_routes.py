from io import BytesIO
from zipfile import ZipFile

from fastapi import HTTPException

from tests.conftest import create_auth_headers


def test_boxes_isolate_user_content_and_reject_other_users_boxes(client, auth_headers):
    original_note = client.post(
        "/notes",
        json={"title": "Private notes", "content": "Default workspace"},
        headers=auth_headers,
    ).json()
    original_folder = client.post(
        "/folders",
        json={"name": "Default folder"},
        headers=auth_headers,
    ).json()
    created_box = client.post(
        "/boxes",
        json={"name": "Research"},
        headers=auth_headers,
    )

    assert created_box.status_code == 200
    box_id = created_box.json()["id"]
    box_headers = {**auth_headers, "X-Box-ID": box_id}
    assert client.get("/notes", headers=box_headers).json() == []
    assert client.get(f"/notes?box_id={box_id}", headers=auth_headers).json() == []
    assert client.get("/folders/tree", headers=box_headers).json() == []
    assert client.get("/collections", headers=box_headers).json() == []
    cross_box_note = client.post(
        "/notes",
        json={
            "title": "Invalid folder link",
            "content": "",
            "folder_id": original_folder["id"],
        },
        headers=box_headers,
    )
    assert cross_box_note.status_code == 404

    new_note = client.post(
        "/notes",
        json={"title": "Research note", "content": "Separate box"},
        headers=box_headers,
    )
    assert new_note.status_code == 200
    assert [
        note["id"] for note in client.get("/notes", headers=box_headers).json()
    ] == [new_note.json()["id"]]

    default_boxes = client.get("/boxes", headers=auth_headers).json()
    default_box_id = next(
        box["id"] for box in default_boxes if box["name"] == "Meu espaço"
    )
    default_headers = {**auth_headers, "X-Box-ID": default_box_id}
    assert [
        note["id"] for note in client.get("/notes", headers=default_headers).json()
    ] == [original_note["id"]]

    other_user_headers = create_auth_headers("box-owner@example.com")
    assert (
        client.get(
            "/notes",
            headers={**other_user_headers, "X-Box-ID": box_id},
        ).status_code
        == 404
    )


def test_collection_routes_preserve_items_and_owner_checks(client, auth_headers):
    collection = client.post(
        "/collections",
        json={"name": "Reading"},
        headers=auth_headers,
    ).json()
    item_response = client.post(
        f"/collections/{collection['id']}/items",
        json={"title": "FastAPI", "url": "https://fastapi.tiangolo.com"},
        headers=auth_headers,
    )

    assert item_response.status_code == 200
    item = item_response.json()
    collection_response = client.get(
        f"/collections/{collection['id']}",
        headers=auth_headers,
    )
    assert collection_response.json()["items"][0]["id"] == item["id"]

    other_user_headers = create_auth_headers("other@example.com")
    hidden_item = client.patch(
        f"/collections/items/{item['id']}",
        json={"title": "Private"},
        headers=other_user_headers,
    )
    assert hidden_item.status_code == 404

    updated_item = client.patch(
        f"/collections/items/{item['id']}",
        json={"title": "FastAPI docs"},
        headers=auth_headers,
    )
    assert updated_item.json()["title"] == "FastAPI docs"
    assert client.delete(
        f"/collections/items/{item['id']}", headers=auth_headers
    ).json() == {"ok": True}


def test_template_routes_enforce_ownership_and_support_updates(client, auth_headers):
    template = client.post(
        "/templates",
        json={"name": "Daily", "content": "## Notes"},
        headers=auth_headers,
    ).json()

    updated = client.patch(
        f"/templates/{template['id']}",
        json={"name": "Daily journal"},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Daily journal"

    other_user_headers = create_auth_headers("template-reader@example.com")
    assert (
        client.get(
            f"/templates/{template['id']}",
            headers=other_user_headers,
        ).status_code
        == 404
    )
    assert client.delete(
        f"/templates/{template['id']}", headers=auth_headers
    ).json() == {"ok": True}


def test_share_and_export_routes_return_note_and_markdown_archive(client, auth_headers):
    shared = client.post(
        "/share/note",
        json={"title": "Shared link", "url": "https://example.com", "text": "Read"},
        headers=auth_headers,
    )
    assert shared.status_code == 200
    assert shared.json()["content"] == "https://example.com\n\nRead"

    folder = client.post(
        "/folders",
        json={"name": "Export"},
        headers=auth_headers,
    ).json()
    client.post(
        "/notes",
        json={"title": "Archive note", "content": "Useful", "folder_id": folder["id"]},
        headers=auth_headers,
    )
    response = client.get("/export/markdown", headers=auth_headers)

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    with ZipFile(BytesIO(response.content)) as archive:
        note_path = next(
            name for name in archive.namelist() if name.endswith("Archive note.md")
        )
        assert archive.read(note_path).decode() == "# Archive note\n\nUseful"


def test_ai_route_uses_authenticated_generation_service(
    client, auth_headers, monkeypatch
):
    async def generate(prompt: str, context: str) -> str:
        return f"{prompt}: {context}"

    monkeypatch.setattr(
        "src.controllers.ai.generate_ai_controller.generate_ai_text_service",
        generate,
    )
    response = client.post(
        "/ai/generate",
        json={"prompt": "Continue", "context": "Draft"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json() == {"text": "Continue: Draft"}


def test_github_sync_status_and_required_arguments(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "src.controllers.sync.get_github_status_controller.get_github_sync_status_service",
        lambda access_token: {"synced": False, "repo_exists": False},
    )

    missing_arguments = client.post("/sync/github", json={}, headers=auth_headers)
    assert missing_arguments.status_code == 400
    assert missing_arguments.json()["detail"] == "GitHub access_token or code required"

    status = client.get(
        "/sync/github/status?access_token=github-token",
        headers=auth_headers,
    )
    assert status.status_code == 200
    assert status.json() == {"synced": False, "repo_exists": False}


def test_github_sync_preserves_expected_http_errors(client, auth_headers, monkeypatch):
    def raise_not_found(*args):
        raise HTTPException(status_code=404, detail="User not found")

    monkeypatch.setattr(
        "src.routes.sync.sync_github_route.sync_github_controller",
        raise_not_found,
    )
    response = client.post(
        "/sync/github",
        json={"access_token": "github-token"},
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
