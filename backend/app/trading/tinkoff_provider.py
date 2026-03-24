from random import random
from uuid import uuid4

from app.schemas.orders import OrderBookLevel, OrderBookResponse, OrderCreate
from app.trading.base import TradingProvider


class TinkoffTradingProvider(TradingProvider):
    """
    Заглушка с контрактом под реальный Tinkoff client.
    Здесь можно подключить tinkoff-invest-openapi-client без изменения API-слоя.
    """

    def __init__(self, mode: str, token: str) -> None:
        self.mode = mode
        self.token = token

    async def place_order(self, order: OrderCreate) -> str:
        return f"{self.mode}-{uuid4()}"

    async def get_balance(self) -> dict:
        base = 1_000_000.0 if self.mode == "sandbox" else 250_000.0
        pnl = (random() - 0.5) * 20_000
        return {"balance": base, "equity": base + pnl, "pnl": pnl}

    async def get_order_book(self, ticker: str) -> OrderBookResponse:
        mid = 100.0 + random() * 3
        bids = [OrderBookLevel(price=round(mid - i * 0.1, 2), volume=100 + i * 10) for i in range(1, 11)]
        asks = [OrderBookLevel(price=round(mid + i * 0.1, 2), volume=100 + i * 10) for i in range(1, 11)]
        return OrderBookResponse(ticker=ticker, bids=bids, asks=asks)
