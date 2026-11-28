from fastapi import APIRouter, Depends

from src.controllers.ai.generate_ai_controller import generate_ai_controller
from src.domain.models import User
from src.infra.security import get_current_user
from src.schemas.ai.ai_generate_request_schema import AIGenerateRequest
from src.schemas.ai.ai_generate_response_schema import AIGenerateResponse

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/generate", response_model=AIGenerateResponse)
async def generate_ai_route(
    data: AIGenerateRequest,
    user: User = Depends(get_current_user),
):
    text = await generate_ai_controller(data.prompt, data.context)
    return AIGenerateResponse(text=text)
