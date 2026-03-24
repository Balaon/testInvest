from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class ModeResponse(BaseModel):
    mode: Literal["sandbox", "live"]


class BalanceResponse(BaseModel):
    currency: str = "RUB"
    balance: float
    equity: float
    pnl: float


class WatchlistItemIn(BaseModel):
    ticker: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=128)


class WatchlistItemOut(WatchlistItemIn):
    id: int
    created_at: datetime


class ExportCSVResponse(BaseModel):
    filename: str
    content: str
