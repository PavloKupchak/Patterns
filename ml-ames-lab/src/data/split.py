"""Розділення 70/15/15 (два послідовні train_test_split, random_state=42)."""
import json
from dataclasses import dataclass

import pandas as pd
from sklearn.model_selection import train_test_split


@dataclass
class DataSplit:
    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series

    def sizes(self) -> dict:
        return {"train": len(self.X_train), "val": len(self.X_val), "test": len(self.X_test)}

    def save_indices(self, path) -> None:
        idx = {k: [int(i) for i in getattr(self, f"X_{k}").index] for k in ("train", "val", "test")}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(idx, f)


def split_data(X, y, random_state: int = 42, test_size: float = 0.15, val_size: float = 0.15):
    tmp_size = val_size + test_size                       # 0.30
    X_train, X_tmp, y_train, y_tmp = train_test_split(
        X, y, test_size=tmp_size, random_state=random_state)
    X_val, X_test, y_val, y_test = train_test_split(
        X_tmp, y_tmp, test_size=test_size / tmp_size, random_state=random_state)  # 0.50
    return DataSplit(X_train, X_val, X_test, y_train, y_val, y_test)
