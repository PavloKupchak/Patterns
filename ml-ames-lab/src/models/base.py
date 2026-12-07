"""Pattern: Strategy — спільний інтерфейс моделей."""
from src.interfaces import PipelineComponent


class BaseModel(PipelineComponent):
    needs_scaling: bool = False

    def __init__(self, **params):
        self.params = params
