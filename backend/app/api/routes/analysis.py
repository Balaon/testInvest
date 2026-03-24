from fastapi import APIRouter, Query

from app.ml.client import fetch_prediction
from app.schemas.ml import PredictionOut

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("/predict", response_model=PredictionOut)
async def predict(
    ticker: str = Query(..., min_length=1),
    buy_volume: float = Query(1000, ge=0),
    sell_volume: float = Query(1000, ge=0),
) -> PredictionOut:
    return await fetch_prediction(ticker=ticker.upper(), buy_volume=buy_volume, sell_volume=sell_volume)
