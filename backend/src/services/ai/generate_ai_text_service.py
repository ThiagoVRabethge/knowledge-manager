import httpx

from src.infra.settings import settings


async def generate_ai_text_service(prompt: str, context: str = "") -> str:
    if not settings.gemini_api_key:
        raise ValueError("GEMINI_API_KEY not configured in .env")

    full_prompt = (
        "Você é um assistente de escrita para um gerenciador de conhecimento "
        "em Markdown.\n"
        "O usuário está escrevendo uma nota e pediu ajuda para gerar conteúdo.\n\n"
        f"Contexto atual da nota:\n{context}\n\n"
        f"Instrução do usuário:\n{prompt}\n\n"
        "Gere apenas o texto em Markdown puro, sem explicações adicionais."
    )
    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{settings.gemini_model}:generateContent"
    )
    body = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            url,
            headers={"Content-Type": "application/json"},
            params={"key": settings.gemini_api_key},
            json=body,
            timeout=60,
        )
        if response.status_code == 404:
            raise ValueError(
                f"Model '{settings.gemini_model}' not found. Check GEMINI_MODEL in .env"
            )
        if response.status_code == 401:
            raise ValueError("Invalid GEMINI_API_KEY")
        response.raise_for_status()
        data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        return ""
    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(part.get("text", "") for part in parts)
