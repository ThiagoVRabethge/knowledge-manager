from tests.conftest import create_auth_headers


def test_ai_chat_uses_workspace_notes_and_persists_messages(
    client, auth_headers, monkeypatch
):
    async def fake_completion(history, message, workspace_context):
        assert history == []
        assert message == "Resuma o planejamento"
        assert "Projetos/Planejamento" in workspace_context
        assert "Revisão trimestral" in workspace_context
        assert "metas do trimestre" in workspace_context
        return "O planejamento define as metas do trimestre."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    folder = client.post(
        "/folders", json={"name": "Projetos"}, headers=auth_headers
    ).json()
    nested_folder = client.post(
        "/folders",
        json={"name": "Planejamento", "parent_id": folder["id"]},
        headers=auth_headers,
    ).json()
    client.post(
        "/notes",
        json={
            "title": "Revisão trimestral",
            "content": "As metas do trimestre são reduzir custos e melhorar suporte.",
            "folder_id": nested_folder["id"],
        },
        headers=auth_headers,
    )
    chat = client.post("/ai/chats", headers=auth_headers)
    assert chat.status_code == 200

    response = client.post(
        f"/ai/chats/{chat.json()['id']}/messages",
        json={"content": "Resuma o planejamento"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    detail = response.json()
    assert detail["title"] == "Resuma o planejamento"
    assert [message["role"] for message in detail["messages"]] == [
        "user",
        "assistant",
    ]
    assert detail["messages"][-1]["content"] == (
        "O planejamento define as metas do trimestre."
    )
    saved_chat = client.get(f"/ai/chats/{chat.json()['id']}", headers=auth_headers)
    assert saved_chat.status_code == 200
    assert saved_chat.json()["messages"] == detail["messages"]


def test_ai_chats_are_isolated_by_workspace(client, auth_headers):
    chat = client.post("/ai/chats", headers=auth_headers).json()
    workspace = client.post(
        "/workspaces", json={"name": "Outro espaço"}, headers=auth_headers
    ).json()
    other_workspace_headers = {
        **auth_headers,
        "X-Workspace-ID": workspace["id"],
    }

    assert client.get("/ai/chats", headers=other_workspace_headers).json() == []
    assert (
        client.get(
            f"/ai/chats/{chat['id']}", headers=other_workspace_headers
        ).status_code
        == 404
    )


def test_ai_chat_context_excludes_other_workspace_notes(
    client, auth_headers, monkeypatch
):
    client.post(
        "/notes",
        json={"title": "Segredo", "content": "CONTEUDO_PRIVADO_DE_OUTRO_ESPACO"},
        headers=auth_headers,
    )
    workspace = client.post(
        "/workspaces", json={"name": "Espaço isolado"}, headers=auth_headers
    ).json()
    isolated_headers = {**auth_headers, "X-Workspace-ID": workspace["id"]}

    async def fake_completion(history, message, workspace_context):
        assert "CONTEUDO_PRIVADO_DE_OUTRO_ESPACO" not in workspace_context
        return "Não encontrei essa informação neste espaço."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    chat = client.post("/ai/chats", headers=isolated_headers).json()
    response = client.post(
        f"/ai/chats/{chat['id']}/messages",
        json={"content": "O que há nas notas?"},
        headers=isolated_headers,
    )

    assert response.status_code == 200


def test_ai_chats_are_isolated_by_user(client):
    owner_headers = create_auth_headers("ai-chat-owner@example.com")
    other_headers = create_auth_headers("ai-chat-other@example.com")
    chat = client.post("/ai/chats", headers=owner_headers).json()

    response = client.get(f"/ai/chats/{chat['id']}", headers=other_headers)

    assert response.status_code == 404


def test_ai_chat_stream_returns_chunks_and_persists_answer(
    client, auth_headers, monkeypatch
):
    async def fake_stream(history, message, workspace_context):
        yield "Resposta "
        yield "em partes."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.stream_ai_chat_completion_service",
        fake_stream,
    )
    chat = client.post("/ai/chats", headers=auth_headers).json()

    response = client.post(
        f"/ai/chats/{chat['id']}/messages/stream",
        json={"content": "Explique o resumo"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "event: chunk" in response.text
    assert "Resposta " in response.text
    assert "em partes." in response.text
    assert "event: done" in response.text

    saved_chat = client.get(f"/ai/chats/{chat['id']}", headers=auth_headers).json()
    assert saved_chat["messages"][-1]["content"] == "Resposta em partes."
