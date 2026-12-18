"""Statistical summaries, rankings, and correlation analysis utilities."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from utils.calculations import compute_country_aggregates
from utils.constants import INDICATOR_META


def compute_summary_statistics(series: pd.Series) -> dict[str, float | int]:
    """Compute descriptive statistics for a numeric series, ignoring NaN safely."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return {
            "count": 0,
            "mean": np.nan,
            "median": np.nan,
            "min": np.nan,
            "max": np.nan,
            "std": np.nan,
            "q25": np.nan,
            "q75": np.nan,
        }

    return {
        "count": int(len(clean)),
        "mean": float(clean.mean()),
        "median": float(clean.median()),
        "min": float(clean.min()),
        "max": float(clean.max()),
        "std": float(clean.std(ddof=1)) if len(clean) > 1 else 0.0,
        "q25": float(clean.quantile(0.25)),
        "q75": float(clean.quantile(0.75)),
    }


def get_country_rankings(
    df: pd.DataFrame,
    indicator: str,
    n: int = 10,
    ascending: bool = False,
) -> pd.DataFrame:
    """Rank countries on a selected indicator using properly aggregated country values."""
    if df.empty:
        return pd.DataFrame()

    country_agg = compute_country_aggregates(df)
    if country_agg.empty:
        return pd.DataFrame()

    # For population ranking over a range, rank by latest-year population in the filtered window
    col = "latest_population" if indicator == "population" else indicator
    if col not in country_agg.columns:
        return pd.DataFrame()

    valid = country_agg.dropna(subset=[col]).copy()
    if valid.empty:
        return pd.DataFrame()

    valid = valid.sort_values(col, ascending=ascending).head(n).reset_index(drop=True)
    if indicator == "population":
        valid["population"] = valid["latest_population"]
    return valid


def compute_indicator_correlations(
    df: pd.DataFrame,
    columns: list[str] | None = None,
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Compute Pearson correlation matrix and highlighted key demographic relationships."""
    if columns is None:
        columns = [
            "birth_rate",
            "death_rate",
            "fertility_rate",
            "life_expectancy",
            "median_age",
            "population",
            "births",
            "deaths",
            "net_migration",
        ]

    available_cols = [c for c in columns if c in df.columns]
    if df.empty or len(available_cols) < 2:
        return pd.DataFrame(), []

    numeric_df = df[available_cols].apply(pd.to_numeric, errors="coerce")
    corr_matrix = numeric_df.corr(method="pearson")

    pairs_to_highlight = [
        ("birth_rate", "fertility_rate", "Birth Rate vs Fertility Rate"),
        ("birth_rate", "median_age", "Birth Rate vs Median Age"),
        ("death_rate", "life_expectancy", "Death Rate vs Life Expectancy"),
        ("population", "births", "Population vs Births"),
    ]

    highlights: list[dict[str, Any]] = []
    for col_a, col_b, title in pairs_to_highlight:
        if col_a in corr_matrix.index and col_b in corr_matrix.columns:
            r_val = corr_matrix.loc[col_a, col_b]
            if pd.notna(r_val):
                abs_r = abs(float(r_val))
                if abs_r >= 0.7:
                    strength = "Strong"
                elif abs_r >= 0.4:
                    strength = "Moderate"
                elif abs_r >= 0.2:
                    strength = "Weak"
                else:
                    strength = "Very Weak"
                direction = "Positive" if r_val >= 0 else "Negative"
                highlights.append(
                    {
                        "pair": title,
                        "x": col_a,
                        "y": col_b,
                        "x_label": INDICATOR_META.get(col_a, {}).get("label", col_a),
                        "y_label": INDICATOR_META.get(col_b, {}).get("label", col_b),
                        "r": float(r_val),
                        "strength": strength,
                        "direction": direction,
                    }
                )

    return corr_matrix, highlights
