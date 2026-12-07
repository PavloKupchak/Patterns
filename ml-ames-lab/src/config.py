"""Читання конфігурації (configs/config.yaml) та налаштувань сервісу."""
import os
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "configs" / "config.yaml"


def load_config(path=None) -> dict:
    """Повертає конфігурацію експерименту як словник."""
    with open(path or DEFAULT_CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


@dataclass(frozen=True)
class Settings:
    """Налаштування вебсервісу. Можна перевизначити змінними оточення."""
    model_version: str
    artifacts_dir: Path
    max_batch: int


def get_settings() -> Settings:
    cfg = load_config(os.environ.get("CONFIG_PATH"))
    artifacts_dir = Path(os.environ.get("ARTIFACTS_DIR", cfg["artifacts"]["dir"]))
    if not artifacts_dir.is_absolute():
        artifacts_dir = ROOT / artifacts_dir
    return Settings(
        model_version=os.environ.get("MODEL_VERSION", cfg["artifacts"]["version"]),
        artifacts_dir=artifacts_dir,
        max_batch=int(cfg["service"]["max_batch"]),
    )


settings = get_settings()
