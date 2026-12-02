"""Data locations and I/O for this project.

Raw data is cached outside the repo, in ``RAW_DATA_DIR`` (quant's convention:
``~/Documents/Outliers/data/<research-project>``). Intermediate and processed data live
inside the repo and are stored as parquet.
"""

from pathlib import Path

import polars as pl
from quant.data import LocalStore

from {{ cookiecutter.module_name }}.config import (
    INTERMEDIATE_DATA_DIR,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
)

# Project-scoped raw cache. Layout: <RAW_DATA_DIR>/YYYY-MM-DD/<KEY>.jsonl.zst
raw_store = LocalStore(base_dir=RAW_DATA_DIR)


def _parquet_path(directory: Path, name: str) -> Path:
    return directory / f"{name}.parquet"


def save_intermediate(df: pl.DataFrame, name: str) -> Path:
    """Write `df` to ``data/intermediate/<name>.parquet``."""
    path = _parquet_path(INTERMEDIATE_DATA_DIR, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(path)
    return path


def load_intermediate(name: str) -> pl.DataFrame:
    """Read ``data/intermediate/<name>.parquet``."""
    return pl.read_parquet(_parquet_path(INTERMEDIATE_DATA_DIR, name))


def save_processed(df: pl.DataFrame, name: str) -> Path:
    """Write `df` to ``data/processed/<name>.parquet``."""
    path = _parquet_path(PROCESSED_DATA_DIR, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(path)
    return path


def load_processed(name: str) -> pl.DataFrame:
    """Read ``data/processed/<name>.parquet``."""
    return pl.read_parquet(_parquet_path(PROCESSED_DATA_DIR, name))
