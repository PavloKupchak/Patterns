"""Перевірка кроку 8: у НОВОМУ процесі завантажити артефакти й переконатися, що прогнози
для 5 об'єктів валідації збігаються з отриманими під час навчання.

Запуск:  python -m src.pipeline.verify [--config configs/config.yaml]
"""
import argparse

import numpy as np

from src.config import ROOT, load_config
from src.data.loader import load_data
from src.data.split import split_data
from src.repository.local import LocalModelRepository


def main(config_path=None) -> bool:
    cfg = load_config(config_path)
    X, y = load_data(cfg)
    split = split_data(X, y, random_state=cfg["random_state"], test_size=cfg["split"]["test_size"],
                       val_size=cfg["split"]["val_size"])
    repo = LocalModelRepository(ROOT / cfg["artifacts"]["dir"])
    pipeline, schema, meta = repo.load(cfg["artifacts"]["version"])

    ref = meta["reference"]
    rows = split.X_val.loc[ref["row_index"]][schema["feature_order"]]
    new = pipeline.predict(rows)
    ok = np.allclose(new, ref["predictions"], rtol=1e-9)
    for i, (a, b) in enumerate(zip(ref["predictions"], new), 1):
        print(f"{i}: при навчанні {a:,.2f} | після завантаження {b:,.2f}")
    print("ПЕРЕВІРКА ПРОЙДЕНА" if ok else "ПЕРЕВІРКА НЕ ПРОЙДЕНА: прогнози відрізняються")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    raise SystemExit(0 if main(ap.parse_args().config) else 1)
