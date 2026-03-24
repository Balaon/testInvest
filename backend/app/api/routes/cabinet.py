import csv
import io

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.entities import TradeOrder, WatchlistItem
from app.schemas.common import BalanceResponse, ExportCSVResponse, WatchlistItemIn, WatchlistItemOut
from app.trading.tinkoff_provider import TinkoffTradingProvider

router = APIRouter(prefix="/cabinet", tags=["cabinet"])


@router.get("/balance", response_model=BalanceResponse)
async def balance(db: Session = Depends(get_db)) -> BalanceResponse:
    _ = db
    provider = TinkoffTradingProvider(
        settings.trading_mode,
        settings.tinkoff_api_token,
        settings.tinkoff_broker_account_id,
        settings.allow_margin_trading,
    )
    data = await provider.get_balance()
    return BalanceResponse(**data)


@router.get("/watchlist", response_model=list[WatchlistItemOut])
async def get_watchlist(db: Session = Depends(get_db)) -> list[WatchlistItemOut]:
    rows = db.execute(select(WatchlistItem).order_by(WatchlistItem.created_at.desc())).scalars().all()
    return [WatchlistItemOut.model_validate(row, from_attributes=True) for row in rows]


@router.post("/watchlist", response_model=WatchlistItemOut)
async def add_watchlist(payload: WatchlistItemIn, db: Session = Depends(get_db)) -> WatchlistItemOut:
    item = WatchlistItem(ticker=payload.ticker.upper(), name=payload.name)
    db.add(item)
    db.commit()
    db.refresh(item)
    return WatchlistItemOut.model_validate(item, from_attributes=True)


@router.get("/history")
async def history(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(select(TradeOrder).order_by(TradeOrder.created_at.desc())).scalars().all()
    return [
        {
            "id": row.id,
            "ticker": row.ticker,
            "side": row.side,
            "order_type": row.order_type,
            "quantity": row.quantity,
            "price": row.price,
            "status": row.status,
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]


@router.get("/history/export", response_model=ExportCSVResponse)
async def export_history(db: Session = Depends(get_db)) -> ExportCSVResponse:
    rows = db.execute(select(TradeOrder).order_by(TradeOrder.created_at.desc())).scalars().all()

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "ticker", "side", "order_type", "quantity", "price", "status", "created_at"])
    for row in rows:
        writer.writerow([row.id, row.ticker, row.side, row.order_type, row.quantity, row.price, row.status, row.created_at])

    return ExportCSVResponse(filename="orders_history.csv", content=out.getvalue())
