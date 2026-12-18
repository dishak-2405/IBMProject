"""Page 1: Overview Dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.calculations import (
    compute_country_aggregates,
    compute_period_kpis,
    compute_yearly_aggregates,
    format_large_number,
    format_rate,
)
from utils.charts import (
    build_birth_death_trend_chart,
    build_birth_vs_death_grouped_bar,
    build_horizontal_ranking_chart,
    build_single_series_line_chart,
    build_world_choropleth,
)
from utils.constants import (
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
)
from utils.data_loader import get_active_dashboard_data
from utils.filters import apply_filters, init_overview_filter_state, reset_overview_filters
from utils.insights import generate_overview_insights
from utils.statistics import get_country_rankings
from utils.ui import (
    inject_custom_css,
    render_insight_card,
    render_kpi_card,
    render_page_header,
)

inject_custom_css()

df, _ = get_active_dashboard_data()
y_min_all, y_max_all = init_overview_filter_state(df)
all_countries = sorted(df["location"].unique().tolist())

render_page_header(
    title="Birth & Death Rate Analytics Dashboard",
    subtitle="Explore global and country-level demographic trends.",
    badge_text=f"Historical Estimates · {y_min_all}–{y_max_all}",
)

# Top Filter Controls
with st.container(border=True):
    f_col1, f_col2, f_col3 = st.columns([2.2, 2.8, 1.0], vertical_alignment="bottom")
    with f_col1:
        year_range = st.slider(
            "Year Range",
            min_value=y_min_all,
            max_value=y_max_all,
            key="overview_year_range",
        )
    with f_col2:
        selected_countries = st.multiselect(
            "Countries / Areas (leave empty for Global)",
            options=all_countries,
            key="overview_countries",
            placeholder="All 237 countries/areas",
        )
    with f_col3:
        st.button(
            "Reset Filters",
            use_container_width=True,
            on_click=reset_overview_filters,
            args=(y_min_all, y_max_all),
        )

filtered_df = apply_filters(df, year_range=year_range, countries=selected_countries)

if filtered_df.empty:
    st.warning("No records match the current filter selection. Click 'Reset Filters' to restore the view.")
    st.stop()

kpis = compute_period_kpis(filtered_df, full_df=df)
yearly_df = compute_yearly_aggregates(filtered_df)
country_df = compute_country_aggregates(filtered_df)
comp_label = kpis["comparison_label"]

# Four KPI Cards
kpi_cols = st.columns(4)

with kpi_cols[0]:
    b_delta = kpis["birth_rate_delta"]
    b_delta_str = f"{b_delta:+.2f} ({comp_label})" if pd.notna(b_delta) and comp_label else None
    b_tone = "positive" if pd.notna(b_delta) and b_delta >= 0 else "negative"
    render_kpi_card(
        label="Birth Rate",
        value=format_rate(kpis["birth_rate"]),
        unit="births per 1,000 people",
        accent_color=COLOR_BIRTH,
        delta_text=b_delta_str,
        delta_tone=b_tone,
    )

with kpi_cols[1]:
    d_delta = kpis["death_rate_delta"]
    d_delta_str = f"{d_delta:+.2f} ({comp_label})" if pd.notna(d_delta) and comp_label else None
    d_tone = "negative" if pd.notna(d_delta) and d_delta > 0 else "positive"
    render_kpi_card(
        label="Death Rate",
        value=format_rate(kpis["death_rate"]),
        unit="deaths per 1,000 people",
        accent_color=COLOR_DEATH,
        delta_text=d_delta_str,
        delta_tone=d_tone,
    )

with kpi_cols[2]:
    p_delta = kpis["population_delta_pct"]
    p_delta_str = f"{p_delta:+.2f}% ({comp_label})" if pd.notna(p_delta) and comp_label else None
    p_tone = "positive" if pd.notna(p_delta) and p_delta >= 0 else "negative"
    render_kpi_card(
        label="Total Population",
        value=format_large_number(kpis["latest_population"]),
        unit=f"people (year {kpis['year_max']})",
        accent_color=COLOR_POPULATION,
        delta_text=p_delta_str,
        delta_tone=p_tone,
    )

with kpi_cols[3]:
    f_delta = kpis["fertility_delta"]
    f_delta_str = f"{f_delta:+.2f} ({comp_label})" if pd.notna(f_delta) and comp_label else None
    f_tone = "neutral"
    render_kpi_card(
        label="Fertility Rate",
        value=format_rate(kpis["fertility_rate"]),
        unit="births per woman (avg)",
        accent_color=COLOR_FERTILITY,
        delta_text=f_delta_str,
        delta_tone=f_tone,
    )

st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

# Supplementary Vital Totals & Natural Growth KPI Row
kpi_cols_2 = st.columns(3)
period_span_lbl = f"{kpis['year_min']}" if kpis["year_min"] == kpis["year_max"] else f"{kpis['year_min']}–{kpis['year_max']}"
with kpi_cols_2[0]:
    render_kpi_card(
        label="Total Births",
        value=format_large_number(kpis["total_births"]),
        unit=f"cumulative births ({period_span_lbl})",
        accent_color=COLOR_BIRTH,
    )
with kpi_cols_2[1]:
    render_kpi_card(
        label="Total Deaths",
        value=format_large_number(kpis["total_deaths"]),
        unit=f"cumulative deaths ({period_span_lbl})",
        accent_color=COLOR_DEATH,
    )
with kpi_cols_2[2]:
    nat_rate = kpis["natural_growth_rate"]
    nat_change = kpis["natural_change"]
    nat_accent = COLOR_POPULATION if pd.notna(nat_rate) and nat_rate >= 0 else COLOR_DEATH
    nat_delta_str = f"Natural change: {format_large_number(nat_change)}" if pd.notna(nat_change) else None
    render_kpi_card(
        label="Natural Growth Rate",
        value=f"{nat_rate:+.2f}" if pd.notna(nat_rate) else "N/A",
        unit="per 1,000 (excl. migration)",
        accent_color=nat_accent,
        delta_text=nat_delta_str,
        delta_tone="positive" if pd.notna(nat_rate) and nat_rate >= 0 else "negative",
    )

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# Charts Row 1: Trend + Birth vs Death Comparison
row1_col1, row1_col2 = st.columns([1.25, 1.0])
scope_suffix = "Selected Countries" if selected_countries else "Global (Weighted)"

with row1_col1:
    with st.container(border=True):
        st.plotly_chart(
            build_birth_death_trend_chart(
                yearly_df,
                title=f"Birth & Death Rate Trends — {scope_suffix}",
            ),
            use_container_width=True,
        )

with row1_col2:
    with st.container(border=True):
        bar_title = (
            "Birth Rate vs Death Rate (Selected Countries)"
            if selected_countries
            else "Birth Rate vs Death Rate (Global by Year)"
        )
        st.plotly_chart(
            build_birth_vs_death_grouped_bar(
                yearly_df,
                country_df=country_df,
                selected_countries=selected_countries,
                title=bar_title,
            ),
            use_container_width=True,
        )

# Charts Row 2: Top 5 Countries by Birth Rate & Death Rate
top5_birth = get_country_rankings(filtered_df, indicator="birth_rate", n=5, ascending=False)
top5_death = get_country_rankings(filtered_df, indicator="death_rate", n=5, ascending=False)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    with st.container(border=True):
        st.plotly_chart(
            build_horizontal_ranking_chart(
                top5_birth,
                indicator="birth_rate",
                title="Top 5 Countries by Birth Rate",
                color=COLOR_BIRTH,
                height=320,
            ),
            use_container_width=True,
        )

with row2_col2:
    with st.container(border=True):
        st.plotly_chart(
            build_horizontal_ranking_chart(
                top5_death,
                indicator="death_rate",
                title="Top 5 Countries by Death Rate",
                color=COLOR_DEATH,
                height=320,
            ),
            use_container_width=True,
        )

# Key Insights Section
st.markdown('<div class="section-heading">Key Demographic Insights</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">Automatically computed from the currently active filters.</div>',
    unsafe_allow_html=True,
)

insights = generate_overview_insights(filtered_df, full_df=df)
insight_cols = st.columns(2)
for idx, item in enumerate(insights):
    with insight_cols[idx % 2]:
        render_insight_card(
            category=item["category"],
            title=item["title"],
            detail=item["detail"],
            tone=item["tone"],
        )
        st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

# Population Trend Chart
with st.container(border=True):
    st.plotly_chart(
        build_single_series_line_chart(
            yearly_df,
            "year",
            "population",
            f"Population Trend Over Time — {scope_suffix}",
            color=COLOR_POPULATION,
            y_title="Total Population",
            height=330,
            fill_area=True,
        ),
        use_container_width=True,
    )

# World Choropleth Map Section
with st.container(border=True):
    map_header_col1, map_header_col2 = st.columns([2.2, 1.0], vertical_alignment="center")
    with map_header_col1:
        st.markdown(
            '<div class="section-heading" style="margin-top:0.2rem;">World Demographic Map</div>',
            unsafe_allow_html=True,
        )
    with map_header_col2:
        map_metric_label = st.radio(
            "Map Indicator",
            options=["Birth Rate", "Death Rate"],
            horizontal=True,
            label_visibility="collapsed",
        )
    map_indicator = "birth_rate" if map_metric_label == "Birth Rate" else "death_rate"
    period_str = (
        f"{kpis['year_min']}"
        if kpis["year_min"] == kpis["year_max"]
        else f"{kpis['year_min']}–{kpis['year_max']}"
    )
    st.plotly_chart(
        build_world_choropleth(
            country_df,
            indicator=map_indicator,
            title=f"Global {map_metric_label} by Country ({period_str})",
        ),
        use_container_width=True,
    )
