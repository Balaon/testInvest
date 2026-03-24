from datetime import datetime, timedelta
from random import random

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.entities import TradeOrder
from app.schemas.orders import OrderBookResponse, OrderCreate, OrderOut
from app.services.trading_service import TradingService
from app.trading.tinkoff_provider import TinkoffTradingProvider

router = APIRouter(prefix="/trading", tags=["trading"])


@router.post("/orders", response_model=OrderOut)
async def create_order(payload: OrderCreate, db: Session = Depends(get_db)) -> OrderOut:
    service = TradingService(db=db, mode=settings.trading_mode, token=settings.tinkoff_api_token)
    order = await service.create_order(payload)
    return OrderOut.model_validate(order, from_attributes=True)


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(db: Session = Depends(get_db)) -> list[OrderOut]:
    rows = db.execute(select(TradeOrder).order_by(TradeOrder.created_at.desc())).scalars().all()
    return [OrderOut.model_validate(row, from_attributes=True) for row in rows]


@router.get("/orderbook/{ticker}", response_model=OrderBookResponse)
async def orderbook(ticker: str) -> OrderBookResponse:
    provider = TinkoffTradingProvider(settings.trading_mode, settings.tinkoff_api_token)
    return await provider.get_order_book(ticker=ticker.upper())


@router.get("/candles/{ticker}")
async def candles(ticker: str, timeframe_sec: int = 60, points: int = 200) -> list[dict]:
    now = datetime.utcnow()
    price = 100.0 + random() * 10
    out: list[dict] = []
    for i in range(points):
        ts = now - timedelta(seconds=(points - i) * timeframe_sec)
        open_price = price
        close_price = max(1.0, open_price + (random() - 0.5) * 2)
        high = max(open_price, close_price) + random() * 1.2
        low = min(open_price, close_price) - random() * 1.2
        volume = 1000 + int(random() * 4000)
        out.append(
            {
                "ticker": ticker.upper(),
                "time": int(ts.timestamp()),
                "open": round(open_price, 2),
                "high": round(high, 2),
                "low": round(low, 2),
                "close": round(close_price, 2),
                "volume": volume,
            }
        )
        price = close_price
    return out
