"""Interactive filtering helpers and Streamlit filter widget components."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.constants import HISTORICAL_YEAR_MAX, HISTORICAL_YEAR_MIN


def apply_filters(
    df: pd.DataFrame,
    year_range: tuple[int, int] | None = None,
    countries: list[str] | None = None,
    search_query: str = "",
) -> pd.DataFrame:
    """Filter dataset by year range, selected countries, and optional search substring."""
    if df.empty:
        return df.copy()

    mask = pd.Series(True, index=df.index)
    if year_range is not None:
        y_start, y_end = int(year_range[0]), int(year_range[1])
        mask &= (df["year"] >= y_start) & (df["year"] <= y_end)

    if countries:
        mask &= df["location"].isin(countries)

    if search_query and search_query.strip():
        q = search_query.strip().lower()
        mask &= (
            df["location"].str.lower().str.contains(q, na=False)
            | df["iso3"].str.lower().str.contains(q, na=False)
        )

    return df.loc[mask].copy()


def clamp_year_range_state(key: str, y_min: int, y_max: int) -> None:
    """Initialize or clamp a stored year-range tuple to the active dataset bounds."""
    if key not in st.session_state:
        st.session_state[key] = (y_min, y_max)
        return
    cur_start, cur_end = st.session_state[key]
    new_start = max(y_min, min(int(cur_start), y_max))
    new_end = min(y_max, max(int(cur_end), y_min))
    if new_start > new_end:
        new_start, new_end = y_min, y_max
    st.session_state[key] = (new_start, new_end)


def init_overview_filter_state(df: pd.DataFrame) -> tuple[int, int]:
    """Initialize global overview filter session state keys if absent."""
    y_min = int(df["year"].min()) if not df.empty else HISTORICAL_YEAR_MIN
    y_max = int(df["year"].max()) if not df.empty else HISTORICAL_YEAR_MAX

    clamp_year_range_state("overview_year_range", y_min, y_max)
    if "overview_countries" not in st.session_state:
        st.session_state["overview_countries"] = []
    return y_min, y_max


def reset_overview_filters(y_min: int, y_max: int) -> None:
    """Reset overview filter state back to full historical period and all countries."""
    st.session_state["overview_year_range"] = (y_min, y_max)
    st.session_state["overview_countries"] = []
