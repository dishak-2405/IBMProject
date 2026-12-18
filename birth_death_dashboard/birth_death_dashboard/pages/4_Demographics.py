"""Page 4: Demographics."""

from __future__ import annotations

import streamlit as st

from utils.calculations import (
    compute_country_aggregates,
    compute_period_kpis,
    compute_yearly_aggregates,
    format_large_number,
    format_rate,
)
from utils.charts import (
    build_horizontal_ranking_chart,
    build_scatter_chart,
    build_single_series_line_chart,
)
from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_ACCENT_CYAN,
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
)
from utils.data_loader import get_active_dashboard_data
from utils.filters import apply_filters, clamp_year_range_state
from utils.statistics import get_country_rankings
from utils.ui import inject_custom_css, render_kpi_card, render_page_header

inject_custom_css()

df, _ = get_active_dashboard_data()
all_countries = sorted(df["location"].unique().tolist())
y_min_all = int(df["year"].min())
y_max_all = int(df["year"].max())

clamp_year_range_state("demo_year_range", y_min_all, y_max_all)
if "demo_countries" not in st.session_state:
    st.session_state["demo_countries"] = []
if "demo_top_n" not in st.session_state:
    st.session_state["demo_top_n"] = 10


def _reset_demo_filters() -> None:
    st.session_state["demo_year_range"] = (y_min_all, y_max_all)
    st.session_state["demo_countries"] = []
    st.session_state["demo_top_n"] = 10


render_page_header(
    title="Demographics",
    subtitle="Analyze fertility rates, median age, life expectancy, and vital demographic relationships.",
    badge_text="Demographic Indicators",
)

st.info(
    "Data Scope Note: The supplied dataset does not break down population counts by age bracket or sex. "
    "No synthetic population pyramid or age/sex distribution is generated; this page focuses strictly on "
    "verified demographic indicators present in the dataset."
)

# Filters
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.8, 2.4, 1.0, 0.9], vertical_alignment="bottom")
    with f1:
        year_range = st.slider(
            "Year Range",
            min_value=y_min_all,
            max_value=y_max_all,
            key="demo_year_range",
        )
    with f2:
        selected_countries = st.multiselect(
            "Countries / Areas (optional)",
            options=all_countries,
            key="demo_countries",
            placeholder="All 237 countries/areas",
        )
    with f3:
        top_n = st.selectbox("Ranking Top N", options=[5, 10, 15, 20], key="demo_top_n")
    with f4:
        st.button("Reset Filters", use_container_width=True, on_click=_reset_demo_filters)

filtered_df = apply_filters(df, year_range=year_range, countries=selected_countries)
if filtered_df.empty:
    st.warning("No records match the current filters.")
    st.stop()

kpis = compute_period_kpis(filtered_df, full_df=df)
country_agg = compute_country_aggregates(filtered_df)

# KPI Summary Row
k_cols = st.columns(6)
kpi_specs = [
    ("Fertility Rate", format_rate(kpis["fertility_rate"]), "births/woman", COLOR_FERTILITY),
    ("Median Age", format_rate(kpis["median_age"]), "years (avg)", COLOR_ACCENT_AMBER),
    ("Life Expectancy", format_rate(kpis["life_expectancy"]), "years (avg)", COLOR_ACCENT_CYAN),
    ("Population", format_large_number(kpis["latest_population"]), f"year {kpis['year_max']}", COLOR_POPULATION),
    ("Birth Rate", format_rate(kpis["birth_rate"]), "per 1,000", COLOR_BIRTH),
    ("Death Rate", format_rate(kpis["death_rate"]), "per 1,000", COLOR_DEATH),
]
for col, (lbl, val, unit, acc) in zip(k_cols, kpi_specs):
    with col:
        render_kpi_card(label=lbl, value=val, unit=unit, accent_color=acc)

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# 1, 2, 3: Country comparisons for Fertility, Median Age, Life Expectancy
sort_col1, sort_col2 = st.columns([1.4, 3.6])
with sort_col1:
    rank_mode = st.radio("Ranking Order", ["Highest Countries", "Lowest Countries"], horizontal=True)
ascending_flag = rank_mode == "Lowest Countries"

r1_c1, r1_c2, r1_c3 = st.columns(3)
with r1_c1:
    with st.container(border=True):
        fert_rank = get_country_rankings(filtered_df, "fertility_rate", n=top_n, ascending=ascending_flag)
        st.plotly_chart(
            build_horizontal_ranking_chart(
                fert_rank,
                "fertility_rate",
                f"Fertility Rate ({rank_mode.split()[0]} {top_n})",
                color=COLOR_FERTILITY,
                height=370,
            ),
            use_container_width=True,
        )
with r1_c2:
    with st.container(border=True):
        age_rank = get_country_rankings(filtered_df, "median_age", n=top_n, ascending=ascending_flag)
        st.plotly_chart(
            build_horizontal_ranking_chart(
                age_rank,
                "median_age",
                f"Median Age ({rank_mode.split()[0]} {top_n})",
                color=COLOR_ACCENT_AMBER,
                height=370,
            ),
            use_container_width=True,
        )
with r1_c3:
    with st.container(border=True):
        le_rank = get_country_rankings(filtered_df, "life_expectancy", n=top_n, ascending=ascending_flag)
        st.plotly_chart(
            build_horizontal_ranking_chart(
                le_rank,
                "life_expectancy",
                f"Life Expectancy ({rank_mode.split()[0]} {top_n})",
                color=COLOR_ACCENT_CYAN,
                height=370,
            ),
            use_container_width=True,
        )

# 4 & 5: Birth Rate vs Median Age, Death Rate vs Life Expectancy
r2_c1, r2_c2 = st.columns(2)
with r2_c1:
    with st.container(border=True):
        st.plotly_chart(
            build_scatter_chart(
                country_agg,
                x_col="median_age",
                y_col="birth_rate",
                color_col="fertility_rate",
                size_col="latest_population",
                title=f"Birth Rate vs Median Age ({kpis['year_min']}–{kpis['year_max']})",
                height=410,
            ),
            use_container_width=True,
        )
with r2_c2:
    with st.container(border=True):
        st.plotly_chart(
            build_scatter_chart(
                country_agg,
                x_col="life_expectancy",
                y_col="death_rate",
                color_col="median_age",
                size_col="latest_population",
                title=f"Death Rate vs Life Expectancy ({kpis['year_min']}–{kpis['year_max']})",
                height=410,
            ),
            use_container_width=True,
        )

yearly_demo = compute_yearly_aggregates(filtered_df)
with st.container(border=True):
    st.plotly_chart(
        build_single_series_line_chart(
            yearly_demo,
            "year",
            "population",
            f"Population Trend Across Selected Demographic Scope ({kpis['year_min']}–{kpis['year_max']})",
            color=COLOR_POPULATION,
            y_title="Total Population",
            height=330,
            fill_area=True,
        ),
        use_container_width=True,
    )
