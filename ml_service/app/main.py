from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.model.predictor import PriceDirectionPredictor

app = FastAPI(title="T-Invest ML Service", version="0.1.0")
predictor = PriceDirectionPredictor()


class PredictIn(BaseModel):
    ticker: str = Field(min_length=1)
    buy_volume: float = Field(ge=0)
    sell_volume: float = Field(ge=0)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/predict")
def predict(payload: PredictIn) -> dict:
    result = predictor.predict(payload.buy_volume, payload.sell_volume)
    return {
        "ticker": payload.ticker.upper(),
        "direction": result.direction,
        "probability": round(result.probability, 4),
        "ts": result.ts,
    }
