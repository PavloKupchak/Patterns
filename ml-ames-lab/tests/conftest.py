"""Спільні фікстури: навчаємо маленький конвеєр на штучних даних (без інтернету)
і підміняємо залежність сервісу через app.dependency_overrides."""
import pytest
from fastapi.testclient import TestClient

from src.api.app import app
from src.api.deps import get_optional_service
from src.config import load_config
from src.data.loader import load_data
from src.data.split import split_data
from src.pipeline.trainer import build_feature_schema, build_pipeline
from src.repository.local import LocalModelRepository
from src.services.prediction_service import PredictionService

VALID = {
    "OverallQual": 7, "GrLivArea": 1710, "FirstFlrSF": 856, "TotalBsmtSF": 856,
    "GarageCars": 2, "YearBuilt": 2003, "YrSold": 2008, "FullBath": 2, "TotRmsAbvGrd": 8,
    "Neighborhood": "CollgCr", "KitchenQual": "Gd", "CentralAir": "Y",
}


@pytest.fixture(scope="session")
def cfg():
    c = load_config()
    c["data"]["source"] = "synthetic"
    return c


@pytest.fixture(scope="session")
def service(cfg, tmp_path_factory):
    X, y = load_data(cfg)
    split = split_data(X, y, random_state=42)
    pipe = build_pipeline(cfg, "ridge", "standard", True)
    pipe.fit(split.X_train, split.y_train)
    repo = LocalModelRepository(tmp_path_factory.mktemp("artifacts"))
    repo.save("v1", pipe, build_feature_schema(cfg, pipe), {"version": "v1", "model": "ridge"})
    return PredictionService(repo, "v1")


@pytest.fixture
def client(service):
    app.dependency_overrides[get_optional_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_model():
    app.dependency_overrides[get_optional_service] = lambda: None
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def valid():
    return dict(VALID)
