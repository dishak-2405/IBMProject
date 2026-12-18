"""Dataset loading and Streamlit caching utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from utils.constants import HISTORICAL_YEAR_MAX, HISTORICAL_YEAR_MIN
from utils.data_cleaning import clean_and_enrich_data, save_processed_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DATA_PATH = PROJECT_ROOT / "data" / "population-indicators.csv"
ALT_RAW_DATA_PATH = PROJECT_ROOT / "data" / "birth_rate_project_under_10000.csv"
DEFAULT_PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed_data.csv"


def resolve_raw_data_path(path: Path | str | None = None) -> Path:
    """Resolve explicit path or locate primary/alias CSV file in data/."""
    if path is not None:
        return Path(path)
    if DEFAULT_RAW_DATA_PATH.exists():
        return DEFAULT_RAW_DATA_PATH
    if ALT_RAW_DATA_PATH.exists():
        return ALT_RAW_DATA_PATH
    return DEFAULT_RAW_DATA_PATH


def load_raw_dataset(path: Path | str | None = None) -> pd.DataFrame:
    """Load the CSV-formatted dataset via pd.read_csv() without mutating source files."""
    csv_path = resolve_raw_data_path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {csv_path}")
    return pd.read_csv(csv_path)


def prepare_dashboard_data(
    raw_path: Path | str | None = None,
    processed_path: Path | str | None = None,
    save_processed: bool = True,
    year_min: int = HISTORICAL_YEAR_MIN,
    year_max: int = HISTORICAL_YEAR_MAX,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load, validate, clean, enrich, and optionally export processed dataset."""
    raw_df = load_raw_dataset(raw_path)
    cleaned_df, report = clean_and_enrich_data(
        raw_df,
        year_min=year_min,
        year_max=year_max,
    )
    if save_processed:
        target = Path(processed_path) if processed_path is not None else DEFAULT_PROCESSED_DATA_PATH
        save_processed_data(cleaned_df, target)
    return cleaned_df, report


@st.cache_data(show_spinner=False)
def get_cached_dashboard_data(
    raw_path_str: str = str(DEFAULT_RAW_DATA_PATH),
    processed_path_str: str = str(DEFAULT_PROCESSED_DATA_PATH),
    year_min: int = HISTORICAL_YEAR_MIN,
    year_max: int = HISTORICAL_YEAR_MAX,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Cached loader for Streamlit pages so CSV I/O and cleaning run only once."""
    return prepare_dashboard_data(
        raw_path=Path(raw_path_str),
        processed_path=Path(processed_path_str),
        save_processed=(year_min == HISTORICAL_YEAR_MIN and year_max == HISTORICAL_YEAR_MAX),
        year_min=year_min,
        year_max=year_max,
    )


def get_active_dashboard_data() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Return cached data respecting the optional 1990–2023 sidebar scope toggle."""
    include_1990s = bool(st.session_state.get("include_1990s", False))
    year_min = 1990 if include_1990s else HISTORICAL_YEAR_MIN
    return get_cached_dashboard_data(year_min=year_min, year_max=HISTORICAL_YEAR_MAX)
