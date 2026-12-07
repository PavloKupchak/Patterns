"""Кроки 1–9: побудова конвеєрів, порівняння варіантів, вибір найкращого, збереження артефактів.

Запуск:  python -m src.pipeline.trainer [--config configs/config.yaml]
"""
import argparse
import json
import platform
import warnings
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from src.config import ROOT, load_config
from src.data.loader import load_data
from src.data.split import split_data
from src.evaluation.metrics import evaluate
from src.evaluation.plots import plot_pred_vs_actual, plot_residuals
from src.features.selector import build_selector
from src.models.factory import model_factory
from src.preprocessing.engineer import DERIVED_FEATURES, FeatureEngineer
from src.preprocessing.preprocess import build_preprocessor
from src.repository.local import LocalModelRepository
from src.scaling.scalers import scaler_factory

warnings.filterwarnings("ignore")


# ---------------------------------------------------------------- конвеєр
def build_pipeline(cfg, model_name, scaler_name, use_selection, use_engineering=True) -> Pipeline:
    """Повний конвеєр: створення ознак -> обробка -> відбір -> масштабування -> модель."""
    f = cfg["features"]
    derived = DERIVED_FEATURES if use_engineering else []
    model = model_factory.create(model_name, **(cfg["models"].get(model_name) or {}))   # Factory
    scaler = scaler_factory.create(scaler_name)                                         # Factory
    return Pipeline([
        ("engineer", FeatureEngineer(enabled=use_engineering)),
        ("preprocess", build_preprocessor(f["numeric"], f["categorical"], f["zero_fill"],
                                          derived, f["rare_column"], f["rare_threshold"])),
        ("selector", build_selector(use_selection, cfg["selection"]["k"])),
        ("scaler", scaler.build()),     # Strategy
        ("model", model.build()),       # Strategy
    ])


# ---------------------------------------------------------------- експерименти
def run_variant(cfg, split, model, scaler, selection, engineering=True):
    pipe = build_pipeline(cfg, model, scaler, selection, engineering)
    pipe.fit(split.X_train, split.y_train)           # один виклик fit
    return pipe, {
        "model": model, "scaler": scaler,
        "selection": f"k={cfg['selection']['k']}" if selection else "all",
        "engineering": engineering,
        "train": evaluate(split.y_train, pipe.predict(split.X_train)),
        "val": evaluate(split.y_val, pipe.predict(split.X_val)),
    }


def run_experiments(cfg, split):
    exp = cfg["experiments"]
    results, pipes = [], []
    for model in ("dummy", "ridge", "forest"):
        for scaler in exp["scalers"][model]:
            for selection in exp["selection"]:
                if model == "dummy" and selection:
                    continue                      # відбір для константної моделі не має сенсу
                pipe, row = run_variant(cfg, split, model, scaler, selection)
                results.append(row)
                pipes.append(pipe)
    return results, pipes


def fmt_table(rows):
    lines = ["| Модель | Масштабування | Ознаки | Нові ознаки | MAE train | MAE val | RMSE val | R2 train | R2 val |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['model']} | {r['scaler']} | {r['selection']} | {'так' if r['engineering'] else 'ні'} "
                     f"| {r['train']['mae']:,.0f} | {r['val']['mae']:,.0f} | {r['val']['rmse']:,.0f} "
                     f"| {r['train']['r2']:.3f} | {r['val']['r2']:.3f} |")
    return "\n".join(lines)


# ---------------------------------------------------------------- артефакти
def build_feature_schema(cfg, pipe) -> dict:
    f = cfg["features"]
    onehot = pipe.named_steps["preprocess"].named_transformers_["cat"].named_steps["onehot"]
    return {
        "feature_order": f["numeric"] + f["categorical"],
        "feature_types": {**{c: "numeric" for c in f["numeric"]},
                          **{c: "categorical" for c in f["categorical"]}},
        "categorical_values": {c: [str(v) for v in cats]
                               for c, cats in zip(f["categorical"], onehot.categories_)},
        "derived_features": DERIVED_FEATURES,
    }


def selected_feature_names(pipe):
    try:
        names = pipe.named_steps["preprocess"].get_feature_names_out()
        selector = pipe.named_steps["selector"]
        if selector != "passthrough":
            names = names[selector.get_support()]
        return [str(n) for n in names]
    except Exception:
        return None


