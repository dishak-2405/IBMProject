"""Page 6: Data Explorer."""

from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from utils.data_loader import get_active_dashboard_data
from utils.filters import apply_filters
from utils.ui import inject_custom_css, render_page_header, render_stat_mini_card
from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_BIRTH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
)

inject_custom_css()

df, _ = get_active_dashboard_data()
all_columns = df.columns.tolist()
default_columns = [
    "iso3",
    "location",
    "year",
    "population",
    "births",
    "deaths",
    "birth_rate",
    "death_rate",
    "fertility_rate",
    "life_expectancy",
    "median_age",
    "net_migration",
]
default_columns = [c for c in default_columns if c in all_columns]
all_years = sorted(df["year"].unique().tolist())

if "de_search" not in st.session_state:
    st.session_state["de_search"] = ""
if "de_years" not in st.session_state:
    st.session_state["de_years"] = []
if "de_columns" not in st.session_state:
    st.session_state["de_columns"] = default_columns
if "de_sort_col" not in st.session_state:
    st.session_state["de_sort_col"] = "year"
if "de_sort_asc" not in st.session_state:
    st.session_state["de_sort_asc"] = False


def _reset_explorer() -> None:
    st.session_state["de_search"] = ""
    st.session_state["de_years"] = []
    st.session_state["de_columns"] = default_columns
    st.session_state["de_sort_col"] = "year"
    st.session_state["de_sort_asc"] = False


def convert_df_to_csv_bytes(dataframe: pd.DataFrame) -> bytes:
    """Serialize filtered dataframe to UTF-8 CSV bytes."""
    return dataframe.to_csv(index=False).encode("utf-8")


def convert_df_to_excel_bytes(dataframe: pd.DataFrame) -> bytes:
    """Serialize filtered dataframe to an Excel (.xlsx) workbook in memory via openpyxl."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="Demographic_Data")
    return buffer.getvalue()


render_page_header(
    title="Data Explorer",
    subtitle="Search, filter, sort, inspect data quality, and export the verified historical dataset.",
    badge_text="Dataset Table & Export",
)

# Filter Bar
with st.container(border=True):
    f1, f2, f3, f4, f5 = st.columns([1.8, 1.5, 1.3, 0.9, 0.8], vertical_alignment="bottom")
    with f1:
        search_text = st.text_input(
            "Search Country or ISO3",
            key="de_search",
            placeholder="e.g., India, BRA, Japan...",
        )
    with f2:
        selected_years = st.multiselect(
            "Filter by Year(s)",
            options=all_years,
            key="de_years",
            placeholder="All years (2000–2023)",
        )
    with f3:
        sort_col = st.selectbox(
            "Sort Column",
            options=all_columns,
            key="de_sort_col",
        )
    with f4:
        sort_order = st.selectbox(
            "Order",
            options=[False, True],
            format_func=lambda asc: "Ascending" if asc else "Descending",
            key="de_sort_asc",
        )
    with f5:
        st.button("Reset", use_container_width=True, on_click=_reset_explorer)

    selected_columns = st.multiselect(
        "Columns to Display & Export",
        options=all_columns,
        key="de_columns",
    )

filtered_df = apply_filters(df, search_query=search_text)
if selected_years:
    filtered_df = filtered_df[filtered_df["year"].isin(selected_years)].copy()

if sort_col in filtered_df.columns and not filtered_df.empty:
    filtered_df = filtered_df.sort_values(sort_col, ascending=sort_order, kind="mergesort")

display_cols = selected_columns if selected_columns else default_columns
export_df = filtered_df[display_cols].reset_index(drop=True)

# Summary Metrics Row
m_cols = st.columns(4)
with m_cols[0]:
    render_stat_mini_card("Filtered Rows", f"{len(export_df):,} / {len(df):,}", COLOR_BIRTH)
with m_cols[1]:
    n_countries = int(filtered_df["location"].nunique()) if not filtered_df.empty else 0
    render_stat_mini_card("Countries / Areas", f"{n_countries:,}", COLOR_POPULATION)
with m_cols[2]:
    render_stat_mini_card("Displayed Columns", f"{len(display_cols)}", COLOR_FERTILITY)
with m_cols[3]:
    missing_cells = int(export_df.isna().sum().sum()) if not export_df.empty else 0
    render_stat_mini_card("Missing Values", f"{missing_cells:,}", COLOR_ACCENT_AMBER)

st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

if export_df.empty:
    st.warning("No matching records found. Clear search or year filters to view rows.")
else:
    with st.container(border=True):
        # Download controls
        dl1, dl2, dl3 = st.columns([1.2, 1.2, 3.6], vertical_alignment="center")
        with dl1:
            st.download_button(
                label="Download CSV",
                data=convert_df_to_csv_bytes(export_df),
                file_name="filtered_population_indicators.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with dl2:
            st.download_button(
                label="Download Excel (.xlsx)",
                data=convert_df_to_excel_bytes(export_df),
                file_name="filtered_population_indicators.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with dl3:
            st.caption(
                f"Showing {len(export_df):,} records across {len(display_cols)} selected columns "
                "(includes calculated `birth_rate` and `death_rate`)."
            )

        st.dataframe(export_df, use_container_width=True, height=440, hide_index=True)

# Data Quality & Schema Diagnostics
diag1, diag2 = st.columns(2)
with diag1:
    with st.container(border=True):
        st.markdown("**Missing-Value Summary (Filtered Subset)**")
        if export_df.empty:
            st.info("No rows to summarize.")
        else:
            missing_tbl = pd.DataFrame(
                {
                    "Column": export_df.columns,
                    "Missing Count": [int(export_df[c].isna().sum()) for c in export_df.columns],
                    "Missing %": [round(float(export_df[c].isna().mean() * 100), 2) for c in export_df.columns],
                }
            )
            st.dataframe(missing_tbl, use_container_width=True, hide_index=True, height=280)

with diag2:
    with st.container(border=True):
        st.markdown("**Data Type Summary**")
        dtype_tbl = pd.DataFrame(
            {
                "Column": export_df.columns,
                "Pandas Dtype": [str(export_df[c].dtype) for c in export_df.columns],
                "Non-Null Count": [int(export_df[c].notna().sum()) for c in export_df.columns],
            }
        )
        st.dataframe(dtype_tbl, use_container_width=True, hide_index=True, height=280)
