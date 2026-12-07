"""Pattern: Repository — єдине місце, де відомі шляхи до файлів і виклики joblib.
Решта коду працює лише з методами save() / load()."""
import json
from pathlib import Path

import joblib

from src.repository.base import ModelNotFoundError, ModelRepository

MODEL_FILE = "model.joblib"
SCHEMA_FILE = "feature_schema.json"
META_FILE = "metadata.json"


class LocalModelRepository(ModelRepository):
    def __init__(self, root="artifacts"):
        self.root = Path(root)

    def _dir(self, version: str) -> Path:
        return self.root / version

    def exists(self, version: str) -> bool:
        return (self._dir(version) / MODEL_FILE).exists()

    def save(self, version, pipeline, schema, metadata) -> None:
        d = self._dir(version)
        d.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipeline, d / MODEL_FILE)
        (d / SCHEMA_FILE).write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")
        (d / META_FILE).write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    def load(self, version):
        d = self._dir(version)
        if not self.exists(version):
            raise ModelNotFoundError(f"Артефакти версії '{version}' не знайдено в {d}")
        pipeline = joblib.load(d / MODEL_FILE)
        schema = json.loads((d / SCHEMA_FILE).read_text(encoding="utf-8"))
        metadata = json.loads((d / META_FILE).read_text(encoding="utf-8"))
        return pipeline, schema, metadata