def build_metadata(cfg, best_row, pipe, test_metrics, split) -> dict:
    ref = split.X_val.head(5)                      # контрольні об'єкти для перевірки збереження
    return {
        "version": cfg["artifacts"]["version"],
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": best_row["model"],
        "scaler": best_row["scaler"],
        "selected_features": cfg["selection"]["k"] if best_row["selection"] != "all" else "all",
        "feature_names_used": selected_feature_names(pipe),
        "metrics_train": best_row["train"],
        "metrics_val": best_row["val"],
        "metrics_test": test_metrics,
        "split_sizes": split.sizes(),
        "random_state": cfg["random_state"],
        "sklearn_version": sklearn.__version__,
        "pandas_version": pd.__version__,
        "numpy_version": np.__version__,
        "joblib_version": joblib.__version__,
        "python_version": platform.python_version(),
        "reference": {"row_index": [int(i) for i in ref.index],
                      "predictions": [float(v) for v in pipe.predict(ref)]},
    }


# ---------------------------------------------------------------- головна процедура
def main(config_path=None):
    cfg = load_config(config_path)
    rs = cfg["random_state"]

    # Крок 1. Розділення
    X, y = load_data(cfg)
    split = split_data(X, y, random_state=rs, test_size=cfg["split"]["test_size"],
                       val_size=cfg["split"]["val_size"])
    print("Розмір підмножин:", split.sizes())

    # Кроки 5–7, 9. Порівняння варіантів на валідації
    results, pipes = run_experiments(cfg, split)
    print("\n=== Усі варіанти (валідація) ===\n" + fmt_table(results))

    # Крок 4. Вплив нових ознак (Ridge, типові параметри)
    ablation = [run_variant(cfg, split, cfg["model"], cfg["scaler"], False, eng)[1] for eng in (False, True)]
    print("\n=== Вплив нових ознак TotalSF і HouseAge ===\n" + fmt_table(ablation))

    # Вибір найкращого за MAE на валідації
    best_i = int(np.argmin([r["val"]["mae"] for r in results]))
    best_row, best_pipe = results[best_i], pipes[best_i]
    print(f"\nНайкращий варіант: {best_row['model']} / scaler={best_row['scaler']} / ознаки={best_row['selection']}")

    # Перевірка перенавчання
    gap = best_row["train"]["r2"] - best_row["val"]["r2"]
    print(f"R2 train={best_row['train']['r2']:.3f}, R2 val={best_row['val']['r2']:.3f}, різниця={gap:.3f}"
          + ("  <-- ознаки перенавчання (розгляньте max_depth=8)" if gap > 0.15 else ""))
    if best_row["val"]["r2"] < 0.70:
        print("УВАГА: R2 на валідації нижчий за орієнтир 0.70")

    # Підсумкова оцінка на test — ОДИН раз
    test_metrics = evaluate(split.y_test, best_pipe.predict(split.X_test))
    print("Test:", {k: round(v, 3) for k, v in test_metrics.items()})

    # Графіки (валідація)
    figs = ROOT / cfg["outputs"]["figures_dir"]
    pred_val = best_pipe.predict(split.X_val)
    plot_pred_vs_actual(split.y_val, pred_val, figs / "pred_vs_actual.png")
    plot_residuals(split.y_val, pred_val, figs / "residuals.png")

    # Крок 8. Збереження артефактів (Repository)
    version = cfg["artifacts"]["version"]
    repo = LocalModelRepository(ROOT / cfg["artifacts"]["dir"])
    repo.save(version, best_pipe, build_feature_schema(cfg, best_pipe),
              build_metadata(cfg, best_row, best_pipe, test_metrics, split))
    print(f"Артефакти збережено: {ROOT / cfg['artifacts']['dir'] / version}")

    # Таблиці й показники для звіту
    docs = ROOT / cfg["outputs"]["docs_dir"]
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "results.json").write_text(json.dumps(
        {"variants": results, "feature_ablation": ablation, "best": best_row, "test": test_metrics},
        indent=2, ensure_ascii=False), encoding="utf-8")
    (docs / "results.md").write_text(
        "## Усі варіанти (валідація)\n\n" + fmt_table(results)
        + "\n\n## Вплив нових ознак\n\n" + fmt_table(ablation)
        + f"\n\n## Тест (обраний варіант: {best_row['model']})\n\n"
        + ", ".join(f"{k}={v:,.3f}" for k, v in test_metrics.items()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    main(ap.parse_args().config)
