"""Page 3: Trends & Statistics."""

from __future__ import annotations

import streamlit as st

from utils.calculations import compute_yearly_aggregates, format_large_number
from utils.charts import (
    build_birth_death_trend_chart,
    build_box_plot_chart,
    build_correlation_heatmap,
    build_histogram_chart,
    build_horizontal_ranking_chart,
    build_scatter_chart,
    build_single_series_line_chart,
    build_yoy_change_chart,
)
from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
    INDICATOR_META,
    TREND_INDICATORS,
)
from utils.data_loader import get_active_dashboard_data
from utils.filters import apply_filters, clamp_year_range_state
from utils.statistics import (
    compute_indicator_correlations,
    compute_summary_statistics,
    get_country_rankings,
)
from utils.ui import (
    inject_custom_css,
    render_insight_card,
    render_page_header,
    render_stat_mini_card,
)

inject_custom_css()

df, _ = get_active_dashboard_data()
all_countries = sorted(df["location"].unique().tolist())
y_min_all = int(df["year"].min())
y_max_all = int(df["year"].max())

if "ts_indicator" not in st.session_state:
    st.session_state["ts_indicator"] = "birth_rate"
clamp_year_range_state("ts_year_range", y_min_all, y_max_all)
if "ts_countries" not in st.session_state:
    st.session_state["ts_countries"] = []


def _reset_trends_filters() -> None:
    st.session_state["ts_indicator"] = "birth_rate"
    st.session_state["ts_year_range"] = (y_min_all, y_max_all)
    st.session_state["ts_countries"] = []


render_page_header(
    title="Trends & Statistics",
    subtitle="Descriptive statistics, historical distributions, year-over-year changes, and indicator correlations.",
    badge_text="Statistical Analysis",
)

# Filters
with st.container(border=True):
    f1, f2, f3, f4 = st.columns([1.8, 1.8, 2.4, 1.0], vertical_alignment="bottom")
    with f1:
        indicator = st.selectbox(
            "Select Indicator",
            options=TREND_INDICATORS,
            format_func=lambda k: INDICATOR_META[k]["label"],
            key="ts_indicator",
        )
    with f2:
        year_range = st.slider(
            "Year Range",
            min_value=y_min_all,
            max_value=y_max_all,
            key="ts_year_range",
        )
    with f3:
        selected_countries = st.multiselect(
            "Countries / Areas (optional)",
            options=all_countries,
            key="ts_countries",
            placeholder="All 237 countries/areas",
        )
    with f4:
        st.button("Reset Filters", use_container_width=True, on_click=_reset_trends_filters)

filtered_df = apply_filters(df, year_range=year_range, countries=selected_countries)
if filtered_df.empty:
    st.warning("No records match the current selection.")
    st.stop()

meta = INDICATOR_META[indicator]
stats = compute_summary_statistics(filtered_df[indicator])
yearly_df = compute_yearly_aggregates(filtered_df)
yearly_df["yoy_selected_pct"] = yearly_df[indicator].pct_change() * 100.0

is_count = indicator in {"population", "births", "deaths", "net_migration"}

def _fmt_stat(val: float) -> str:
    return format_large_number(val) if is_count else f"{val:.2f}"

# Record Scope & 5 Statistical Summary Cards
n_obs = len(filtered_df)
n_countries = int(filtered_df["location"].nunique())
st.caption(
    f"Statistical summaries below describe **{n_obs:,}** country-year observations "
    f"across **{n_countries:,}** countries/areas ({year_range[0]}–{year_range[1]}) for **{meta['label']}**."
)

s_cols = st.columns(5)
stat_items = [
    ("Mean", _fmt_stat(stats["mean"]), COLOR_BIRTH),
    ("Median", _fmt_stat(stats["median"]), COLOR_POPULATION),
    ("Minimum", _fmt_stat(stats["min"]), COLOR_FERTILITY),
    ("Maximum", _fmt_stat(stats["max"]), COLOR_DEATH),
    ("Std Deviation", _fmt_stat(stats["std"]), COLOR_ACCENT_AMBER),
]
for col, (lbl, val, acc) in zip(s_cols, stat_items):
    with col:
        render_stat_mini_card(lbl, val, accent_color=acc)

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# Charts 1 & 2
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        agg_note = "Weighted" if indicator in {"birth_rate", "death_rate"} else (
            "Summed" if is_count else "Country Average"
        )
        st.plotly_chart(
            build_single_series_line_chart(
                yearly_df,
                "year",
                indicator,
                f"Historical Trend: {meta['label']} ({agg_note})",
                color=meta["color"],
                y_title=meta["unit"],
                height=360,
            ),
            use_container_width=True,
        )
