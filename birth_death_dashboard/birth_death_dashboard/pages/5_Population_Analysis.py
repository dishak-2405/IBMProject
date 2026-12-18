"""Page 5: Population Analysis."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.calculations import (
    compute_country_aggregates,
    compute_period_kpis,
    compute_yearly_aggregates,
    format_large_number,
)
from utils.charts import (
    build_births_vs_deaths_chart,
    build_diverging_bar_chart,
    build_horizontal_ranking_chart,
    build_multi_country_line_chart,
    build_single_series_line_chart,
)
from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_BIRTH,
    COLOR_DEATH,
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

clamp_year_range_state("pop_year_range", y_min_all, y_max_all)
if "pop_countries" not in st.session_state:
    st.session_state["pop_countries"] = []
if "pop_top_n" not in st.session_state:
    st.session_state["pop_top_n"] = 10


def _reset_pop_filters() -> None:
    st.session_state["pop_year_range"] = (y_min_all, y_max_all)
    st.session_state["pop_countries"] = []
    st.session_state["pop_top_n"] = 10


render_page_header(
    title="Population Analysis",
    subtitle="Examine total population scale, natural change (births minus deaths), and net migration dynamics.",
    badge_text="Population Dynamics",
)

# Filters
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.8, 2.4, 1.0, 0.9], vertical_alignment="bottom")
    with f1:
        year_range = st.slider(
            "Year Range",
            min_value=y_min_all,
            max_value=y_max_all,
            key="pop_year_range",
        )
    with f2:
        selected_countries = st.multiselect(
            "Countries / Areas (optional)",
            options=all_countries,
            key="pop_countries",
            placeholder="All 237 countries/areas",
        )
    with f3:
        top_n = st.selectbox("Top N Countries", options=[5, 10, 15, 20], key="pop_top_n")
    with f4:
        st.button("Reset Filters", use_container_width=True, on_click=_reset_pop_filters)

filtered_df = apply_filters(df, year_range=year_range, countries=selected_countries)
if filtered_df.empty:
    st.warning("No records match the current filters.")
    st.stop()

kpis = compute_period_kpis(filtered_df, full_df=df)
yearly_df = compute_yearly_aggregates(filtered_df)
country_agg = compute_country_aggregates(filtered_df)

# Five Population KPI Cards
k_cols = st.columns(5)
with k_cols[0]:
    p_delta = kpis["population_delta_pct"]
    render_kpi_card(
        label="Total Population",
        value=format_large_number(kpis["latest_population"]),
        unit=f"year {kpis['year_max']}",
        accent_color=COLOR_POPULATION,
        delta_text=f"{p_delta:+.2f}%" if pd.notna(p_delta) else None,
        delta_tone="positive" if pd.notna(p_delta) and p_delta >= 0 else "negative",
    )
with k_cols[1]:
    render_kpi_card(
        label="Total Births",
        value=format_large_number(kpis["total_births"]),
        unit=f"cumulative ({kpis['year_min']}–{kpis['year_max']})",
        accent_color=COLOR_BIRTH,
    )
with k_cols[2]:
    render_kpi_card(
        label="Total Deaths",
        value=format_large_number(kpis["total_deaths"]),
        unit=f"cumulative ({kpis['year_min']}–{kpis['year_max']})",
        accent_color=COLOR_DEATH,
    )
with k_cols[3]:
    nat_val = kpis["natural_change"]
    render_kpi_card(
        label="Natural Change",
        value=format_large_number(nat_val),
        unit="births minus deaths",
        accent_color=COLOR_POPULATION if pd.notna(nat_val) and nat_val >= 0 else COLOR_DEATH,
    )
with k_cols[4]:
    mig_val = kpis["net_migration"]
    render_kpi_card(
        label="Net Migration",
        value=format_large_number(mig_val),
        unit="cumulative net balance",
        accent_color=COLOR_ACCENT_AMBER,
    )

st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

st.info(
    "**Natural Population Change vs. Total Population Growth:** "
    "Natural population change equals `Births - Deaths`, which measures only vital events. "
    "Total population growth reflects **both** natural change and **net migration** (`Immigration - Emigration`), "
    "as well as demographic accounting adjustments over time. Consequently, `Births - Deaths` alone does not equal total population growth."
)

# Charts 1 & 2: Population Trend Over Time & Country-wise Population Comparison
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                yearly_df,
                "year",
                "population",
                "Total Population Trend Over Time",
                color=COLOR_POPULATION,
                y_title="Population",
                height=370,
                fill_area=True,
            ),
            use_container_width=True,
        )

with c2:
    with st.container(border=True):
        if selected_countries:
            comp_names = selected_countries[:10]
        else:
            comp_names = (
                country_agg.sort_values("latest_population", ascending=False)["location"]
                .head(min(top_n, 8))
                .tolist()
            )
        comp_df = filtered_df[filtered_df["location"].isin(comp_names)]
        st.plotly_chart(
            build_multi_country_line_chart(
                comp_df,
                indicator="population",
                title="Country-Wise Population Comparison",
                height=370,
            ),
            use_container_width=True,
        )

# Charts 3 & 4: Population Ranking & Births vs Deaths
c3, c4 = st.columns(2)
with c3:
    with st.container(border=True):
        pop_rank = get_country_rankings(filtered_df, "population", n=top_n, ascending=False)
        st.plotly_chart(
            build_horizontal_ranking_chart(
                pop_rank,
                indicator="population",
                title=f"Top {top_n} Countries by Population ({kpis['year_max']})",
                color=COLOR_POPULATION,
                height=370,
            ),
            use_container_width=True,
        )

with c4:
    with st.container(border=True):
        st.plotly_chart(
            build_births_vs_deaths_chart(
                yearly_df,
                x_col="year",
                title="Annual Births vs Deaths",
                height=370,
            ),
            use_container_width=True,
        )

# Charts 5 & 6: Natural Population Change by Country & Net Migration Comparison
half_n = max(3, top_n // 2)
valid_nat = country_agg.dropna(subset=["natural_change"])
if len(valid_nat) > top_n:
    nat_subset = pd.concat(
        [
            valid_nat.nlargest(half_n, "natural_change"),
            valid_nat.nsmallest(half_n, "natural_change"),
        ]
    ).drop_duplicates(subset=["location"])
else:
    nat_subset = valid_nat

valid_mig = country_agg.dropna(subset=["net_migration"])
if len(valid_mig) > top_n:
    mig_subset = pd.concat(
        [
            valid_mig.nlargest(half_n, "net_migration"),
            valid_mig.nsmallest(half_n, "net_migration"),
        ]
    ).drop_duplicates(subset=["location"])
else:
    mig_subset = valid_mig

c5, c6 = st.columns(2)
with c5:
    with st.container(border=True):
        st.plotly_chart(
            build_diverging_bar_chart(
                nat_subset,
                value_col="natural_change",
                title=f"Natural Population Change by Country ({kpis['year_min']}–{kpis['year_max']})",
                x_title="Cumulative Births Minus Deaths",
                height=390,
            ),
            use_container_width=True,
        )

with c6:
    with st.container(border=True):
        st.plotly_chart(
            build_diverging_bar_chart(
                mig_subset,
                value_col="net_migration",
                title=f"Net Migration Balance by Country ({kpis['year_min']}–{kpis['year_max']})",
                x_title="Cumulative Net Migration",
                height=390,
            ),
            use_container_width=True,
        )
