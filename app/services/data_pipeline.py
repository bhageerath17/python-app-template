"""Example data pipeline service — fetch, transform, output."""

from __future__ import annotations

import pandas as pd
import numpy as np

from app.utils.io import save_csv, save_json, clean_for_json
from app.utils.logging import get_logger
from app.utils.timing import timed

log = get_logger(__name__)


@timed
def generate_sample_data(n_rows: int = 500) -> pd.DataFrame:
    """Generate sample time series data."""
    dates = pd.date_range("2024-01-01", periods=n_rows, freq="h")
    df = pd.DataFrame({
        "timestamp": dates,
        "value": np.cumsum(np.random.randn(n_rows)) + 100,
        "volume": np.random.randint(100, 10000, n_rows),
        "category": np.random.choice(["A", "B", "C"], n_rows),
    })
    log.info(f"Generated {len(df)} rows")
    return df


@timed
def compute_summary(df: pd.DataFrame) -> dict:
    """Compute summary statistics from DataFrame."""
    summary = {
        "total_rows": len(df),
        "value_mean": float(df["value"].mean()),
        "value_std": float(df["value"].std()),
        "value_min": float(df["value"].min()),
        "value_max": float(df["value"].max()),
        "volume_total": int(df["volume"].sum()),
        "category_counts": df["category"].value_counts().to_dict(),
    }
    return clean_for_json(summary)


def run_pipeline(n_rows: int = 500) -> dict:
    """Run full pipeline: generate → summarize → save."""
    df = generate_sample_data(n_rows)
    summary = compute_summary(df)

    save_csv(df, "sample_data.csv", index=False)
    save_json({"summary": summary, "data": df.to_dict(orient="records")}, "results.json")

    log.info("Pipeline complete — saved to data/sample_data.csv and data/results.json")
    return summary
