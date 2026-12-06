from tests.conftest import create_auth_headers


def test_create_folder(client, auth_headers):
    resp = client.post("/folders", json={"name": "Principal"}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Principal"


def test_list_folders(client, auth_headers):
    client.post("/folders", json={"name": "A"}, headers=auth_headers)
    client.post("/folders", json={"name": "B"}, headers=auth_headers)
    resp = client.get("/folders", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_nested_folders(client, auth_headers):
    parent = client.post("/folders", json={"name": "Pai"}, headers=auth_headers).json()
    child = client.post(
        "/folders",
        json={"name": "Filho", "parent_id": parent["id"]},
        headers=auth_headers,
    ).json()
    assert child["parent_id"] == parent["id"]


def test_move_folder_to_another_parent(client, auth_headers):
    source_parent = client.post(
        "/folders", json={"name": "Origem"}, headers=auth_headers
    ).json()
    destination = client.post(
        "/folders", json={"name": "Destino"}, headers=auth_headers
    ).json()
    folder = client.post(
        "/folders",
        json={"name": "Mover", "parent_id": source_parent["id"]},
        headers=auth_headers,
    ).json()

    response = client.patch(
        f"/folders/{folder['id']}",
        json={"parent_id": destination["id"]},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["parent_id"] == destination["id"]

    moved_to_root = client.patch(
        f"/folders/{folder['id']}",
        json={"parent_id": None},
        headers=auth_headers,
    )
    assert moved_to_root.status_code == 200
    assert moved_to_root.json()["parent_id"] is None


def test_cannot_move_folder_into_itself_or_descendant(client, auth_headers):
    parent = client.post(
        "/folders", json={"name": "Pai"}, headers=auth_headers
    ).json()
    child = client.post(
        "/folders",
        json={"name": "Filho", "parent_id": parent["id"]},
        headers=auth_headers,
    ).json()

    into_self = client.patch(
        f"/folders/{parent['id']}",
        json={"parent_id": parent["id"]},
        headers=auth_headers,
    )
    into_descendant = client.patch(
        f"/folders/{parent['id']}",
        json={"parent_id": child["id"]},
        headers=auth_headers,
    )

    assert into_self.status_code == 422
    assert into_descendant.status_code == 422
    assert client.get("/folders/tree", headers=auth_headers).json()[0]["id"] == parent[
        "id"
    ]


def test_cannot_move_folder_into_another_users_folder(client, auth_headers):
    folder = client.post(
        "/folders", json={"name": "Minha"}, headers=auth_headers
    ).json()
    other_headers = create_auth_headers("other-folder-owner@example.com")
    other_folder = client.post(
        "/folders", json={"name": "Privada"}, headers=other_headers
    ).json()

    response = client.patch(
        f"/folders/{folder['id']}",
        json={"parent_id": other_folder["id"]},
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert client.get(f"/folders/{folder['id']}", headers=auth_headers).json()[
        "parent_id"
    ] is None


def test_folder_tree(client, auth_headers):
    parent = client.post("/folders", json={"name": "Pai"}, headers=auth_headers).json()
    client.post(
        "/folders",
        json={"name": "Filho", "parent_id": parent["id"]},
        headers=auth_headers,
    )
    resp = client.get("/folders/tree", headers=auth_headers)
    assert resp.status_code == 200
    tree = resp.json()
    assert len(tree) == 1
    assert len(tree[0]["children"]) == 1


def test_delete_folder(client, auth_headers):
    folder = client.post("/folders", json={"name": "Del"}, headers=auth_headers).json()
    resp = client.delete(f"/folders/{folder['id']}", headers=auth_headers)
    assert resp.status_code == 200
    resp = client.get("/folders", headers=auth_headers)
    assert len(resp.json()) == 0


def test_delete_folder_keeps_notes_and_subfolders(client, auth_headers):
    parent = client.post("/folders", json={"name": "Pai"}, headers=auth_headers).json()
    child = client.post(
        "/folders",
        json={"name": "Filho", "parent_id": parent["id"]},
        headers=auth_headers,
    ).json()
    note = client.post(
        "/notes",
        json={
            "title": "Nota preservada",
            "content": "Conteúdo",
            "folder_id": parent["id"],
        },
        headers=auth_headers,
    ).json()

    deleted = client.delete(f"/folders/{parent['id']}", headers=auth_headers)

    assert deleted.status_code == 200
    assert (
        client.get(f"/notes/{note['id']}", headers=auth_headers).json()["folder_id"]
        is None
    )
    tree = client.get("/folders/tree", headers=auth_headers).json()
    assert [folder["id"] for folder in tree] == [child["id"]]


def test_cannot_access_other_user_folder(client):
    h1 = create_auth_headers("u1@t.com")
    f = client.post("/folders", json={"name": "Private"}, headers=h1).json()

    h2 = create_auth_headers("u2@t.com")

    resp = client.get(f"/folders/{f['id']}", headers=h2)
    assert resp.status_code == 404
