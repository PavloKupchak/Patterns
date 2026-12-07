"""Pattern: Facade — один простий клас приховує конвеєр обробки.
Код вебсервісу не працює з pandas і scikit-learn безпосередньо."""
import math

import pandas as pd


class PredictionService:  # Pattern: Facade
    def __init__(self, repository, version: str = "v1"):
        # Артефакти завантажуються ОДИН раз, у конструкторі
        self._pipeline, self._schema, self._meta = repository.load(version)
        self.version = version

    # --- прогнозування ---
    def predict_one(self, payload: dict) -> float:
        return self.predict_many([payload])[0]

    def predict_many(self, payloads: list) -> list:
        order = self._schema["feature_order"]
        frame = pd.DataFrame(payloads)[order]       # порядок стовпців як під час навчання
        values = [float(v) for v in self._pipeline.predict(frame)]
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Модель повернула нескінченне або NaN значення")
        return [max(v, 0.0) for v in values]        # ціна не може бути від'ємною

    # --- службова інформація ---
    def info(self) -> dict:
        return {"version": self.version, "metadata": self._meta}

    def features(self) -> dict:
        return self._schema
