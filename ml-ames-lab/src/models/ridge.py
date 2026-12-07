from sklearn.linear_model import Ridge

from src.models.base import BaseModel
from src.models.factory import register_model


@register_model("ridge")
class RidgeModel(BaseModel):
    """Лінійна регресія з L2-регуляризацією. Потребує масштабування."""
    needs_scaling = True

    def build(self):
        return Ridge(**{"alpha": 10.0, **self.params})
