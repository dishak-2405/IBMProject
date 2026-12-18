"""Constants, color palette, schema definitions, and indicator metadata."""

from __future__ import annotations

# Theme Palette (matches design specification)
BG_MAIN = "#0B1224"
BG_SIDEBAR = "#111B32"
BG_CARD = "#17233D"
BG_CARD_ALT = "#1C2B4B"
BORDER_SUBTLE = "rgba(148, 163, 184, 0.18)"

COLOR_BIRTH = "#3B9BFF"
COLOR_DEATH = "#F05273"
COLOR_POPULATION = "#25C6A0"
COLOR_FERTILITY = "#A78BFA"
COLOR_ACCENT_AMBER = "#F59E0B"
COLOR_ACCENT_CYAN = "#38BDF8"

TEXT_MAIN = "#F8FAFC"
TEXT_SECONDARY = "#AAB6CC"

# Dataset filtering & validation constants
REQUIRED_COLUMNS: list[str] = [
    "loc_id",
    "iso3",
    "location",
    "loc_type",
    "year",
    "period",
    "population",
    "births",
    "deaths",
    "net_migration",
    "fertility_rate",
    "life_expectancy",
    "median_age",
]

NUMERIC_COLUMNS: list[str] = [
    "loc_id",
    "year",
    "population",
    "births",
    "deaths",
    "net_migration",
    "fertility_rate",
    "life_expectancy",
    "median_age",
]

DEFAULT_LOC_TYPE = "Country/Area"
DEFAULT_PERIOD = "estimate"
HISTORICAL_YEAR_MIN = 2000
HISTORICAL_YEAR_MAX = 2023

# Indicator metadata for consistent labels, units, colors, and aggregation logic
INDICATOR_META: dict[str, dict[str, str]] = {
    "birth_rate": {
        "label": "Birth Rate",
        "unit": "births per 1,000 people",
        "short_unit": "per 1,000",
        "color": COLOR_BIRTH,
        "agg_method": "weighted_birth_rate",
        "format": "{:.2f}",
    },
    "death_rate": {
        "label": "Death Rate",
        "unit": "deaths per 1,000 people",
        "short_unit": "per 1,000",
        "color": COLOR_DEATH,
        "agg_method": "weighted_death_rate",
        "format": "{:.2f}",
    },
    "population": {
        "label": "Population",
        "unit": "people",
        "short_unit": "people",
        "color": COLOR_POPULATION,
        "agg_method": "sum",
        "format": "{:,.0f}",
    },
    "births": {
        "label": "Births",
        "unit": "total births",
        "short_unit": "births",
        "color": COLOR_BIRTH,
        "agg_method": "sum",
        "format": "{:,.0f}",
    },
    "deaths": {
        "label": "Deaths",
        "unit": "total deaths",
        "short_unit": "deaths",
        "color": COLOR_DEATH,
        "agg_method": "sum",
        "format": "{:,.0f}",
    },
    "fertility_rate": {
        "label": "Fertility Rate",
        "unit": "births per woman",
        "short_unit": "births/woman",
        "color": COLOR_FERTILITY,
        "agg_method": "mean",
        "format": "{:.2f}",
    },
    "life_expectancy": {
        "label": "Life Expectancy",
        "unit": "years",
        "short_unit": "years",
        "color": COLOR_ACCENT_CYAN,
        "agg_method": "mean",
        "format": "{:.2f}",
    },
    "median_age": {
        "label": "Median Age",
        "unit": "years",
        "short_unit": "years",
        "color": COLOR_ACCENT_AMBER,
        "agg_method": "mean",
        "format": "{:.2f}",
    },
    "net_migration": {
        "label": "Net Migration",
        "unit": "people",
        "short_unit": "people",
        "color": COLOR_ACCENT_AMBER,
        "agg_method": "sum",
        "format": "{:,.0f}",
    },
    "natural_change": {
        "label": "Natural Population Change",
        "unit": "births minus deaths",
        "short_unit": "people",
        "color": COLOR_POPULATION,
        "agg_method": "sum",
        "format": "{:,.0f}",
    },
}

TREND_INDICATORS: list[str] = [
    "birth_rate",
    "death_rate",
    "population",
    "births",
    "deaths",
    "fertility_rate",
    "life_expectancy",
    "median_age",
    "net_migration",
]
