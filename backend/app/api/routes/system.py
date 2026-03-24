from typing import Literal

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.common import HealthResponse, ModeResponse

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse()


@router.get("/mode", response_model=ModeResponse)
async def get_mode() -> ModeResponse:
    mode = "live" if settings.trading_mode == "live" else "sandbox"
    return ModeResponse(mode=mode)


@router.post("/mode", response_model=ModeResponse)
async def set_mode(mode: Literal["sandbox", "live"]) -> ModeResponse:
    settings.trading_mode = mode
    return ModeResponse(mode=mode)
