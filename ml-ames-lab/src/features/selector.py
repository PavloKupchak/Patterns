"""відбір ознак за силою лінійного зв'язку з ціною. Навчається лише на train
(бо є кроком конвеєра)."""
from sklearn.feature_selection import SelectKBest, f_regression


def build_selector(enabled: bool, k: int = 15):
    return SelectKBest(score_func=f_regression, k=k) if enabled else "passthrough"
