"""Завантаження даних. Джерело можна замінити (config: data.source) без змін іншого коду."""
import numpy as np
import pandas as pd

NUMERIC_AS_FLOAT = ["OverallQual", "GrLivArea", "FirstFlrSF", "TotalBsmtSF", "GarageCars",
                    "YearBuilt", "YrSold", "FullBath", "TotRmsAbvGrd"]


def _from_openml() -> pd.DataFrame:
    from sklearn.datasets import fetch_openml
    return fetch_openml(name="house_prices", as_frame=True).frame


def _from_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def make_synthetic(n: int = 600, seed: int = 0) -> pd.DataFrame:
    """Штучні дані зі структурою Ames. ЛИШЕ для тестів і перевірки коду без інтернету."""
    rng = np.random.default_rng(seed)
    hoods = ["CollgCr", "NAmes", "OldTown", "Edwards", "Somerst", "Gilbert", "Rare1", "Rare2"]
    p = np.array([.25, .25, .15, .12, .1, .1, .015, .015])
    df = pd.DataFrame({
        "OverallQual": rng.integers(1, 11, n),
        "GrLivArea": rng.normal(1500, 450, n).clip(300, 4000),
        "FirstFlrSF": rng.normal(1100, 300, n).clip(300, 3000),
        "TotalBsmtSF": rng.normal(1000, 400, n).clip(0, 3000),
        "GarageCars": rng.integers(0, 4, n).astype(float),
        "YearBuilt": rng.integers(1900, 2011, n),
        "YrSold": rng.integers(2006, 2011, n),
        "FullBath": rng.integers(0, 4, n),
        "TotRmsAbvGrd": rng.integers(3, 12, n),
        "Neighborhood": rng.choice(hoods, n, p=p / p.sum()),
        "KitchenQual": rng.choice(["Ex", "Gd", "TA", "Fa"], n, p=[.1, .4, .45, .05]),
        "CentralAir": rng.choice(["Y", "N"], n, p=[.93, .07]),
    })
    df.loc[rng.random(n) < 0.03, "TotalBsmtSF"] = np.nan   # «немає підвалу»
    price = (25000 * df["OverallQual"] + 60 * df["GrLivArea"] + 25 * df["TotalBsmtSF"].fillna(0)
             + 8000 * df["GarageCars"] + 300 * (df["YearBuilt"] - 1900)
             + df["KitchenQual"].map({"Ex": 30000, "Gd": 10000, "TA": 0, "Fa": -10000})
             + rng.normal(0, 15000, n) - 60000)
    df["SalePrice"] = price.clip(35000, 755000)
    return df


def load_data(cfg: dict):
    """Повертає (X, y): 12 вхідних ознак і цільова змінна SalePrice."""
    source = cfg["data"]["source"]
    if source == "openml":
        try:
            data = _from_openml()
        except Exception as exc:  # мережа / OpenML недоступні
            raise RuntimeError(
                "Не вдалося завантажити дані з OpenML. Завантажте train.csv з Kaggle "
                "(House Prices) у data/train.csv і вкажіть data.source: csv у config.yaml."
            ) from exc
    elif source == "csv":
        data = _from_csv(cfg["data"]["csv_path"])
    elif source == "synthetic":
        data = make_synthetic()
    else:
        raise ValueError(f"Невідоме джерело даних: {source}")

    data = data.rename(columns={"1stFlrSF": "FirstFlrSF"})
    data = data.drop(columns=["Id"], errors="ignore")

    f = cfg["features"]
    numeric, categorical = f["numeric"], f["categorical"]
    X = data[numeric + categorical].copy()
    X[numeric] = X[numeric].astype(float)
    X[categorical] = X[categorical].astype(object)   # category -> object для SimpleImputer
    y = data[cfg["data"]["target"]].astype(float)
    return X, y
