from datetime import datetime

import httpx

from app.core.config import settings
from app.schemas.ml import PredictionOut


async def fetch_prediction(ticker: str, buy_volume: float, sell_volume: float) -> PredictionOut:
    payload = {"ticker": ticker, "buy_volume": buy_volume, "sell_volume": sell_volume}
    async with httpx.AsyncClient(timeout=5) as client:
        response = await client.post(f"{settings.ml_service_url}/predict", json=payload)
        response.raise_for_status()
        data = response.json()
    return PredictionOut(
        ticker=ticker,
        direction=data["direction"],
        probability=float(data["probability"]),
        ts=datetime.fromisoformat(data["ts"]),
    )
