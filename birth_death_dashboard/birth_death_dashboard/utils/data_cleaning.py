"""Data validation, historical filtering, cleaning, and enrichment pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from utils.calculations import calculate_birth_rate, calculate_death_rate
from utils.constants import (
    DEFAULT_LOC_TYPE,
    DEFAULT_PERIOD,
    HISTORICAL_YEAR_MAX,
    HISTORICAL_YEAR_MIN,
    NUMERIC_COLUMNS,
    REQUIRED_COLUMNS,
)


def validate_required_columns(df: pd.DataFrame) -> None:
    """Validate that all required columns are present in the dataframe."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            f"Dataset is missing required column(s): {', '.join(missing)}"
        )


def filter_historical_subset(
    df: pd.DataFrame,
    loc_type: str = DEFAULT_LOC_TYPE,
    year_min: int = HISTORICAL_YEAR_MIN,
    year_max: int = HISTORICAL_YEAR_MAX,
    period_filter: str | None = DEFAULT_PERIOD,
) -> pd.DataFrame:
    """Filter raw dataframe to Country/Area historical estimates in the target year range."""
    validate_required_columns(df)
    out = df.copy()

    for str_col in ("iso3", "location", "loc_type", "period"):
        out[str_col] = out[str_col].astype(str).str.strip()

    out["year"] = pd.to_numeric(out["year"], errors="coerce")

    mask = (
        (out["loc_type"] == loc_type)
        & (out["year"] >= year_min)
        & (out["year"] <= year_max)
    )
    if period_filter is not None and "period" in out.columns:
        mask = mask & (out["period"].str.lower() == period_filter.lower())

    filtered = out.loc[mask].copy()
    filtered["year"] = filtered["year"].astype(int)
    return filtered


def clean_and_enrich_data(
    raw_df: pd.DataFrame,
    loc_type: str = DEFAULT_LOC_TYPE,
    year_min: int = HISTORICAL_YEAR_MIN,
    year_max: int = HISTORICAL_YEAR_MAX,
    period_filter: str | None = DEFAULT_PERIOD,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean, validate, filter, and calculate demographic rates for the dataset."""
    validate_required_columns(raw_df)

    raw_row_count = int(len(raw_df))
    raw_col_count = int(len(raw_df.columns))
    raw_loc_types = sorted(raw_df["loc_type"].dropna().astype(str).str.strip().unique().tolist())
    raw_periods = sorted(raw_df["period"].dropna().astype(str).str.strip().unique().tolist())
    raw_years = pd.to_numeric(raw_df["year"], errors="coerce").dropna()
    raw_year_min = int(raw_years.min()) if not raw_years.empty else None
    raw_year_max = int(raw_years.max()) if not raw_years.empty else None

    df = filter_historical_subset(
        raw_df,
        loc_type=loc_type,
        year_min=year_min,
        year_max=year_max,
        period_filter=period_filter,
    )

    # Convert numeric columns cleanly without silently dropping valid rows
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["loc_id"] = df["loc_id"].astype("Int64")
    df["year"] = df["year"].astype(int)

    # Clean ISO3 codes: valid ISO3 is 3 uppercase letters
    df["iso3"] = df["iso3"].replace({"nan": "", "None": ""}).str.upper().str.strip()

    # Detect duplicate country-year records
    duplicate_country_year_count = int(df.duplicated(subset=["loc_id", "year"], keep=False).sum())
    duplicate_name_year_count = int(df.duplicated(subset=["location", "year"], keep=False).sum())

    # Track missing values & zero/non-positive population
    missing_summary = {col: int(df[col].isna().sum()) for col in REQUIRED_COLUMNS}
    total_missing = int(sum(missing_summary.values()))
    non_positive_population_count = int((df["population"].isna() | (df["population"] <= 0)).sum())

    # Calculate crude rates safely from births, deaths, and population (> 0 guarded)
    df["birth_rate"] = calculate_birth_rate(df["births"], df["population"])
    df["death_rate"] = calculate_death_rate(df["deaths"], df["population"])
    df["birth_rate_per_1000"] = df["birth_rate"]
    df["death_rate_per_1000"] = df["death_rate"]
    df["natural_change"] = df["births"] - df["deaths"]
    df["natural_change_rate"] = df["birth_rate"] - df["death_rate"]
    df["natural_growth_rate_per_1000"] = df["natural_change_rate"]

    # Sort chronologically within each country to compute accurate YoY % changes
    df = df.sort_values(["location", "year"], kind="mergesort").reset_index(drop=True)

    prev_pop = df.groupby("loc_id", dropna=False)["population"].shift(1)
    prev_year = df.groupby("loc_id", dropna=False)["year"].shift(1)
    consecutive_mask = (df["year"] - prev_year) == 1
    valid_prev_pop = consecutive_mask & prev_pop.notna() & (prev_pop > 0) & df["population"].notna()
    df["yoy_population_growth_pct"] = np.where(
        valid_prev_pop,
        ((df["population"] - prev_pop) / prev_pop) * 100.0,
        np.nan,
    )

    valid_iso3_mask = df["iso3"].str.match(r"^[A-Z]{3}$", na=False)
    invalid_iso3_count = int((~valid_iso3_mask).sum())

    validation_report: dict[str, Any] = {
        "raw_rows": raw_row_count,
        "raw_columns": raw_col_count,
        "raw_column_names": list(raw_df.columns),
        "raw_loc_types": raw_loc_types,
        "raw_periods": raw_periods,
        "raw_year_min": raw_year_min,
        "raw_year_max": raw_year_max,
        "filtered_rows": int(len(df)),
        "filtered_columns": int(len(df.columns)),
        "unique_countries": int(df["location"].nunique()),
        "unique_iso3": int(df.loc[valid_iso3_mask, "iso3"].nunique()),
        "unique_years": int(df["year"].nunique()),
        "filtered_year_min": int(df["year"].min()) if not df.empty else None,
        "filtered_year_max": int(df["year"].max()) if not df.empty else None,
        "missing_by_column": missing_summary,
        "total_missing": total_missing,
        "duplicate_loc_year": duplicate_country_year_count,
        "duplicate_name_year": duplicate_name_year_count,
        "non_positive_population": non_positive_population_count,
        "invalid_iso3_count": invalid_iso3_count,
    }

    return df, validation_report


def save_processed_data(df: pd.DataFrame, output_path: Path | str) -> Path:
    """Persist cleaned dataset to CSV."""
    dest = Path(output_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(dest, index=False)
    return dest
