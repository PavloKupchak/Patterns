from sklearn.dummy import DummyRegressor

from src.models.base import BaseModel
from src.models.factory import register_model


@register_model("dummy")
class DummyModel(BaseModel):
    """Базова модель: завжди повертає медіану цін train."""

    def build(self):
        return DummyRegressor(**{"strategy": "median", **self.params})
