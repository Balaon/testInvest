from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


OrderType = Literal["market", "limit", "stop", "take-profit", "trailing", "oco"]
OrderSide = Literal["buy", "sell"]


class OrderCreate(BaseModel):
    ticker: str = Field(min_length=1, max_length=32)
    side: OrderSide
    order_type: OrderType
    quantity: float = Field(gt=0)
    price: float | None = Field(default=None, gt=0)
    stop_price: float | None = Field(default=None, gt=0)
    take_profit_price: float | None = Field(default=None, gt=0)
    trailing_percent: float | None = Field(default=None, gt=0, le=100)


class OrderOut(BaseModel):
    id: int
    ticker: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    price: float | None
    trigger_price: float | None = None
    status: str
    created_at: datetime


class OrderBookLevel(BaseModel):
    price: float
    volume: float


class OrderBookResponse(BaseModel):
    ticker: str
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]
