from sklearn.ensemble import RandomForestRegressor

from src.models.base import BaseModel
from src.models.factory import register_model


@register_model("forest")
class ForestModel(BaseModel):
    """Ансамбль дерев рішень. Масштабування не потрібне."""

    def build(self):
        return RandomForestRegressor(**{"n_estimators": 200, "random_state": 42, **self.params})
