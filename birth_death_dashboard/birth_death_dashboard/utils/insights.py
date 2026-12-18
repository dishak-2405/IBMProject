"""Data-driven insight generation strictly computed from filtered dataset records."""

from __future__ import annotations

from typing import Any

import pandas as pd

from utils.calculations import (
    compute_country_aggregates,
    compute_period_kpis,
    format_large_number,
)


def generate_overview_insights(
    filtered_df: pd.DataFrame,
    full_df: pd.DataFrame | None = None,
) -> list[dict[str, str]]:
    """Generate dynamic demographic insights strictly from the active filtered subset."""
    if filtered_df.empty:
        return [
            {
                "category": "No Data",
                "title": "No Matching Records",
                "detail": "No country-year records match the current filter criteria. Adjust or reset filters to inspect demographic insights.",
                "tone": "neutral",
            }
        ]

    country_agg = compute_country_aggregates(filtered_df)
    kpis = compute_period_kpis(filtered_df, full_df=full_df)
    insights: list[dict[str, str]] = []

    y_min = int(filtered_df["year"].min())
    y_max = int(filtered_df["year"].max())
    period_label = f"{y_min}" if y_min == y_max else f"{y_min}–{y_max}"

    # 1. Birth vs Death balance across the selected scope
    b_rate = kpis["birth_rate"]
    d_rate = kpis["death_rate"]
    if pd.notna(b_rate) and pd.notna(d_rate):
        diff = b_rate - d_rate
        relation = "higher than" if diff > 0 else ("lower than" if diff < 0 else "equal to")
        insights.append(
            {
                "category": "Natural Balance",
                "title": f"Birth Rate Exceeds Death Rate ({period_label})"
                if diff > 0
                else f"Death Rate Matches or Exceeds Birth Rate ({period_label})",
                "detail": (
                    f"Across the selected scope ({period_label}), the population-weighted birth rate "
                    f"({b_rate:.2f} per 1,000) is {relation} the death rate ({d_rate:.2f} per 1,000), "
                    f"yielding a net natural rate of {diff:+.2f} per 1,000."
                ),
                "tone": "birth" if diff >= 0 else "death",
            }
        )

    # 2. Highest & lowest birth rate countries
    valid_birth = country_agg.dropna(subset=["birth_rate"])
    if not valid_birth.empty:
        max_b = valid_birth.loc[valid_birth["birth_rate"].idxmax()]
        min_b = valid_birth.loc[valid_birth["birth_rate"].idxmin()]
        if len(valid_birth) > 1:
            insights.append(
                {
                    "category": "Birth Rate Extremes",
                    "title": f"Highest: {max_b['location']} | Lowest: {min_b['location']}",
                    "detail": (
                        f"{max_b['location']} recorded the highest birth rate at {max_b['birth_rate']:.2f} births "
                        f"per 1,000 people, while {min_b['location']} recorded the lowest at "
                        f"{min_b['birth_rate']:.2f} births per 1,000 people."
                    ),
                    "tone": "birth",
                }
            )
        else:
            insights.append(
                {
                    "category": "Country Birth Rate",
                    "title": f"{max_b['location']}: {max_b['birth_rate']:.2f} per 1,000",
                    "detail": (
                        f"During {period_label}, {max_b['location']} averaged {max_b['birth_rate']:.2f} "
                        f"births per 1,000 people ({format_large_number(max_b['births'])} cumulative births)."
                    ),
                    "tone": "birth",
                }
            )

    # 3. Highest & lowest death rate countries
    valid_death = country_agg.dropna(subset=["death_rate"])
    if not valid_death.empty:
        max_d = valid_death.loc[valid_death["death_rate"].idxmax()]
        min_d = valid_death.loc[valid_death["death_rate"].idxmin()]
        if len(valid_death) > 1:
            insights.append(
                {
                    "category": "Death Rate Extremes",
                    "title": f"Highest: {max_d['location']} | Lowest: {min_d['location']}",
                    "detail": (
                        f"{max_d['location']} had the highest death rate at {max_d['death_rate']:.2f} deaths "
                        f"per 1,000 people, whereas {min_d['location']} had the lowest at "
                        f"{min_d['death_rate']:.2f} deaths per 1,000 people."
                    ),
                    "tone": "death",
                }
            )
        else:
            insights.append(
                {
                    "category": "Country Death Rate",
                    "title": f"{max_d['location']}: {max_d['death_rate']:.2f} per 1,000",
                    "detail": (
                        f"During {period_label}, {max_d['location']} averaged {max_d['death_rate']:.2f} "
                        f"deaths per 1,000 people ({format_large_number(max_d['deaths'])} cumulative deaths)."
                    ),
                    "tone": "death",
                }
            )

    # 4. Population change over selected period
    start_pop = kpis["start_population"]
    latest_pop = kpis["latest_population"]
    pop_pct = kpis["population_delta_pct"]
    nat_change = kpis["natural_change"]
    if y_min != y_max and pd.notna(start_pop) and pd.notna(latest_pop) and pd.notna(pop_pct):
        pop_diff = latest_pop - start_pop
        direction = "grew" if pop_diff >= 0 else "declined"
        insights.append(
            {
                "category": "Population Trajectory",
                "title": f"Population {direction.capitalize()} {abs(pop_pct):.2f}% ({y_min} to {y_max})",
                "detail": (
                    f"Total population shifted from {format_large_number(start_pop)} in {y_min} to "
                    f"{format_large_number(latest_pop)} in {y_max} ({pop_diff:+,.0f} people). "
                    f"Cumulative natural change (births minus deaths) over the period was {nat_change:+,.0f}."
                ),
                "tone": "population",
            }
        )
    elif pd.notna(nat_change):
        insights.append(
            {
                "category": "Demographic Snapshot",
                "title": f"Total Population in {y_max}: {format_large_number(latest_pop)}",
                "detail": (
                    f"In {y_max}, total population reached {format_large_number(latest_pop)} with "
                    f"{format_large_number(kpis['total_births'])} births, {format_large_number(kpis['total_deaths'])} deaths, "
                    f"and an average fertility rate of {kpis['fertility_rate']:.2f} births per woman."
                ),
                "tone": "population",
            }
        )

    return insights
