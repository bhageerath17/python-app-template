"""I/O helpers for CSV, JSON, and data persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import orjson
import pandas as pd

from app.config import settings


def ensure_data_dir() -> Path:
    """Create and return the data directory."""
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    return settings.data_dir


def save_csv(df: pd.DataFrame, filename: str, index: bool = True) -> Path:
    """Save DataFrame to CSV in data directory."""
    path = ensure_data_dir() / filename
    df.to_csv(path, index=index)
    return path


def load_csv(filename: str, **kwargs) -> pd.DataFrame:
    """Load CSV from data directory."""
    return pd.read_csv(settings.data_dir / filename, **kwargs)


def save_json(data: Any, filename: str) -> Path:
    """Save data as JSON (handles NaN/Inf via orjson)."""
    path = ensure_data_dir() / filename
    path.write_bytes(orjson.dumps(data, option=orjson.OPT_INDENT_2 | orjson.OPT_NON_STR_KEYS))
    return path


def load_json(filename: str) -> Any:
    """Load JSON from data directory."""
    return json.loads((settings.data_dir / filename).read_text())


def clean_for_json(obj: Any) -> Any:
    """Recursively replace NaN/Inf with None for JSON serialization."""
    import math

    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean_for_json(v) for v in obj]
    return obj
