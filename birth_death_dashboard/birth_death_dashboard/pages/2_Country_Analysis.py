"""Page 2: Country Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.calculations import (
    compute_country_aggregates,
    compute_period_kpis,
    format_large_number,
    format_rate,
)
from utils.charts import (
    build_births_vs_deaths_chart,
    build_multi_country_line_chart,
    build_single_series_line_chart,
    build_world_choropleth,
)
from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_ACCENT_CYAN,
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
    INDICATOR_META,
)
from utils.data_loader import get_active_dashboard_data
from utils.filters import apply_filters, clamp_year_range_state
from utils.ui import inject_custom_css, render_kpi_card, render_page_header

inject_custom_css()

df, _ = get_active_dashboard_data()
all_countries = sorted(df["location"].unique().tolist())
y_min_all = int(df["year"].min())
y_max_all = int(df["year"].max())

if "ca_country" not in st.session_state:
    st.session_state["ca_country"] = "India" if "India" in all_countries else all_countries[0]
clamp_year_range_state("ca_year_range", y_min_all, y_max_all)
if "ca_indicator" not in st.session_state:
    st.session_state["ca_indicator"] = "birth_rate"


def _reset_country_filters() -> None:
    st.session_state["ca_country"] = "India" if "India" in all_countries else all_countries[0]
    st.session_state["ca_year_range"] = (y_min_all, y_max_all)
    st.session_state["ca_indicator"] = "birth_rate"


render_page_header(
    title="Country Analysis",
    subtitle="Inspect country-specific birth rates, death rates, population dynamics, and cross-country comparisons.",
    badge_text="Country Deep Dive",
)

# Filters
with st.container(border=True):
    c1, c2, c3, c4 = st.columns([2.0, 2.0, 1.8, 1.0], vertical_alignment="bottom")
    with c1:
        selected_country = st.selectbox(
            "Select Country / Area",
            options=all_countries,
            key="ca_country",
        )
    with c2:
        year_range = st.slider(
            "Year Range",
            min_value=y_min_all,
            max_value=y_max_all,
            key="ca_year_range",
        )
    with c3:
        focus_options = ["birth_rate", "death_rate", "population", "fertility_rate", "life_expectancy"]
        focus_indicator = st.selectbox(
            "Comparison Indicator",
            options=focus_options,
            format_func=lambda k: INDICATOR_META[k]["label"],
            key="ca_indicator",
        )
    with c4:
        st.button("Reset", use_container_width=True, on_click=_reset_country_filters)

country_df = apply_filters(df, year_range=year_range, countries=[selected_country]).sort_values("year")

if country_df.empty:
    st.warning("No records found for this country and year range.")
    st.stop()

kpis = compute_period_kpis(country_df, full_df=df)

# Six Country KPI Cards
row_kpi_1 = st.columns(3)
with row_kpi_1[0]:
    render_kpi_card(
        label="Population",
        value=format_large_number(kpis["latest_population"]),
        unit=f"people ({kpis['year_max']})",
        accent_color=COLOR_POPULATION,
        delta_text=f"{kpis['population_delta_pct']:+.2f}% ({kpis['comparison_label']})"
        if pd.notna(kpis["population_delta_pct"]) and kpis["comparison_label"]
        else None,
        delta_tone="positive" if pd.notna(kpis["population_delta_pct"]) and kpis["population_delta_pct"] >= 0 else "negative",
    )
with row_kpi_1[1]:
    render_kpi_card(
        label="Birth Rate",
        value=format_rate(kpis["birth_rate"]),
        unit="births per 1,000 people",
        accent_color=COLOR_BIRTH,
    )
with row_kpi_1[2]:
    render_kpi_card(
        label="Death Rate",
        value=format_rate(kpis["death_rate"]),
        unit="deaths per 1,000 people",
        accent_color=COLOR_DEATH,
    )

st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
row_kpi_2 = st.columns(3)
with row_kpi_2[0]:
    render_kpi_card(
        label="Fertility Rate",
        value=format_rate(kpis["fertility_rate"]),
        unit="births per woman (avg)",
        accent_color=COLOR_FERTILITY,
    )
with row_kpi_2[1]:
    render_kpi_card(
        label="Life Expectancy",
        value=format_rate(kpis["life_expectancy"]),
        unit="years (avg)",
        accent_color=COLOR_ACCENT_CYAN,
    )
with row_kpi_2[2]:
    render_kpi_card(
        label="Median Age",
        value=format_rate(kpis["median_age"]),
        unit="years (avg)",
        accent_color=COLOR_ACCENT_AMBER,
    )

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# 6 Country Charts
g1_c1, g1_c2 = st.columns(2)
with g1_c1:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                country_df,
                "year",
                "birth_rate",
                f"{selected_country}: Birth Rate Over Time",
                color=COLOR_BIRTH,
                y_title="Births per 1,000 people",
            ),
            use_container_width=True,
        )
with g1_c2:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                country_df,
                "year",
                "death_rate",
                f"{selected_country}: Death Rate Over Time",
                color=COLOR_DEATH,
                y_title="Deaths per 1,000 people",
            ),
            use_container_width=True,
        )

g2_c1, g2_c2 = st.columns(2)
with g2_c1:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                country_df,
                "year",
                "population",
                f"{selected_country}: Population Over Time",
                color=COLOR_POPULATION,
                y_title="Population",
                fill_area=True,
            ),
            use_container_width=True,
        )
with g2_c2:
    with st.container(border=True):
        st.plotly_chart(
            build_births_vs_deaths_chart(
                country_df,
                x_col="year",
                title=f"{selected_country}: Annual Births vs Deaths",
            ),
            use_container_width=True,
        )

g3_c1, g3_c2 = st.columns(2)
with g3_c1:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                country_df,
                "year",
                "fertility_rate",
                f"{selected_country}: Fertility Rate Over Time",
                color=COLOR_FERTILITY,
                y_title="Births per woman",
            ),
            use_container_width=True,
        )
with g3_c2:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                country_df,
                "year",
                "life_expectancy",
                f"{selected_country}: Life Expectancy Over Time",
                color=COLOR_ACCENT_CYAN,
                y_title="Years",
            ),
            use_container_width=True,
        )

# Multi-Country Comparison Section
st.markdown('<div class="section-heading">Multi-Country Comparison</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">Select multiple countries to compare historical trajectories and summary metrics side by side.</div>',
    unsafe_allow_html=True,
)

default_peers = [c for c in [selected_country, "United States of America", "China", "Nigeria", "Japan"] if c in all_countries]
if len(default_peers) < 2:
    default_peers = all_countries[:3]

compare_countries = st.multiselect(
    "Select Countries to Compare",
    options=all_countries,
    default=list(dict.fromkeys(default_peers)),
)

if not compare_countries:
    st.info("Select at least one country above to compare indicators.")
else:
    comp_df = apply_filters(df, year_range=year_range, countries=compare_countries)
    comp_summary = compute_country_aggregates(comp_df)

    with st.container(border=True):
        meta = INDICATOR_META[focus_indicator]
        st.plotly_chart(
            build_multi_country_line_chart(
                comp_df,
                indicator=focus_indicator,
                title=f"Country Comparison: {meta['label']} ({year_range[0]}–{year_range[1]})",
            ),
            use_container_width=True,
        )

    with st.container(border=True):
        st.markdown("**Comparison Summary Table**")
        display_cols = comp_summary[
            [
                "location",
                "iso3",
                "latest_population",
                "birth_rate",
                "death_rate",
                "natural_change_rate",
                "natural_change",
                "fertility_rate",
                "life_expectancy",
                "median_age",
            ]
        ].rename(
            columns={
                "location": "Country",
                "iso3": "ISO3",
                "latest_population": f"Population ({year_range[1]})",
                "birth_rate": "Birth Rate (/1,000)",
                "death_rate": "Death Rate (/1,000)",
                "natural_change_rate": "Natural Growth Rate (/1,000)",
                "natural_change": "Natural Change",
                "fertility_rate": "Fertility Rate",
                "life_expectancy": "Life Expectancy (yrs)",
                "median_age": "Median Age (yrs)",
            }
        )
        st.dataframe(
            display_cols.style.format(
                {
                    f"Population ({year_range[1]})": "{:,.0f}",
                    "Birth Rate (/1,000)": "{:.2f}",
                    "Death Rate (/1,000)": "{:.2f}",
                    "Natural Growth Rate (/1,000)": "{:+.2f}",
                    "Natural Change": "{:+,.0f}",
                    "Fertility Rate": "{:.2f}",
                    "Life Expectancy (yrs)": "{:.2f}",
                    "Median Age (yrs)": "{:.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with st.container(border=True):
        map_ind = focus_indicator if focus_indicator in {"birth_rate", "death_rate"} else "birth_rate"
        map_lbl = "Birth Rate" if map_ind == "birth_rate" else "Death Rate"
        st.plotly_chart(
            build_world_choropleth(
                comp_summary,
                indicator=map_ind,
                title=f"Selected Countries ISO3 Map ({map_lbl}, {year_range[0]}–{year_range[1]})",
            ),
            use_container_width=True,
        )
