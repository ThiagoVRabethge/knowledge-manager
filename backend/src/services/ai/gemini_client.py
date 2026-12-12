import json
import logging
from collections.abc import AsyncIterator

import httpx

from src.infra.settings import settings

logger = logging.getLogger(__name__)

DEFAULT_GEMINI_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
)


def _configured_values(configured: str) -> list[str]:
    return list(
        dict.fromkeys(value.strip() for value in configured.split(",") if value.strip())
    )


async def generate_gemini_content(
    body: dict[str, object],
    timeout: float,
) -> httpx.Response:
    api_keys = _configured_values(settings.gemini_api_keys)
    if not api_keys:
        raise ValueError("GEMINI_API_KEYS not configured in .env")

    last_error: httpx.HTTPStatusError | httpx.RequestError | None = None

    async with httpx.AsyncClient(timeout=timeout) as client:
        for model in DEFAULT_GEMINI_MODELS:
            for key_index, api_key in enumerate(api_keys, start=1):
                url = (
                    "https://generativelanguage.googleapis.com/v1beta/"
                    f"models/{model}:generateContent"
                )
                try:
                    response = await client.post(
                        url,
                        headers={"Content-Type": "application/json"},
                        params={"key": api_key},
                        json=body,
                    )
                    response.raise_for_status()
                    return response
                except httpx.HTTPStatusError as error:
                    status_code = error.response.status_code
                    retryable_status = status_code in {401, 403, 404, 408, 429}
                    if not retryable_status and status_code < 500:
                        raise
                    last_error = error
                    logger.warning(
                        "Gemini request failed; trying fallback "
                        "(model=%s, key_index=%s, status=%s)",
                        model,
                        key_index,
                        status_code,
                    )
                except httpx.RequestError as error:
                    last_error = error
                    logger.warning(
                        "Gemini request failed; trying fallback "
                        "(model=%s, key_index=%s, error=%s)",
                        model,
                        key_index,
                        type(error).__name__,
                    )

    if last_error is None:
        raise RuntimeError("No Gemini API keys are configured")
    raise last_error


async def stream_gemini_content(
    body: dict[str, object],
    timeout: float,
) -> AsyncIterator[str]:
    api_keys = _configured_values(settings.gemini_api_keys)
    if not api_keys:
        raise ValueError("GEMINI_API_KEYS not configured in .env")

    last_error: httpx.HTTPStatusError | httpx.RequestError | None = None

    async with httpx.AsyncClient(timeout=timeout) as client:
        for model in DEFAULT_GEMINI_MODELS:
            for key_index, api_key in enumerate(api_keys, start=1):
                url = (
                    "https://generativelanguage.googleapis.com/v1beta/"
                    f"models/{model}:streamGenerateContent"
                )
                try:
                    async with client.stream(
                        "POST",
                        url,
                        headers={
                            "Content-Type": "application/json",
                            "Accept": "text/event-stream",
                        },
                        params={"key": api_key, "alt": "sse"},
                        json=body,
                    ) as response:
                        response.raise_for_status()
                        async for line in response.aiter_lines():
                            if not line.startswith("data:"):
                                continue
                            payload = line[5:].strip()
                            if not payload or payload == "[DONE]":
                                continue
                            try:
                                data = json.loads(payload)
                            except json.JSONDecodeError:
                                continue
                            candidates = data.get("candidates", [])
                            if not candidates:
                                continue
                            parts = (candidates[0].get("content") or {}).get(
                                "parts"
                            ) or []
                            for part in parts:
                                text = part.get("text")
                                if text:
                                    yield text
                        return
                except httpx.HTTPStatusError as error:
                    status_code = error.response.status_code
                    retryable_status = status_code in {401, 403, 404, 408, 429}
                    if not retryable_status and status_code < 500:
                        raise
                    last_error = error
                    logger.warning(
                        "Gemini streaming request failed; trying fallback "
                        "(model=%s, key_index=%s, status=%s)",
                        model,
                        key_index,
                        status_code,
                    )
                except httpx.RequestError as error:
                    last_error = error
                    logger.warning(
                        "Gemini streaming request failed; trying fallback "
                        "(model=%s, key_index=%s, error=%s)",
                        model,
                        key_index,
                        type(error).__name__,
                    )

    if last_error is None:
        raise RuntimeError("No Gemini API keys are configured")
    raise last_error
