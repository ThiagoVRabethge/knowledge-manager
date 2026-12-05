import pytest
from fastapi import HTTPException

from src.infra.settings import settings
from src.services.ai.ai_chat_completion_service import ai_chat_completion_service


@pytest.mark.asyncio
async def test_completion_returns_text_without_enabling_tools(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "candidates": [
                    {
                        "content": {
                            "parts": [{"text": "O plano está pronto para revisão."}]
                        }
                    }
                ]
            }

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, **kwargs):
            request_data.update(kwargs["json"])
            return FakeResponse()

    request_data = {}
    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(
        "src.services.ai.ai_chat_completion_service.httpx.AsyncClient",
        lambda **kwargs: FakeClient(),
    )

    result = await ai_chat_completion_service([], "Resuma o plano", "notas do espaço")

    assert result == "O plano está pronto para revisão."
    assert "tools" not in request_data
    assert "toolConfig" not in request_data
    assert request_data["generationConfig"]["maxOutputTokens"] == 8192


@pytest.mark.asyncio
async def test_completion_fails_explicitly_without_api_key(monkeypatch):
    monkeypatch.setattr(settings, "gemini_api_key", "")

    with pytest.raises(HTTPException) as error:
        await ai_chat_completion_service([], "Olá", "")

    assert error.value.status_code == 503


@pytest.mark.asyncio
async def test_empty_completion_reports_provider_finish_reason(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "candidates": [
                    {
                        "content": {"parts": []},
                        "finishReason": "MAX_TOKENS",
                    }
                ]
            }

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, **kwargs):
            return FakeResponse()

    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(
        "src.services.ai.ai_chat_completion_service.httpx.AsyncClient",
        lambda **kwargs: FakeClient(),
    )

    with pytest.raises(HTTPException) as error:
        await ai_chat_completion_service([], "Olá", "")

    assert error.value.status_code == 502
    assert "MAX_TOKENS" in error.value.detail
