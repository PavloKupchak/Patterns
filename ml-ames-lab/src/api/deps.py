"""Залежності FastAPI (Depends). Сервіс створюється один раз і кешується."""
from functools import lru_cache
from typing import Optional

from fastapi import Depends, HTTPException

from src.config import settings
from src.repository.base import ModelNotFoundError
from src.repository.local import LocalModelRepository
from src.services.prediction_service import PredictionService


@lru_cache(maxsize=1)
def _load_service() -> PredictionService:
    return PredictionService(LocalModelRepository(settings.artifacts_dir), settings.model_version)


def get_optional_service() -> Optional[PredictionService]:
    """Повертає сервіс або None, якщо артефактів немає (потрібно для /health)."""
    try:
        return _load_service()
    except ModelNotFoundError:
        return None


def get_service(service: Optional[PredictionService] = Depends(get_optional_service)) -> PredictionService:
    if service is None:
        raise HTTPException(status_code=503, detail="Модель не завантажено: спершу виконайте навчання")
    return service
