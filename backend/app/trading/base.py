from abc import ABC, abstractmethod

from app.schemas.orders import OrderBookResponse, OrderCreate


class TradingProvider(ABC):
    @abstractmethod
    async def place_order(self, order: OrderCreate) -> str:
        raise NotImplementedError

    @abstractmethod
    async def get_balance(self) -> dict:
        raise NotImplementedError

    @abstractmethod
    async def get_order_book(self, ticker: str) -> OrderBookResponse:
        raise NotImplementedError

    @abstractmethod
    async def get_candles(self, ticker: str, timeframe_sec: int = 60, points: int = 200) -> list[dict]:
        raise NotImplementedError
