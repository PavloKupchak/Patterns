import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import MinMaxScaler, StandardScaler

from src.models.factory import model_factory
from src.preprocessing.engineer import add_features
from src.preprocessing.preprocess import RareCategoryGrouper
from src.scaling.scalers import scaler_factory


def test_model_factory():
    assert isinstance(model_factory.create("ridge", alpha=3.0).build(), Ridge)
    assert isinstance(model_factory.create("dummy").build(), DummyRegressor)
    assert isinstance(model_factory.create("forest").build(), RandomForestRegressor)
    with pytest.raises(KeyError):
        model_factory.create("nope")


def test_scaler_factory():
    assert isinstance(scaler_factory.create("standard").build(), StandardScaler)
    assert isinstance(scaler_factory.create("minmax").build(), MinMaxScaler)
    assert scaler_factory.create("none").build() == "passthrough"


def test_add_features_and_missing_basement():
    df = pd.DataFrame({"TotalBsmtSF": [800.0, None], "FirstFlrSF": [900.0, 700.0],
                       "YrSold": [2008, 2009], "YearBuilt": [2000, 1999]})
    out = add_features(df)
    assert list(out["TotalSF"]) == [1700.0, 700.0]
    assert list(out["HouseAge"]) == [8, 10]


def test_rare_grouper_learns_only_from_train():
    train = pd.DataFrame({"Neighborhood": ["A"] * 98 + ["B"] * 1 + [None]})
    g = RareCategoryGrouper(columns=["Neighborhood"], threshold=0.05).fit(train)
    out = g.transform(pd.DataFrame({"Neighborhood": ["A", "B", "Z", None]}))
    assert list(out["Neighborhood"][:3]) == ["A", "Other", "Other"]
    assert pd.isna(out["Neighborhood"].iloc[3])
