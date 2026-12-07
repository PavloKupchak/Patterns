"""Входить до складу збереженого конвеєра, тому клієнт сервісу надсилає лише 12 вхідних ознак."""
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

DERIVED_FEATURES = ["TotalSF", "HouseAge"]


def add_features(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    # пропуск у TotalBsmtSF = немає підвалу -> 0 (інакше TotalSF став би NaN)
    result["TotalSF"] = result["TotalBsmtSF"].fillna(0) + result["FirstFlrSF"]
    result["HouseAge"] = result["YrSold"] - result["YearBuilt"]
    return result


class FeatureEngineer(BaseEstimator, TransformerMixin):
    """sklearn-обгортка над add_features. enabled=False потрібен для порівняння «з/без нових ознак»."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return add_features(X) if self.enabled else X.copy()