with c2:
    with st.container(border=True):
        st.plotly_chart(
            build_birth_death_trend_chart(
                yearly_df,
                title="Birth vs Death Rate Comparison Over Time",
            ),
            use_container_width=True,
        )

# Charts 3 & 4
c3, c4 = st.columns(2)
with c3:
    with st.container(border=True):
        st.plotly_chart(
            build_yoy_change_chart(
                yearly_df,
                value_col="yoy_selected_pct",
                title=f"Year-over-Year % Change: {meta['label']}",
                height=360,
            ),
            use_container_width=True,
        )
with c4:
    with st.container(border=True):
        top_rank = get_country_rankings(filtered_df, indicator=indicator, n=10, ascending=False)
        st.plotly_chart(
            build_horizontal_ranking_chart(
                top_rank,
                indicator=indicator,
                title=f"Top 10 Countries by {meta['label']}",
                color=meta["color"],
                height=360,
            ),
            use_container_width=True,
        )

# Charts 5 & 6
c5, c6 = st.columns(2)
with c5:
    with st.container(border=True):
        st.plotly_chart(
            build_histogram_chart(
                filtered_df,
                indicator=indicator,
                title=f"Distribution Histogram: {meta['label']} (Country-Year Observations)",
                height=360,
            ),
            use_container_width=True,
        )
with c6:
    with st.container(border=True):
        st.plotly_chart(
            build_box_plot_chart(
                filtered_df,
                indicator=indicator,
                title=f"Spread & Outliers by Year: {meta['label']}",
                group_by_year=True,
                height=360,
            ),
            use_container_width=True,
        )

if indicator != "population":
    with st.container(border=True):
        st.plotly_chart(
            build_single_series_line_chart(
                yearly_df,
                "year",
                "population",
                "Total Population Trend Across Selected Scope",
                color=COLOR_POPULATION,
                y_title="Total Population",
                height=320,
                fill_area=True,
            ),
            use_container_width=True,
        )

# Correlation Analysis Section
st.markdown('<div class="section-heading">Correlation Analysis</div>', unsafe_allow_html=True)
st.info(
    "Statistical Note: Pearson correlation coefficients (r) measure linear association between variables "
    "across the filtered observations. Correlation does not prove causation."
)

corr_matrix, corr_highlights = compute_indicator_correlations(filtered_df)

if corr_highlights:
    h_cols = st.columns(len(corr_highlights))
    for col, item in zip(h_cols, corr_highlights):
        with col:
            render_insight_card(
                category=f"{item['strength']} {item['direction']}",
                title=item["pair"],
                detail=f"Pearson r = {item['r']:+.3f} (linear association in filtered observations; not causal proof).",
                tone="birth" if item["r"] >= 0 else "death",
            )
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

hm_col, sc_col = st.columns([1.15, 1.0])
with hm_col:
    with st.container(border=True):
        st.plotly_chart(build_correlation_heatmap(corr_matrix), use_container_width=True)

with sc_col:
    with st.container(border=True):
        pair_options = {
            "Birth Rate vs Fertility Rate": ("fertility_rate", "birth_rate"),
            "Birth Rate vs Median Age": ("median_age", "birth_rate"),
            "Death Rate vs Life Expectancy": ("life_expectancy", "death_rate"),
            "Population vs Births": ("population", "births"),
        }
        selected_pair = st.selectbox("Inspect Variable Relationship", list(pair_options.keys()))
        x_c, y_c = pair_options[selected_pair]
        latest_yr = int(filtered_df["year"].max())
        snap_df = filtered_df[filtered_df["year"] == latest_yr]
        st.plotly_chart(
            build_scatter_chart(
                snap_df,
                x_col=x_c,
                y_col=y_c,
                title=f"{selected_pair} ({latest_yr} Cross-Section)",
                height=385,
            ),
            use_container_width=True,
        )
