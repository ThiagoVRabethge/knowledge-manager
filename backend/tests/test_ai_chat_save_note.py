def test_saving_ai_response_creates_path_and_adds_multiple_backlinks(
    client, auth_headers, monkeypatch
):
    async def fake_completion(history, message, workspace_context):
        return "## Plano de ação\n\nConteúdo escrito pela IA."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    first_note = client.post(
        "/notes",
        json={"title": "Planejamento", "content": "Conteúdo anterior."},
        headers=auth_headers,
    ).json()
    second_note = client.post(
        "/notes",
        json={"title": "Pesquisa", "content": "Anotações existentes."},
        headers=auth_headers,
    ).json()
    chat = client.post("/ai/chats", headers=auth_headers).json()
    detail = client.post(
        f"/ai/chats/{chat['id']}/messages",
        json={"content": "Prepare um plano."},
        headers=auth_headers,
    ).json()
    message = detail["messages"][-1]

    response = client.post(
        f"/ai/chats/{chat['id']}/messages/{message['id']}/save-as-note",
        json={
            "title": "Plano de ação",
            "new_path": "Projetos/IA/Planejamento",
            "backlink_note_ids": [first_note["id"], second_note["id"]],
        },
        headers=auth_headers,
    )

    assert response.status_code == 200
    saved_note = response.json()
    assert saved_note["content"] == "## Plano de ação\n\nConteúdo escrito pela IA."

    for existing_note, original_content in [
        (first_note, "Conteúdo anterior."),
        (second_note, "Anotações existentes."),
    ]:
        updated = client.get(
            f"/notes/{existing_note['id']}", headers=auth_headers
        ).json()
        assert updated["content"] == (f"{original_content}\n\n[[Plano de ação]]")
        backlinks = client.get(
            f"/notes/{saved_note['id']}/backlinks", headers=auth_headers
        ).json()
        assert existing_note["title"] in [item["title"] for item in backlinks]

    tree = client.get("/folders/tree", headers=auth_headers).json()
    projects = next(folder for folder in tree if folder["name"] == "Projetos")
    ai_folder = next(
        folder for folder in projects["children"] if folder["name"] == "IA"
    )
    planning_folder = ai_folder["children"][0]
    assert planning_folder["name"] == "Planejamento"
    assert planning_folder["notes"][0]["id"] == saved_note["id"]


def test_saving_ai_response_rejects_cross_workspace_backlink_without_changes(
    client, auth_headers, monkeypatch
):
    async def fake_completion(history, message, workspace_context):
        return "Resposta para salvar."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    workspace_a = client.post(
        "/workspaces", json={"name": "Espaço A"}, headers=auth_headers
    ).json()
    workspace_b = client.post(
        "/workspaces", json={"name": "Espaço B"}, headers=auth_headers
    ).json()
    current_headers = {
        **auth_headers,
        "X-Workspace-ID": workspace_a["id"],
    }
    other_headers = {**auth_headers, "X-Workspace-ID": workspace_b["id"]}
    foreign_note = client.post(
        "/notes",
        json={"title": "Nota externa", "content": "Não deve ser alterada."},
        headers=other_headers,
    ).json()

    chat = client.post("/ai/chats", headers=current_headers).json()
    detail = client.post(
        f"/ai/chats/{chat['id']}/messages",
        json={"content": "Responda."},
        headers=current_headers,
    ).json()
    message = detail["messages"][-1]
    response = client.post(
        f"/ai/chats/{chat['id']}/messages/{message['id']}/save-as-note",
        json={
            "title": "Resposta salva",
            "new_path": "Rascunhos/IA",
            "backlink_note_ids": [foreign_note["id"]],
        },
        headers=current_headers,
    )

    assert response.status_code == 404
    assert client.get("/folders", headers=current_headers).json() == []
    assert client.get("/notes", headers=current_headers).json() == []


def test_saving_ai_response_rejects_invalid_path_without_partial_creation(
    client, auth_headers, monkeypatch
):
    async def fake_completion(history, message, workspace_context):
        return "Resposta para salvar."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    chat = client.post("/ai/chats", headers=auth_headers).json()
    detail = client.post(
        f"/ai/chats/{chat['id']}/messages",
        json={"content": "Responda."},
        headers=auth_headers,
    ).json()
    message = detail["messages"][-1]

    response = client.post(
        f"/ai/chats/{chat['id']}/messages/{message['id']}/save-as-note",
        json={
            "title": "Resposta salva",
            "new_path": "Rascunhos/../Privado",
        },
        headers=auth_headers,
    )

    assert response.status_code == 422
    assert client.get("/folders", headers=auth_headers).json() == []
    assert client.get("/notes", headers=auth_headers).json() == []
