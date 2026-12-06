import httpx
from fastapi import HTTPException

from src.infra.settings import settings
from src.services.ai.gemini_client import generate_gemini_content


async def generate_ai_text_service(prompt: str, context: str = "") -> str:
    if not settings.gemini_api_key and not settings.gemini_api_keys.strip():
        raise ValueError("GEMINI_API_KEY not configured in .env")

    full_prompt = (
        "Você é um assistente de escrita para um gerenciador de conhecimento "
        "em Markdown.\n"
        "O usuário está escrevendo uma nota e pediu ajuda para gerar conteúdo.\n\n"
        f"Contexto atual da nota:\n{context}\n\n"
        f"Instrução do usuário:\n{prompt}\n\n"
        "Gere apenas o texto em Markdown puro, sem explicações adicionais."
    )
    body = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
    }

    try:
        response = await generate_gemini_content(body, timeout=60)
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise ValueError(
                f"Model '{settings.gemini_model}' not found. Check GEMINI_MODEL in .env"
            ) from error
        if error.response.status_code in {401, 403}:
            raise ValueError("Invalid GEMINI_API_KEY") from error
        raise HTTPException(
            status_code=502, detail="O provedor de IA não conseguiu responder."
        ) from error
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=502, detail="Não foi possível conectar ao serviço de IA."
        ) from error

    data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        return ""
    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(part.get("text", "") for part in parts)
