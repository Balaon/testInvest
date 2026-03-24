import json
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.entities import TradeOrder
from app.schemas.orders import OrderCreate
from app.trading.tinkoff_provider import TinkoffTradingProvider


class TradingService:
    def __init__(self, db: Session, mode: str, token: str, broker_account_id: str = "", allow_margin: bool = False) -> None:
        self.db = db
        self.provider = TinkoffTradingProvider(
            mode=mode,
            token=token,
            broker_account_id=broker_account_id,
            allow_margin=allow_margin,
        )

    async def create_order(self, payload: OrderCreate) -> TradeOrder:
        if payload.order_type in {"market", "limit"}:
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

        if payload.order_type == "oco":
            if payload.stop_price is None or payload.take_profit_price is None:
                raise ValueError("OCO requires stop_price and take_profit_price")
            oco_group = str(uuid4())
            meta = {
                "stop_price": payload.stop_price,
                "take_profit_price": payload.take_profit_price,
            }
            order = TradeOrder(
                ticker=payload.ticker,
                side=payload.side,
                order_type=payload.order_type,
                quantity=payload.quantity,
                price=payload.price,
                status="pending_trigger",
                oco_group=oco_group,
                trigger_price=payload.stop_price,
                note=json.dumps(meta),
            )
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            return order

        trigger = payload.stop_price if payload.order_type == "stop" else payload.take_profit_price
        if payload.order_type == "trailing":
            if payload.trailing_percent is None:
                raise ValueError("Trailing order requires trailing_percent")
            trigger = payload.price
        if trigger is None:
            raise ValueError(f"{payload.order_type} order requires trigger price")
        note = {
            "stop_price": payload.stop_price,
            "take_profit_price": payload.take_profit_price,
            "trailing_percent": payload.trailing_percent,
            "trailing_anchor": payload.price,
        }
        order = TradeOrder(
            ticker=payload.ticker,
            side=payload.side,
            order_type=payload.order_type,
            quantity=payload.quantity,
            price=payload.price,
            status="pending_trigger",
            trigger_price=trigger,
            note=json.dumps(note),
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
