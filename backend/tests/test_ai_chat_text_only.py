def test_ai_chat_keeps_change_requests_as_text_only(client, auth_headers, monkeypatch):
    async def fake_completion(history, message, workspace_context):
        return "Posso explicar como organizar as notas, mas não altero o espaço."

    monkeypatch.setattr(
        "src.services.ai.ai_chat_service.ai_chat_completion_service",
        fake_completion,
    )
    chat = client.post("/ai/chats", headers=auth_headers).json()

    response = client.post(
        f"/ai/chats/{chat['id']}/messages",
        json={"content": "Crie uma pasta e edite todas as minhas notas."},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assistant_message = response.json()["messages"][-1]
    assert assistant_message["content"] == (
        "Posso explicar como organizar as notas, mas não altero o espaço."
    )
    assert assistant_message["actions"] == []
    assert client.get("/folders", headers=auth_headers).json() == []
    assert client.get("/notes", headers=auth_headers).json() == []
