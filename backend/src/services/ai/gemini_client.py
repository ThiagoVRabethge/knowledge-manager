import logging

import httpx

from src.infra.settings import settings

logger = logging.getLogger(__name__)


def _ordered_values(primary: str, configured: str) -> list[str]:
    values = [primary, *configured.split(",")]
    return list(dict.fromkeys(value.strip() for value in values if value.strip()))


async def generate_gemini_content(
    body: dict[str, object],
    timeout: float,
) -> httpx.Response:
    api_keys = _ordered_values(settings.gemini_api_key, settings.gemini_api_keys)
    if not api_keys:
        raise ValueError("GEMINI_API_KEY not configured in .env")

    models = _ordered_values(settings.gemini_model, settings.gemini_fallback_models)
    last_error: httpx.HTTPStatusError | httpx.RequestError | None = None

    async with httpx.AsyncClient(timeout=timeout) as client:
        for model in models:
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
        raise RuntimeError("No Gemini models or API keys are configured")
    raise last_error
