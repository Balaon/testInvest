from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from app.schemas.orders import OrderBookLevel, OrderBookResponse, OrderCreate
from app.trading.base import TradingProvider


class TinkoffTradingProvider(TradingProvider):
    def __init__(self, mode: str, token: str, broker_account_id: str = "", allow_margin: bool = False) -> None:
        self.mode = mode
        self.token = token
        self.broker_account_id = broker_account_id
        self.allow_margin = allow_margin

        self._base_live = "https://api-invest.tinkoff.ru/openapi"
        self._base_sandbox = "https://api-invest.tinkoff.ru/openapi/sandbox"

    @property
    def base_url(self) -> str:
        return self._base_sandbox if self.mode == "sandbox" else self._base_live

    def _headers(self) -> dict[str, str]:
        if not self.token:
            raise ValueError("Tinkoff API token is not set")
        return {"Authorization": f"Bearer {self.token}"}

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{self.base_url}{path}", headers=self._headers(), params=params)
        if resp.status_code >= 400:
            raise ValueError(f"Tinkoff GET error {resp.status_code}: {resp.text}")
        data = resp.json()
        if data.get("status") == "Error":
            raise ValueError(f"Tinkoff API error: {data}")
        return data

    async def _post(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(f"{self.base_url}{path}", headers=self._headers(), params=params)
        if resp.status_code >= 400:
            raise ValueError(f"Tinkoff POST error {resp.status_code}: {resp.text}")
        data = resp.json()
        if data.get("status") == "Error":
            raise ValueError(f"Tinkoff API error: {data}")
        return data

    async def _resolve_figi(self, ticker: str) -> str:
        data = await self._get("/market/search/by-ticker", params={"ticker": ticker.upper()})
        instruments = data.get("payload", {}).get("instruments", [])
        if not instruments:
            raise ValueError(f"Ticker not found in Tinkoff API: {ticker}")
        return instruments[0]["figi"]

    async def _ensure_sandbox_registered(self) -> None:
        if self.mode != "sandbox":
            return
        if self.broker_account_id:
            return
        try:
            await self._post("/register")
        except ValueError:
            # Если уже зарегистрирован, идем дальше.
            pass

    async def place_order(self, order: OrderCreate) -> str:
        await self._ensure_sandbox_registered()
        figi = await self._resolve_figi(order.ticker)

        # Запрет на использование заемных средств: без шорта, без маржи.
        if order.side == "sell":
            portfolio_params: dict[str, Any] = {}
            if self.broker_account_id:
                portfolio_params["brokerAccountId"] = self.broker_account_id
            portfolio = await self._get("/portfolio", params=portfolio_params or None)
            positions = portfolio.get("payload", {}).get("positions", [])
            qty = 0.0
            for p in positions:
                if p.get("figi") == figi:
                    qty = float(p.get("balance", 0))
                    break
            if qty < order.quantity and not self.allow_margin:
                raise ValueError("Insufficient position for SELL. Short/margin is disabled.")

        if order.side == "buy" and not self.allow_margin and order.order_type in {"market", "limit"}:
            currencies_params: dict[str, Any] = {}
            if self.broker_account_id:
                currencies_params["brokerAccountId"] = self.broker_account_id
            currencies = await self._get("/portfolio/currencies", params=currencies_params or None)
            cash_rub = 0.0
            for c in currencies.get("payload", {}).get("currencies", []):
                if c.get("currency") == "RUB":
                    cash_rub = float(c.get("balance", 0))
                    break
            estimated_price = float(order.price or 0)
            if order.order_type == "market":
                ob = await self._get("/market/orderbook", params={"figi": figi, "depth": 1})
                asks = ob.get("payload", {}).get("asks", [])
                estimated_price = float(asks[0]["price"]) if asks else 0.0
            required = estimated_price * order.quantity
            if required > cash_rub:
                raise ValueError("Insufficient RUB balance. Borrowed funds are disabled.")

        params: dict[str, Any] = {
            "figi": figi,
            "lots": int(order.quantity),
            "operation": "Buy" if order.side == "buy" else "Sell",
        }
        if self.broker_account_id:
            params["brokerAccountId"] = self.broker_account_id

        if order.order_type == "market":
            data = await self._post("/orders/market-order", params=params)
            return data.get("payload", {}).get("orderId", "unknown-market-order")

        if order.order_type == "limit":
            if order.price is None:
                raise ValueError("Limit order requires price")
            params["price"] = order.price
            data = await self._post("/orders/limit-order", params=params)
            return data.get("payload", {}).get("orderId", "unknown-limit-order")

        # Stop/TP/Trailing/OCO можно оркестрировать на backend.
        # Возвращаем понятную ошибку вместо фейкового исполнения.
        raise ValueError(
            "Order type is not natively placed yet for OpenAPI provider. "
            "Use market/limit or implement stop-order orchestration."
        )

    async def get_balance(self) -> dict:
        await self._ensure_sandbox_registered()
        portfolio_params: dict[str, Any] = {}
        if self.broker_account_id:
            portfolio_params["brokerAccountId"] = self.broker_account_id
        portfolio = await self._get("/portfolio", params=portfolio_params or None)
        total = float(portfolio.get("payload", {}).get("expectedYield", {}).get("value", 0))

        currencies = await self._get("/portfolio/currencies", params=portfolio_params or None)
        cash_rub = 0.0
        for c in currencies.get("payload", {}).get("currencies", []):
            if c.get("currency") == "RUB":
                cash_rub = float(c.get("balance", 0))
                break
        equity = cash_rub + total
        return {"balance": cash_rub, "equity": equity, "pnl": total}

    async def get_order_book(self, ticker: str) -> OrderBookResponse:
        figi = await self._resolve_figi(ticker)
        data = await self._get("/market/orderbook", params={"figi": figi, "depth": 20})
        payload = data.get("payload", {})
        bids = [OrderBookLevel(price=float(x["price"]), volume=float(x["quantity"])) for x in payload.get("bids", [])]
        asks = [OrderBookLevel(price=float(x["price"]), volume=float(x["quantity"])) for x in payload.get("asks", [])]
        return OrderBookResponse(ticker=ticker.upper(), bids=bids, asks=asks)

    async def get_candles(self, ticker: str, timeframe_sec: int = 60, points: int = 200) -> list[dict]:
        figi = await self._resolve_figi(ticker)
        interval = self._resolve_interval(timeframe_sec)
        now = datetime.now(UTC)
        start = now - timedelta(seconds=timeframe_sec * points)
        data = await self._get(
            "/market/candles",
            params={
                "figi": figi,
                "from": start.isoformat().replace("+00:00", "Z"),
                "to": now.isoformat().replace("+00:00", "Z"),
                "interval": interval,
            },
        )
        candles = data.get("payload", {}).get("candles", [])
        out: list[dict] = []
        for c in candles[-points:]:
            out.append(
                {
                    "ticker": ticker.upper(),
                    "time": int(datetime.fromisoformat(c["time"].replace("Z", "+00:00")).timestamp()),
                    "open": float(c["o"]),
                    "high": float(c["h"]),
                    "low": float(c["l"]),
                    "close": float(c["c"]),
                    "volume": float(c["v"]),
                }
            )
        return out

    def _resolve_interval(self, timeframe_sec: int) -> str:
        if timeframe_sec <= 60:
            return "1min"
        if timeframe_sec <= 300:
            return "5min"
        if timeframe_sec <= 900:
            return "15min"
        if timeframe_sec <= 3600:
            return "hour"
        return "day"
