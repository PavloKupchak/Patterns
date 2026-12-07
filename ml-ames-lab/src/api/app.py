"""Крок 10: вебсервіс FastAPI. Обробники не містять викликів pandas і scikit-learn.

Запуск:  uvicorn src.api.app:app --reload     Документація: http://127.0.0.1:8000/docs
"""
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException

from src.api.deps import get_optional_service, get_service
from src.api.schemas import (BatchRequest, BatchResponse, HealthResponse, HouseFeatures,
                             ModelInfoResponse, PredictionResponse)
from src.services.prediction_service import PredictionService

app = FastAPI(title="Ames Housing Price API", version="1.0.0")


@app.get("/health", response_model=HealthResponse)
def health(service: Optional[PredictionService] = Depends(get_optional_service)):
    return HealthResponse(status="ok", model_loaded=service is not None)


@app.get("/model/info", response_model=ModelInfoResponse)
def model_info(service: PredictionService = Depends(get_service)):
    return service.info()


@app.get("/features")
def features(service: PredictionService = Depends(get_service)):
    return service.features()


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: HouseFeatures, service: PredictionService = Depends(get_service)):
    value = service.predict_one(payload.model_dump())
    return PredictionResponse(prediction=round(value, 2), model_version=service.version)


@app.post("/predict/batch", response_model=BatchResponse)
def predict_batch(payload: BatchRequest, service: PredictionService = Depends(get_service)):
    values = service.predict_many([item.model_dump() for item in payload.items])
    return BatchResponse(predictions=[round(v, 2) for v in values], model_version=service.version)
