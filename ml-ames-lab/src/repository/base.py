"""Pattern: Repository — абстрактний інтерфейс сховища артефактів."""
from abc import ABC, abstractmethod


class ModelNotFoundError(FileNotFoundError):
    """Артефакти потрібної версії відсутні."""


class ModelRepository(ABC):
    @abstractmethod
    def save(self, version: str, pipeline, schema: dict, metadata: dict) -> None: ...

    @abstractmethod
    def load(self, version: str):
        """Повертає (pipeline, schema, metadata)."""

    @abstractmethod
    def exists(self, version: str) -> bool: ...
