"""Генерує docs/uml.png (діаграма класів). Запуск: python scripts/make_uml.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BOXES = {  # назва: (x, y, w, h, текст, колір)
    "PipelineComponent": (4.2, 8.2, 3.6, 1.0, "PipelineComponent\n«interface»\n+build()", "#fde68a"),
    "ScalerStrategy": (0.2, 6.0, 3.2, 0.9, "ScalerStrategy\n«Strategy»", "#bfdbfe"),
    "BaseModel": (8.6, 6.0, 3.2, 0.9, "BaseModel\n«Strategy»", "#bfdbfe"),
    "Scalers": (0.2, 3.8, 3.2, 1.3, "Standard / MinMax / None\nScalerStrategy\n+build()", "#dbeafe"),
    "Models": (8.6, 3.8, 3.2, 1.3, "Dummy / Ridge / Forest\nModel\n+build()", "#dbeafe"),
    "Registry": (4.2, 5.2, 3.6, 1.6, "Registry «Factory»\n+register(name)\n+create(name, **params)\nscaler_factory\nmodel_factory", "#bbf7d0"),
    "Trainer": (4.2, 3.0, 3.6, 1.4, "trainer.build_pipeline()\nFeatureEngineer → ColumnTransformer\n→ SelectKBest → scaler → model", "#e9d5ff"),
    "Repository": (0.2, 0.6, 3.6, 1.4, "ModelRepository «Repository»\n+save() +load() +exists()\n△\nLocalModelRepository", "#fecaca"),
    "Service": (4.6, 0.6, 3.2, 1.4, "PredictionService «Facade»\n+predict_one()\n+predict_many()", "#fed7aa"),
    "API": (8.4, 0.6, 3.6, 1.4, "FastAPI app\n/predict, /health ...\nDepends(get_service)", "#e5e7eb"),
}
ARROWS = [  # (від, до, стиль)
    ("ScalerStrategy", "PipelineComponent", "--"), ("BaseModel", "PipelineComponent", "--"),
    ("Scalers", "ScalerStrategy", "--"), ("Models", "BaseModel", "--"),
    ("Registry", "Scalers", "-"), ("Registry", "Models", "-"),
    ("Trainer", "Registry", "-"), ("Trainer", "Repository", "-"),
    ("Service", "Repository", "-"), ("API", "Service", "-"),
]


def centre(b):
    x, y, w, h = BOXES[b][:4]
    return x + w / 2, y + h / 2


def edge_point(b, towards):
    """Точка на межі прямокутника b у напрямку towards (щоб стрілки не заходили на текст)."""
    x, y, w, h = BOXES[b][:4]
    cx, cy = x + w / 2, y + h / 2
    dx, dy = towards[0] - cx, towards[1] - cy
    t = min((w / 2) / abs(dx) if dx else float("inf"), (h / 2) / abs(dy) if dy else float("inf"))
    return cx + dx * t, cy + dy * t


fig, ax = plt.subplots(figsize=(13, 9))
ax.set_xlim(0, 12.2); ax.set_ylim(0, 9.5); ax.axis("off")
for name, (x, y, w, h, text, color) in BOXES.items():
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=color, ec="black"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)
for a, b, style in ARROWS:
    start, end = edge_point(a, centre(b)), edge_point(b, centre(a))
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="-|>" if style == "--" else "->", linestyle=style, lw=1.2,
                                shrinkA=2, shrinkB=2))
ax.set_title("Діаграма класів: Strategy, Factory, Repository, Facade (пунктир — наслідування)")
out = Path(__file__).resolve().parents[1] / "docs" / "uml.png"
fig.tight_layout(); fig.savefig(out, dpi=130)
print("saved", out)
