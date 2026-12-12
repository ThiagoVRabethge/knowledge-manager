from io import BytesIO
from zipfile import ZipFile

from fastapi import HTTPException

from tests.conftest import create_auth_headers


def test_workspaces_isolate_user_content_and_reject_other_users_workspaces(
    client, auth_headers
):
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
    created_workspace = client.post(
        "/workspaces",
        json={"name": "Research"},
        headers=auth_headers,
    )

    assert created_workspace.status_code == 200
    workspace_id = created_workspace.json()["id"]
    workspace_headers = {**auth_headers, "X-Workspace-ID": workspace_id}
    assert client.get("/notes", headers=workspace_headers).json() == []
    assert (
        client.get(
            f"/notes?workspace_id={workspace_id}",
            headers=auth_headers,
        ).json()
        == []
    )
    assert client.get("/folders/tree", headers=workspace_headers).json() == []
    assert client.get("/collections", headers=workspace_headers).json() == []
    cross_workspace_note = client.post(
        "/notes",
        json={
            "title": "Invalid folder link",
            "content": "",
            "folder_id": original_folder["id"],
        },
        headers=workspace_headers,
    )
    assert cross_workspace_note.status_code == 404

    new_note = client.post(
        "/notes",
        json={"title": "Research note", "content": "Separate workspace"},
        headers=workspace_headers,
    )
    assert new_note.status_code == 200
    assert [
        note["id"] for note in client.get("/notes", headers=workspace_headers).json()
    ] == [new_note.json()["id"]]

    workspaces = client.get("/workspaces", headers=auth_headers).json()
    default_workspace_id = next(
        workspace["id"]
        for workspace in workspaces
        if workspace["name"] == "Meu espaço de trabalho"
    )
    default_headers = {
        **auth_headers,
        "X-Workspace-ID": default_workspace_id,
    }
    assert [
        note["id"] for note in client.get("/notes", headers=default_headers).json()
    ] == [original_note["id"]]

    other_user_headers = create_auth_headers("workspace-owner@example.com")
    assert (
        client.get(
            "/notes",
            headers={**other_user_headers, "X-Workspace-ID": workspace_id},
        ).status_code
        == 404
    )
    assert (
        client.patch(
            f"/workspaces/{workspace_id}",
            json={"name": "Stolen"},
            headers=other_user_headers,
        ).status_code
        == 404
    )


def test_workspace_rename_and_delete_removes_its_content(client, auth_headers):
    default_workspace_id = client.get("/workspaces", headers=auth_headers).json()[0][
        "id"
    ]
    workspace = client.post(
        "/workspaces",
        json={"name": "Temporary"},
        headers=auth_headers,
    ).json()
    workspace_headers = {
        **auth_headers,
        "X-Workspace-ID": workspace["id"],
    }
    folder = client.post(
        "/folders",
        json={"name": "Folder"},
        headers=workspace_headers,
    ).json()
    note = client.post(
        "/notes",
        json={"title": "Workspace note", "folder_id": folder["id"]},
        headers=workspace_headers,
    ).json()
    collection = client.post(
        "/collections",
        json={"name": "Workspace links"},
        headers=workspace_headers,
    ).json()
    client.post(
        f"/collections/{collection['id']}/items",
        json={"title": "Link", "url": "https://example.com"},
        headers=workspace_headers,
    )
    template = client.post(
        "/templates",
        json={"name": "Workspace template", "content": "Private"},
        headers=workspace_headers,
    ).json()

    renamed = client.patch(
        f"/workspaces/{workspace['id']}",
        json={"name": "Renamed"},
        headers=auth_headers,
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Renamed"

    deleted = client.delete(
        f"/workspaces/{workspace['id']}",
        headers=auth_headers,
    )
    assert deleted.status_code == 200
    assert deleted.json() == {"ok": True}
    assert client.get("/notes", headers=workspace_headers).status_code == 404
    assert client.get(f"/notes/{note['id']}", headers=auth_headers).status_code == 404
    assert (
        client.get(f"/collections/{collection['id']}", headers=auth_headers).status_code
        == 404
    )
    assert (
        client.get(f"/templates/{template['id']}", headers=auth_headers).status_code
        == 404
    )
    remaining = client.get("/workspaces", headers=auth_headers).json()
    assert [item["id"] for item in remaining] == [default_workspace_id]


def test_cannot_delete_last_workspace(client, auth_headers):
    workspace = client.get("/workspaces", headers=auth_headers).json()[0]

    response = client.delete(
        f"/workspaces/{workspace['id']}",
        headers=auth_headers,
    )

    assert response.status_code == 409
    assert (
        client.get("/workspaces", headers=auth_headers).json()[0]["id"]
        == workspace["id"]
    )


def test_workspace_sort_order_is_validated_and_persisted_per_workspace(
    client, auth_headers
):
    default_workspace = client.get("/workspaces", headers=auth_headers).json()[0]
    other_workspace = client.post(
        "/workspaces",
        json={"name": "Research"},
        headers=auth_headers,
    ).json()

    updated = client.patch(
        f"/workspaces/{other_workspace['id']}",
        json={"sort_order": "created_oldest"},
        headers=auth_headers,
    )
    invalid = client.patch(
        f"/workspaces/{other_workspace['id']}",
        json={"sort_order": "random"},
        headers=auth_headers,
    )

    assert updated.status_code == 200
    assert updated.json()["sort_order"] == "created_oldest"
    assert invalid.status_code == 422
    workspaces = client.get("/workspaces", headers=auth_headers).json()
    sort_orders = {workspace["id"]: workspace["sort_order"] for workspace in workspaces}
    assert sort_orders[default_workspace["id"]] == "name_asc"
    assert sort_orders[other_workspace["id"]] == "created_oldest"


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
    monkeypatch.setattr(
        "src.controllers.sync.get_github_status_controller.exchange_github_code_service",
        lambda code: "github-token",
    )

    missing_arguments = client.post("/sync/github", json={}, headers=auth_headers)
    assert missing_arguments.status_code == 400
    assert missing_arguments.json()["detail"] == "GitHub OAuth code required"

    state = client.post(
        "/sync/github/oauth/state",
        headers=auth_headers,
    ).json()["state"]
    status = client.get(
        f"/sync/github/status?code=oauth-code&state={state}",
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
    state = client.post(
        "/sync/github/oauth/state",
        headers=auth_headers,
    ).json()["state"]
    response = client.post(
        "/sync/github",
        json={"code": "oauth-code", "state": state},
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
