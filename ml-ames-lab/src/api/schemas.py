"""Схеми вхідних і вихідних даних (pydantic). Невалідні дані -> код 422."""
from typing import Any, Literal

from pydantic import BaseModel, Field


class HouseFeatures(BaseModel):
    OverallQual: int = Field(ge=1, le=10)
    GrLivArea: float = Field(gt=0)
    FirstFlrSF: float = Field(ge=0)
    TotalBsmtSF: float = Field(ge=0)
    GarageCars: float = Field(ge=0)
    YearBuilt: int = Field(ge=1800, le=2010)
    YrSold: int = Field(ge=2006, le=2010)
    FullBath: int = Field(ge=0)
    TotRmsAbvGrd: int = Field(ge=0)
    Neighborhood: str = Field(min_length=1)
    KitchenQual: Literal["Ex", "Gd", "TA", "Fa", "Po"]
    CentralAir: Literal["Y", "N"]


class PredictionResponse(BaseModel):
    prediction: float
    currency: str = "USD"
    model_version: str


class BatchRequest(BaseModel):
    items: list[HouseFeatures] = Field(min_length=1, max_length=100)


class BatchResponse(BaseModel):
    predictions: list[float]
    currency: str = "USD"
    model_version: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class ModelInfoResponse(BaseModel):
    version: str
    metadata: dict[str, Any]
