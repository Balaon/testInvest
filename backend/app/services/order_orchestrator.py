import asyncio
import json
from contextlib import suppress
from typing import Any

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.entities import TradeOrder
from app.schemas.orders import OrderCreate
from app.trading.tinkoff_provider import TinkoffTradingProvider


class OrderOrchestrator:
    def __init__(self, mode: str, token: str, broker_account_id: str, allow_margin: bool) -> None:
        self.mode = mode
        self.token = token
        self.broker_account_id = broker_account_id
        self.allow_margin = allow_margin
        self._task: asyncio.Task[None] | None = None
        self._running = False

    async def start(self) -> None:
        if self._task:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task
        self._task = None

    async def _run_loop(self) -> None:
        while self._running:
            try:
                await self._tick()
            except Exception:
                # Не падаем целиком на единичной ошибке провайдера/БД.
                pass
            await asyncio.sleep(2)

    async def _tick(self) -> None:
        db = SessionLocal()
        try:
            rows = db.execute(
                select(TradeOrder).where(TradeOrder.status == "pending_trigger").order_by(TradeOrder.created_at.asc())
            ).scalars().all()
            for row in rows:
                provider = TinkoffTradingProvider(
                    mode=self.mode,
                    token=self.token,
                    broker_account_id=self.broker_account_id,
                    allow_margin=self.allow_margin,
                )
                try:
                    px = await self._market_price(provider, row.ticker)
                    should_fire = self._should_trigger(row, px)
                    if not should_fire:
                        self._update_trailing_anchor(row, px)
                        db.add(row)
                        db.commit()
                        continue
                    ext_id = await provider.place_order(
                        OrderCreate(
                            ticker=row.ticker,
                            side=row.side,
                            order_type="market",
                            quantity=row.quantity,
                            price=None,
                            stop_price=None,
                            take_profit_price=None,
                            trailing_percent=None,
                        )
                    )
                    row.status = "triggered"
                    row.external_id = ext_id
                    if row.order_type == "oco" and row.oco_group:
                        self._cancel_oco_peers(db, row)
                    db.add(row)
                    db.commit()
                except Exception as exc:
                    row.status = "trigger_error"
                    row.note = self._merge_note(row.note, {"error": str(exc)})
                    db.add(row)
                    db.commit()
        finally:
            db.close()

    async def _market_price(self, provider: TinkoffTradingProvider, ticker: str) -> float:
        ob = await provider.get_order_book(ticker)
        best_bid = ob.bids[0].price if ob.bids else 0.0
        best_ask = ob.asks[0].price if ob.asks else 0.0
        if best_bid > 0 and best_ask > 0:
            return (best_bid + best_ask) / 2
        return best_bid or best_ask

    def _should_trigger(self, order: TradeOrder, market_price: float) -> bool:
        note = self._parse_note(order.note)
        side = order.side
        if order.order_type == "stop":
            trg = float(note.get("stop_price") or order.trigger_price or 0)
            return market_price >= trg if side == "buy" else market_price <= trg
        if order.order_type == "take-profit":
            trg = float(note.get("take_profit_price") or order.trigger_price or 0)
            return market_price <= trg if side == "buy" else market_price >= trg
        if order.order_type == "trailing":
            anchor = float(note.get("trailing_anchor") or order.price or market_price)
            trail_pct = float(note.get("trailing_percent") or 0)
            if side == "sell":
                stop = anchor * (1 - trail_pct / 100)
                return market_price <= stop
            stop = anchor * (1 + trail_pct / 100)
            return market_price >= stop
        if order.order_type == "oco":
            stop_price = float(note.get("stop_price") or 0)
            tp_price = float(note.get("take_profit_price") or 0)
            if side == "sell":
                return market_price <= stop_price or market_price >= tp_price
            return market_price >= stop_price or market_price <= tp_price
        return False

    def _update_trailing_anchor(self, order: TradeOrder, market_price: float) -> None:
        if order.order_type != "trailing":
            return
        note = self._parse_note(order.note)
        anchor = float(note.get("trailing_anchor") or order.price or market_price)
        if order.side == "sell":
            note["trailing_anchor"] = max(anchor, market_price)
        else:
            note["trailing_anchor"] = min(anchor, market_price)
        order.note = json.dumps(note)

    def _cancel_oco_peers(self, db: Any, source: TradeOrder) -> None:
        peers = db.execute(
            select(TradeOrder).where(
                TradeOrder.oco_group == source.oco_group,
                TradeOrder.id != source.id,
                TradeOrder.status == "pending_trigger",
            )
        ).scalars().all()
        for peer in peers:
            peer.status = "cancelled_by_oco"
            db.add(peer)

    def _parse_note(self, note: str | None) -> dict[str, Any]:
        if not note:
            return {}
        try:
            return json.loads(note)
        except Exception:
            return {}

    def _merge_note(self, note: str | None, patch: dict[str, Any]) -> str:
        data = self._parse_note(note)
        data.update(patch)
        return json.dumps(data)
