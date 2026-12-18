"""Tests for demographic formulas, weighted global aggregation, statistics, and insights."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from utils.calculations import (
    calculate_birth_rate,
    calculate_combined_rates,
    calculate_death_rate,
    compute_country_aggregates,
    compute_period_kpis,
    compute_yearly_aggregates,
)
from utils.data_loader import prepare_dashboard_data
from utils.insights import generate_overview_insights
from utils.statistics import (
    compute_indicator_correlations,
    compute_summary_statistics,
    get_country_rankings,
)


def test_birth_and_death_rate_formulas_and_zero_safety() -> None:
    assert calculate_birth_rate(20_000, 1_000_000) == pytest.approx(20.0)
    assert calculate_death_rate(8_500, 1_000_000) == pytest.approx(8.5)

    # Zero, negative, and NaN populations must return NaN safely without raising
    assert np.isnan(calculate_birth_rate(100, 0))
    assert np.isnan(calculate_death_rate(100, -50))
    assert np.isnan(calculate_birth_rate(100, np.nan))

    births = pd.Series([2000.0, 500.0, 100.0])
    pop = pd.Series([100_000.0, 0.0, -10.0])
    rates = calculate_birth_rate(births, pop)
    assert rates.iloc[0] == pytest.approx(20.0)
    assert np.isnan(rates.iloc[1])
    assert np.isnan(rates.iloc[2])


def test_global_combined_rate_uses_weighted_sum_not_simple_mean() -> None:
    # Country A: huge population, low birth rate (10 per 1,000)
    # Country B: tiny population, high birth rate (50 per 1,000)
    # Simple average would be 30.0, true weighted global rate is near 10.04
    df = pd.DataFrame(
        {
            "loc_id": [1, 2],
            "iso3": ["AAA", "BBB"],
            "location": ["Country A", "Country B"],
            "year": [2020, 2020],
            "population": [1_000_000_000, 1_000_000],
            "births": [10_000_000, 50_000],
            "deaths": [8_000_000, 10_000],
            "net_migration": [0, 0],
            "fertility_rate": [1.7, 5.5],
            "life_expectancy": [78.0, 62.0],
            "median_age": [39.0, 18.0],
        }
    )
    df["birth_rate"] = calculate_birth_rate(df["births"], df["population"])
    df["death_rate"] = calculate_death_rate(df["deaths"], df["population"])

    combined = calculate_combined_rates(df)
    expected_birth = (10_050_000 / 1_001_000_000) * 1000.0
    expected_death = (8_010_000 / 1_001_000_000) * 1000.0

    assert combined["combined_birth_rate"] == pytest.approx(expected_birth)
    assert combined["combined_death_rate"] == pytest.approx(expected_death)
    assert combined["combined_birth_rate"] != pytest.approx(df["birth_rate"].mean())


def test_manual_spot_check_on_real_dataset_records() -> None:
    df, _ = prepare_dashboard_data(save_processed=False)
    sample_row = df[(df["iso3"] == "AFG") & (df["year"] == 2000)].iloc[0]

    expected_b = (sample_row["births"] / sample_row["population"]) * 1000.0
    expected_d = (sample_row["deaths"] / sample_row["population"]) * 1000.0
    assert sample_row["birth_rate"] == pytest.approx(expected_b)
    assert sample_row["death_rate"] == pytest.approx(expected_d)
    assert sample_row["natural_change"] == pytest.approx(sample_row["births"] - sample_row["deaths"])

    # Verify yearly 2023 global rate matches manual summed division
    df_2023 = df[df["year"] == 2023]
    yearly_2023 = compute_yearly_aggregates(df_2023).iloc[0]
    manual_global_b_2023 = (df_2023["births"].sum() / df_2023["population"].sum()) * 1000.0
    manual_global_d_2023 = (df_2023["deaths"].sum() / df_2023["population"].sum()) * 1000.0
    assert yearly_2023["birth_rate"] == pytest.approx(manual_global_b_2023)
    assert yearly_2023["death_rate"] == pytest.approx(manual_global_d_2023)


def test_statistics_rankings_correlations_and_insights() -> None:
    df, _ = prepare_dashboard_data(save_processed=False)

    stats = compute_summary_statistics(df["birth_rate"])
    assert stats["count"] == 5688
    assert stats["min"] < stats["median"] < stats["max"]
    assert stats["std"] > 0

    top5_birth = get_country_rankings(df, indicator="birth_rate", n=5, ascending=False)
    assert len(top5_birth) == 5
    assert top5_birth["birth_rate"].is_monotonic_decreasing

    corr_matrix, highlights = compute_indicator_correlations(df)
    assert not corr_matrix.empty
    assert len(highlights) == 4
    # Fertility rate and crude birth rate should be strongly positively correlated
    birth_fert = [h for h in highlights if h["pair"] == "Birth Rate vs Fertility Rate"][0]
    assert birth_fert["r"] > 0.7

    insights = generate_overview_insights(df, full_df=df)
    assert len(insights) >= 3
    empty_insights = generate_overview_insights(df.iloc[0:0], full_df=df)
    assert empty_insights[0]["category"] == "No Data"
    assert compute_country_aggregates(df.iloc[0:0]).empty
    assert compute_period_kpis(df.iloc[0:0])["empty"] is True
