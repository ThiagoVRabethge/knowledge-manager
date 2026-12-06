import httpx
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
        "src.services.ai.gemini_client.httpx.AsyncClient",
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
        "src.services.ai.gemini_client.httpx.AsyncClient",
        lambda **kwargs: FakeClient(),
    )

    with pytest.raises(HTTPException) as error:
        await ai_chat_completion_service([], "Olá", "")

    assert error.value.status_code == 502
    assert "MAX_TOKENS" in error.value.detail


@pytest.mark.asyncio
async def test_completion_tries_another_key_after_quota_response(monkeypatch):
    class FakeResponse:
        def __init__(self, status_code):
            self.status_code = status_code

        def raise_for_status(self):
            if self.status_code >= 400:
                request = httpx.Request("POST", "https://example.test")
                response = httpx.Response(self.status_code, request=request)
                raise httpx.HTTPStatusError(
                    "quota exceeded", request=request, response=response
                )

        def json(self):
            return {
                "candidates": [
                    {"content": {"parts": [{"text": "Resposta alternativa."}]}}
                ]
            }

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, **kwargs):
            attempts.append((url, kwargs["params"]["key"]))
            return FakeResponse(429 if len(attempts) == 1 else 200)

    attempts = []
    monkeypatch.setattr(settings, "gemini_api_key", "primary-key")
    monkeypatch.setattr(settings, "gemini_api_keys", "fallback-key")
    monkeypatch.setattr(
        "src.services.ai.gemini_client.httpx.AsyncClient",
        lambda **kwargs: FakeClient(),
    )

    result = await ai_chat_completion_service([], "Olá", "")

    assert result == "Resposta alternativa."
    assert [key for _, key in attempts] == ["primary-key", "fallback-key"]


@pytest.mark.asyncio
async def test_completion_tries_fallback_model_after_timeout(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "candidates": [
                    {"content": {"parts": [{"text": "Resposta alternativa."}]}}
                ]
            }

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, **kwargs):
            attempts.append(url)
            if len(attempts) == 1:
                request = httpx.Request("POST", url)
                raise httpx.ReadTimeout("timed out", request=request)
            return FakeResponse()

    attempts = []
    monkeypatch.setattr(settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(settings, "gemini_api_keys", "")
    monkeypatch.setattr(settings, "gemini_model", "primary-model")
    monkeypatch.setattr(settings, "gemini_fallback_models", "fallback-model")
    monkeypatch.setattr(
        "src.services.ai.gemini_client.httpx.AsyncClient",
        lambda **kwargs: FakeClient(),
    )

    result = await ai_chat_completion_service([], "Olá", "")

    assert result == "Resposta alternativa."
    assert "models/primary-model:" in attempts[0]
    assert "models/fallback-model:" in attempts[1]
