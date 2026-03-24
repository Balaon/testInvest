from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np
from sklearn.linear_model import LogisticRegression


@dataclass
class PredictionResult:
    direction: str
    probability: float
    ts: str


class PriceDirectionPredictor:
    """
    Baseline-модель:
    - фича: imbalance = (buy - sell) / (buy + sell + eps)
    - классификатор: LogisticRegression
    Можно заменить на любую модель, сохранив интерфейс predict().
    """

    def __init__(self) -> None:
        self.model = LogisticRegression()
        self._fit_dummy()

    def _fit_dummy(self) -> None:
        x = np.array([[-0.9], [-0.6], [-0.2], [0.2], [0.6], [0.9]])
        y = np.array([0, 0, 0, 1, 1, 1])
        self.model.fit(x, y)

    def predict(self, buy_volume: float, sell_volume: float) -> PredictionResult:
        eps = 1e-9
        imbalance = (buy_volume - sell_volume) / (buy_volume + sell_volume + eps)
        prob_up = float(self.model.predict_proba([[imbalance]])[0][1])
        direction = "up" if prob_up >= 0.5 else "down"
        return PredictionResult(
            direction=direction,
            probability=prob_up if direction == "up" else (1 - prob_up),
            ts=datetime.now(timezone.utc).isoformat(),
        )
