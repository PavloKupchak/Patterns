"""Графіки: «прогноз — фактична ціна» та гістограма залишків."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot_pred_vs_actual(y_true, y_pred, path, title="Прогноз і фактична ціна"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_true, y_pred, s=12, alpha=0.6)
    lim = [min(np.min(y_true), np.min(y_pred)), max(np.max(y_true), np.max(y_pred))]
    ax.plot(lim, lim, "r--", label="ідеальний прогноз")
    ax.set_xlabel("Фактична ціна, $")
    ax.set_ylabel("Прогноз, $")
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_residuals(y_true, y_pred, path, title="Залишки (y - ŷ)"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(np.asarray(y_true) - np.asarray(y_pred), bins=40)
    ax.axvline(0, color="r", linestyle="--")
    ax.set_xlabel("Залишок, $")
    ax.set_ylabel("Кількість")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
