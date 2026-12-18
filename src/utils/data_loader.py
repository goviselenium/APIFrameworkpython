"""External dataset loading for data-driven tests.

Supported formats: JSON (list or {"key": list}) and CSV (list of dicts).
Paths are resolved relative to the project `data/` directory, so tests can
reference datasets by bare filename.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SUPPORTED_EXTENSIONS = (".json", ".csv")


def load_dataset(filename: str, key: str | None = None) -> list[dict[str, Any]]:
    """Load a JSON or CSV dataset from data/ as a list of row dicts.

    JSON files may contain a top-level list, or an object of named lists
    (e.g. {"users": [...], "invalid_users": [...]}) — pass ``key`` to select one.
    """
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset '{filename}' not found in {DATA_DIR}. "
            f"Supported extensions: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
    if path.suffix == ".json":
        with path.open(encoding="utf-8") as handle:
            payload = json.load(handle)
        if isinstance(payload, dict) and key is not None:
            payload = payload[key]
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict) and len(payload) == 1:
            (only_value,) = payload.values()
            if isinstance(only_value, list):
                return only_value
        raise ValueError(
            f"Dataset '{filename}' must be a list, or pass key= to select one of "
            f"the named lists: {', '.join(payload) if isinstance(payload, dict) else 'n/a'}"
        )
    if path.suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    raise ValueError(f"Unsupported dataset format: {path.suffix}")
