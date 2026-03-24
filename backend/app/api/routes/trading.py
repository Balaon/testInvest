from fastapi import APIRouter, Depends, HTTPException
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
    service = TradingService(
        db=db,
        mode=settings.trading_mode,
        token=settings.tinkoff_api_token,
        broker_account_id=settings.tinkoff_broker_account_id,
        allow_margin=settings.allow_margin_trading,
    )
    try:
        order = await service.create_order(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return OrderOut.model_validate(order, from_attributes=True)


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(db: Session = Depends(get_db)) -> list[OrderOut]:
    rows = db.execute(select(TradeOrder).order_by(TradeOrder.created_at.desc())).scalars().all()
    return [OrderOut.model_validate(row, from_attributes=True) for row in rows]


@router.get("/orderbook/{ticker}", response_model=OrderBookResponse)
async def orderbook(ticker: str) -> OrderBookResponse:
    provider = TinkoffTradingProvider(
        settings.trading_mode,
        settings.tinkoff_api_token,
        settings.tinkoff_broker_account_id,
        settings.allow_margin_trading,
    )
    try:
        return await provider.get_order_book(ticker=ticker.upper())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/candles/{ticker}")
async def candles(ticker: str, timeframe_sec: int = 60, points: int = 200) -> list[dict]:
    provider = TinkoffTradingProvider(
        settings.trading_mode,
        settings.tinkoff_api_token,
        settings.tinkoff_broker_account_id,
        settings.allow_margin_trading,
    )
    try:
        return await provider.get_candles(ticker=ticker.upper(), timeframe_sec=timeframe_sec, points=points)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
