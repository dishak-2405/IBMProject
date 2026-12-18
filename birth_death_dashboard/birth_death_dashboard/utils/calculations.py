"""Demographic rate formulas, weighted global aggregations, and formatters."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def calculate_birth_rate(
    births: pd.Series | np.ndarray | float,
    population: pd.Series | np.ndarray | float,
) -> pd.Series | float:
    """Calculate crude birth rate per 1,000 people, safely handling zero/invalid population."""
    if isinstance(births, pd.Series) or isinstance(population, pd.Series):
        b = pd.to_numeric(births, errors="coerce")
        p = pd.to_numeric(population, errors="coerce")
        valid = b.notna() & p.notna() & (p > 0)
        result = pd.Series(np.nan, index=p.index if isinstance(p, pd.Series) else b.index, dtype="float64")
        result.loc[valid] = (b.loc[valid] / p.loc[valid]) * 1000.0
        return result

    if births is None or population is None or pd.isna(births) or pd.isna(population) or population <= 0:
        return np.nan
    return (float(births) / float(population)) * 1000.0


def calculate_death_rate(
    deaths: pd.Series | np.ndarray | float,
    population: pd.Series | np.ndarray | float,
) -> pd.Series | float:
    """Calculate crude death rate per 1,000 people, safely handling zero/invalid population."""
    return calculate_birth_rate(deaths, population)


def calculate_combined_rates(df: pd.DataFrame) -> dict[str, float]:
    """Calculate population-weighted combined birth and death rates from summed totals."""
    if df.empty:
        return {
            "sum_births": np.nan,
            "sum_deaths": np.nan,
            "sum_population": np.nan,
            "combined_birth_rate": np.nan,
            "combined_death_rate": np.nan,
            "natural_change": np.nan,
            "natural_change_rate": np.nan,
            "net_migration": np.nan,
        }

    valid_birth = df["births"].notna() & df["population"].notna() & (df["population"] > 0)
    valid_death = df["deaths"].notna() & df["population"].notna() & (df["population"] > 0)

    sum_births = float(df.loc[valid_birth, "births"].sum()) if valid_birth.any() else np.nan
    pop_for_births = float(df.loc[valid_birth, "population"].sum()) if valid_birth.any() else np.nan
    sum_deaths = float(df.loc[valid_death, "deaths"].sum()) if valid_death.any() else np.nan
    pop_for_deaths = float(df.loc[valid_death, "population"].sum()) if valid_death.any() else np.nan

    sum_population = float(df["population"].dropna().sum()) if df["population"].notna().any() else np.nan
    combined_birth_rate = (
        (sum_births / pop_for_births) * 1000.0
        if pd.notna(sum_births) and pd.notna(pop_for_births) and pop_for_births > 0
        else np.nan
    )
    combined_death_rate = (
        (sum_deaths / pop_for_deaths) * 1000.0
        if pd.notna(sum_deaths) and pd.notna(pop_for_deaths) and pop_for_deaths > 0
        else np.nan
    )

    natural_change = (
        sum_births - sum_deaths
        if pd.notna(sum_births) and pd.notna(sum_deaths)
        else np.nan
    )
    natural_change_rate = (
        combined_birth_rate - combined_death_rate
        if pd.notna(combined_birth_rate) and pd.notna(combined_death_rate)
        else np.nan
    )
    net_migration = (
        float(df["net_migration"].dropna().sum())
        if "net_migration" in df.columns and df["net_migration"].notna().any()
        else np.nan
    )

    return {
        "sum_births": sum_births,
        "sum_deaths": sum_deaths,
        "sum_population": sum_population,
        "combined_birth_rate": combined_birth_rate,
        "combined_death_rate": combined_death_rate,
        "natural_change": natural_change,
        "natural_change_rate": natural_change_rate,
        "net_migration": net_migration,
    }


def compute_yearly_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate filtered observations by year using proper weighted global/combined rates."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "year",
                "country_count",
                "population",
                "births",
                "deaths",
                "net_migration",
                "natural_change",
                "birth_rate",
                "death_rate",
                "natural_change_rate",
                "fertility_rate",
                "life_expectancy",
                "median_age",
                "yoy_population_pct",
                "yoy_birth_rate_pct",
                "yoy_death_rate_pct",
            ]
        )

    rows: list[dict[str, Any]] = []
    for year_val, grp in df.groupby("year", sort=True):
        rates = calculate_combined_rates(grp)
        rows.append(
            {
                "year": int(year_val),
                "country_count": int(grp["location"].nunique()),
                "population": rates["sum_population"],
                "births": rates["sum_births"],
                "deaths": rates["sum_deaths"],
                "net_migration": rates["net_migration"],
                "natural_change": rates["natural_change"],
                "birth_rate": rates["combined_birth_rate"],
                "death_rate": rates["combined_death_rate"],
                "natural_change_rate": rates["natural_change_rate"],
                "fertility_rate": float(grp["fertility_rate"].mean()) if grp["fertility_rate"].notna().any() else np.nan,
                "life_expectancy": float(grp["life_expectancy"].mean()) if grp["life_expectancy"].notna().any() else np.nan,
                "median_age": float(grp["median_age"].mean()) if grp["median_age"].notna().any() else np.nan,
            }
        )

    yearly = pd.DataFrame(rows).sort_values("year").reset_index(drop=True)
    yearly["yoy_population_pct"] = yearly["population"].pct_change() * 100.0
    yearly["yoy_birth_rate_pct"] = yearly["birth_rate"].pct_change() * 100.0
    yearly["yoy_death_rate_pct"] = yearly["death_rate"].pct_change() * 100.0
    return yearly


def compute_country_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate filtered observations by country with weighted period birth/death rates."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "loc_id",
                "iso3",
                "location",
                "year_count",
                "start_year",
                "end_year",
                "start_population",
                "latest_population",
                "population_change",
                "population_growth_pct",
                "births",
                "deaths",
                "natural_change",
                "net_migration",
                "birth_rate",
                "death_rate",
                "natural_change_rate",
                "fertility_rate",
                "life_expectancy",
                "median_age",
            ]
        )

    sorted_df = df.sort_values(["location", "year"])
    rows: list[dict[str, Any]] = []
    for (loc_id, iso3, location), grp in sorted_df.groupby(["loc_id", "iso3", "location"], dropna=False, sort=True):
        rates = calculate_combined_rates(grp)
        grp_valid_pop = grp.dropna(subset=["population"])
        start_pop = float(grp_valid_pop.iloc[0]["population"]) if not grp_valid_pop.empty else np.nan
        latest_pop = float(grp_valid_pop.iloc[-1]["population"]) if not grp_valid_pop.empty else np.nan
        pop_change = latest_pop - start_pop if pd.notna(start_pop) and pd.notna(latest_pop) else np.nan
        pop_growth_pct = (
            ((latest_pop - start_pop) / start_pop) * 100.0
            if pd.notna(start_pop) and pd.notna(latest_pop) and start_pop > 0
            else np.nan
        )

        rows.append(
            {
                "loc_id": loc_id,
                "iso3": iso3,
                "location": location,
                "year_count": int(grp["year"].nunique()),
                "start_year": int(grp["year"].min()),
                "end_year": int(grp["year"].max()),
                "start_population": start_pop,
                "latest_population": latest_pop,
                "population_change": pop_change,
                "population_growth_pct": pop_growth_pct,
                "births": rates["sum_births"],
                "deaths": rates["sum_deaths"],
                "natural_change": rates["natural_change"],
                "net_migration": rates["net_migration"],
                "birth_rate": rates["combined_birth_rate"],
                "death_rate": rates["combined_death_rate"],
                "natural_change_rate": rates["natural_change_rate"],
                "fertility_rate": float(grp["fertility_rate"].mean()) if grp["fertility_rate"].notna().any() else np.nan,
                "life_expectancy": float(grp["life_expectancy"].mean()) if grp["life_expectancy"].notna().any() else np.nan,
                "median_age": float(grp["median_age"].mean()) if grp["median_age"].notna().any() else np.nan,
            }
        )

    return pd.DataFrame(rows).sort_values("location").reset_index(drop=True)


def compute_period_kpis(
    filtered_df: pd.DataFrame,
    full_df: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Compute Overview KPI metrics and meaningful period-over-period comparisons."""
    if filtered_df.empty:
        return {
            "empty": True,
            "birth_rate": np.nan,
            "death_rate": np.nan,
            "latest_population": np.nan,
            "start_population": np.nan,
            "fertility_rate": np.nan,
            "life_expectancy": np.nan,
            "median_age": np.nan,
            "total_births": np.nan,
            "total_deaths": np.nan,
            "natural_change": np.nan,
            "natural_growth_rate": np.nan,
            "net_migration": np.nan,
            "birth_rate_delta": np.nan,
            "death_rate_delta": np.nan,
            "population_delta_pct": np.nan,
            "fertility_delta": np.nan,
            "comparison_label": None,
            "year_min": None,
            "year_max": None,
        }

    rates = calculate_combined_rates(filtered_df)
    yearly = compute_yearly_aggregates(filtered_df)
    y_min = int(yearly["year"].min())
    y_max = int(yearly["year"].max())

    latest_row = yearly.iloc[-1]
    start_row = yearly.iloc[0]

    latest_pop = float(latest_row["population"])
    start_pop = float(start_row["population"])
    fertility_mean = float(filtered_df["fertility_rate"].mean()) if filtered_df["fertility_rate"].notna().any() else np.nan
    life_exp_mean = float(filtered_df["life_expectancy"].mean()) if filtered_df["life_expectancy"].notna().any() else np.nan
    median_age_mean = float(filtered_df["median_age"].mean()) if filtered_df["median_age"].notna().any() else np.nan

    birth_delta = np.nan
    death_delta = np.nan
    pop_delta_pct = np.nan
    fertility_delta = np.nan
    comparison_label = None

    if len(yearly) >= 2:
        # Compare latest year vs earliest year in the selected window for clear period trend
        birth_delta = float(latest_row["birth_rate"] - start_row["birth_rate"])
        death_delta = float(latest_row["death_rate"] - start_row["death_rate"])
        if pd.notna(start_pop) and start_pop > 0:
            pop_delta_pct = ((latest_pop - start_pop) / start_pop) * 100.0
        fertility_delta = float(latest_row["fertility_rate"] - start_row["fertility_rate"])
        comparison_label = f"{y_max} vs {y_min}"
    elif full_df is not None and not full_df.empty:
        # Single year selected: compare against immediate prior year for the same country selection
        prev_year = y_min - 1
        countries = filtered_df["location"].unique().tolist()
        prev_df = full_df[(full_df["year"] == prev_year) & (full_df["location"].isin(countries))]
        if not prev_df.empty:
            prev_rates = calculate_combined_rates(prev_df)
            birth_delta = float(rates["combined_birth_rate"] - prev_rates["combined_birth_rate"])
            death_delta = float(rates["combined_death_rate"] - prev_rates["combined_death_rate"])
            prev_pop = float(prev_rates["sum_population"])
            if pd.notna(prev_pop) and prev_pop > 0:
                pop_delta_pct = ((latest_pop - prev_pop) / prev_pop) * 100.0
            prev_fert = float(prev_df["fertility_rate"].mean())
            if pd.notna(prev_fert) and pd.notna(fertility_mean):
                fertility_delta = float(fertility_mean - prev_fert)
            comparison_label = f"vs {prev_year}"

    return {
        "empty": False,
        "birth_rate": rates["combined_birth_rate"],
        "death_rate": rates["combined_death_rate"],
        "latest_population": latest_pop,
        "start_population": start_pop,
        "fertility_rate": fertility_mean,
        "life_expectancy": life_exp_mean,
        "median_age": median_age_mean,
        "total_births": rates["sum_births"],
        "total_deaths": rates["sum_deaths"],
        "natural_change": rates["natural_change"],
        "natural_growth_rate": rates["natural_change_rate"],
        "net_migration": rates["net_migration"],
        "birth_rate_delta": birth_delta,
        "death_rate_delta": death_delta,
        "population_delta_pct": pop_delta_pct,
        "fertility_delta": fertility_delta,
        "comparison_label": comparison_label,
        "year_min": y_min,
        "year_max": y_max,
    }


def format_large_number(value: float | int | None, decimals: int = 2) -> str:
    """Format large population/birth/death values clearly (B, M, K)."""
    if value is None or pd.isna(value):
        return "N/A"
    num = float(value)
    abs_num = abs(num)
    sign = "-" if num < 0 else ""
    if abs_num >= 1_000_000_000:
        return f"{sign}{abs_num / 1_000_000_000:.{decimals}f}B"
    if abs_num >= 1_000_000:
        return f"{sign}{abs_num / 1_000_000:.{decimals}f}M"
    if abs_num >= 1_000:
        return f"{sign}{abs_num / 1_000:.1f}K"
    return f"{num:,.0f}"


def format_rate(value: float | None, decimals: int = 2) -> str:
    """Format demographic rate or indicator safely."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.{decimals}f}"
