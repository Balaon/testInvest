from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class PredictionOut(BaseModel):
    ticker: str
    direction: Literal["up", "down"]
    probability: float
    ts: datetime
