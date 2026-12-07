"""заповнення пропусків, об'єднання рідкісних категорій, One-Hot кодування.
Усе, що щось обчислює за даними, навчається лише на train (правило п. 2.4)."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


class RareCategoryGrouper(BaseEstimator, TransformerMixin):
    """Значення, що трапляються рідше за threshold у train, замінюються на 'Other'.
    Невідомі під час прогнозування значення теж стають 'Other'. Пропуски (NaN) не чіпає."""

    def __init__(self, columns=("Neighborhood",), threshold: float = 0.01, other_label: str = "Other"):
        self.columns = columns
        self.threshold = threshold
        self.other_label = other_label

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.frequent_ = {}
        for col in self.columns:
            share = X[col].value_counts(normalize=True)          # частки в train
            self.frequent_[col] = set(share[share >= self.threshold].index)
        self.n_features_in_ = X.shape[1]
        self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        return self

    def transform(self, X):
        X = pd.DataFrame(X).copy()
        for col in self.columns:
            keep = self.frequent_[col]
            mask = X[col].notna() & ~X[col].isin(keep)
            X.loc[mask, col] = self.other_label
        return X

    def get_feature_names_out(self, input_features=None):
        return np.asarray(input_features if input_features is not None else self.feature_names_in_,
                          dtype=object)


def build_preprocessor(numeric, categorical, zero_fill, derived, rare_column, rare_threshold):
    median_cols = [c for c in list(numeric) + list(derived) if c not in zero_fill]

    numeric_pipe = Pipeline([("imputer", SimpleImputer(strategy="median"))])
    zero_pipe = Pipeline([("imputer", SimpleImputer(strategy="constant", fill_value=0))])
    categorical_pipe = Pipeline([
        ("rare", RareCategoryGrouper(columns=[rare_column], threshold=rare_threshold)),
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("zero", zero_pipe, list(zero_fill)),
        ("num", numeric_pipe, median_cols),
        ("cat", categorical_pipe, list(categorical)),
    ], sparse_threshold=0.0)
