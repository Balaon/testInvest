from sqlalchemy.orm import Session

from app.models.entities import TradeOrder
from app.schemas.orders import OrderCreate
from app.trading.tinkoff_provider import TinkoffTradingProvider


class TradingService:
    def __init__(self, db: Session, mode: str, token: str) -> None:
        self.db = db
        self.provider = TinkoffTradingProvider(mode=mode, token=token)

    async def create_order(self, payload: OrderCreate) -> TradeOrder:
        external_id = await self.provider.place_order(payload)
        order = TradeOrder(
            ticker=payload.ticker,
            side=payload.side,
            order_type=payload.order_type,
            quantity=payload.quantity,
            price=payload.price,
            status="submitted",
            external_id=external_id,
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
