from src.services.ai.generate_ai_text_service import generate_ai_text_service


async def generate_ai_controller(prompt: str, context: str) -> str:
    return await generate_ai_text_service(prompt, context)
