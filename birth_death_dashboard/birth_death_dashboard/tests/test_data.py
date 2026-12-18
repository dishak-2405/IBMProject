"""Tests for CSV loading, validation, filtering, cleaning, and exports."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import pytest

from utils.data_cleaning import (
    clean_and_enrich_data,
    filter_historical_subset,
    validate_required_columns,
)
from utils.data_loader import (
    ALT_RAW_DATA_PATH,
    DEFAULT_RAW_DATA_PATH,
    load_raw_dataset,
    prepare_dashboard_data,
)
from utils.filters import apply_filters


def test_raw_csv_loads_and_has_required_columns() -> None:
    df = load_raw_dataset(DEFAULT_RAW_DATA_PATH)
    assert not df.empty
    validate_required_columns(df)
    alt_df = load_raw_dataset(ALT_RAW_DATA_PATH)
    assert len(alt_df) == len(df) == 8058


def test_validate_required_columns_raises_on_missing() -> None:
    bad_df = pd.DataFrame({"iso3": ["USA"], "year": [2020]})
    with pytest.raises(ValueError, match="missing required column"):
        validate_required_columns(bad_df)


def test_historical_subset_counts_and_quality() -> None:
    cleaned_df, report = prepare_dashboard_data(
        raw_path=DEFAULT_RAW_DATA_PATH,
        save_processed=False,
    )
    assert report["filtered_rows"] == 5688
    assert report["unique_countries"] == 237
    assert report["unique_years"] == 24
    assert report["filtered_year_min"] == 2000
    assert report["filtered_year_max"] == 2023
    assert report["total_missing"] == 0
    assert report["duplicate_loc_year"] == 0
    assert report["non_positive_population"] == 0
    assert len(cleaned_df) == 5688
    assert "birth_rate" in cleaned_df.columns
    assert "death_rate" in cleaned_df.columns
    assert "birth_rate_per_1000" in cleaned_df.columns
    assert "death_rate_per_1000" in cleaned_df.columns
    assert "natural_growth_rate_per_1000" in cleaned_df.columns

    full_df, full_report = prepare_dashboard_data(
        raw_path=ALT_RAW_DATA_PATH,
        save_processed=False,
        year_min=1990,
        year_max=2023,
    )
    assert full_report["filtered_rows"] == 8058
    assert full_report["unique_countries"] == 237
    assert len(full_df) == 8058


def test_filter_excludes_projections_and_non_country_rows() -> None:
    synthetic = pd.DataFrame(
        {
            "loc_id": [1, 2, 3],
            "iso3": ["AAA", "BBB", "WLD"],
            "location": ["Alpha", "Beta", "World"],
            "loc_type": ["Country/Area", "Country/Area", "World"],
            "year": [2020, 2035, 2020],
            "period": ["estimate", "projection", "estimate"],
            "population": [1_000_000, 1_000_000, 8_000_000_000],
            "births": [15_000, 12_000, 130_000_000],
            "deaths": [8_000, 9_000, 60_000_000],
            "net_migration": [100, 50, 0],
            "fertility_rate": [2.1, 1.9, 2.3],
            "life_expectancy": [72.0, 75.0, 72.5],
            "median_age": [30.0, 34.0, 30.2],
        }
    )
    filtered = filter_historical_subset(synthetic)
    assert len(filtered) == 1
    assert filtered.iloc[0]["location"] == "Alpha"


def test_apply_filters_year_country_search_and_empty() -> None:
    cleaned_df, _ = prepare_dashboard_data(save_processed=False)
    sub = apply_filters(cleaned_df, year_range=(2020, 2023), countries=["India", "Japan"])
    assert set(sub["location"].unique()) == {"India", "Japan"}
    assert set(sub["year"].unique()) == {2020, 2021, 2022, 2023}

    search_sub = apply_filters(cleaned_df, search_query="IND")
    assert "India" in search_sub["location"].values

    empty_sub = apply_filters(cleaned_df, year_range=(1900, 1910))
    assert empty_sub.empty


def test_excel_and_csv_export_serialization(tmp_path: Path) -> None:
    cleaned_df, _ = prepare_dashboard_data(save_processed=False)
    sample = cleaned_df.head(15).copy()

    csv_bytes = sample.to_csv(index=False).encode("utf-8")
    assert b"birth_rate" in csv_bytes
    assert b"death_rate" in csv_bytes

    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        sample.to_excel(writer, index=False, sheet_name="Demographic_Data")
    excel_buffer.seek(0)
    reloaded = pd.read_excel(excel_buffer, sheet_name="Demographic_Data", engine="openpyxl")
    assert len(reloaded) == 15
    assert "birth_rate" in reloaded.columns
