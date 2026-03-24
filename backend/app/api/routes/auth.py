from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])


class TokenIn(BaseModel):
    token: str = Field(min_length=10)


@router.post("/token")
async def set_token(payload: TokenIn) -> dict:
    settings.tinkoff_api_token = payload.token
    return {"ok": True}
