"""Page 7: About & Methodology."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.data_loader import get_active_dashboard_data
from utils.ui import inject_custom_css, render_page_header, render_stat_mini_card
from utils.constants import COLOR_BIRTH, COLOR_DEATH, COLOR_FERTILITY, COLOR_POPULATION

inject_custom_css()

df, report = get_active_dashboard_data()

render_page_header(
    title="About & Methodology",
    subtitle="Project architecture, verified dataset coverage, demographic rate formulas, and analytical limitations.",
    badge_text="Documentation & Standards",
)

# Validated Dataset Metrics
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_stat_mini_card("Raw Dataset Rows", f"{report.get('raw_rows', 0):,}", COLOR_FERTILITY)
with k2:
    render_stat_mini_card("Filtered Records (2000–2023)", f"{report.get('filtered_rows', 0):,}", COLOR_BIRTH)
with k3:
    render_stat_mini_card("Countries / Areas", f"{report.get('unique_countries', 0):,}", COLOR_POPULATION)
with k4:
    render_stat_mini_card("Duplicates / Missing", f"{report.get('duplicate_loc_year', 0)} / {report.get('total_missing', 0)}", COLOR_DEATH)

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

col_left, col_right = st.columns(2)

with col_left:
    with st.container(border=True):
        st.markdown("### Project Overview")
        st.markdown(
            """
            The **Birth & Death Rate Analytics Dashboard** is an exploratory demographic analytics application designed
            to examine global and country-level vital statistics, fertility patterns, life expectancy, median age,
            and population dynamics over historical periods.

            - **Focus**: Pure statistical analysis, interactive data visualization, country comparison, and verified metrics.
            - **Scope Policy**: All KPIs, charts, rankings, tables, and insights are computed directly from the supplied dataset
              with zero hardcoded statistics or predictive/machine-learning forecasts.
            """
        )

    with st.container(border=True):
        st.markdown("### Dataset Information & Validation")
        raw_cols = ", ".join(f"`{c}`" for c in report.get("raw_column_names", []))
        st.markdown(
            f"""
            - **Source Files**: `data/population-indicators.csv` & `data/birth_rate_project_under_10000.csv` (CSV-formatted text loaded via `pd.read_csv()`, original files kept unmodified; enriched output stored in `data/processed_data.csv`).
            - **Raw Coverage**: {report.get('raw_rows', 0):,} rows × {report.get('raw_columns', 0)} columns covering years {report.get('raw_year_min')}–{report.get('raw_year_max')}.
            - **Active Subset Filters Applied**: `loc_type == "Country/Area"`, `{report.get('filtered_year_min')} <= year <= {report.get('filtered_year_max')}`, and `period == "estimate"`.
            - **Validated Subset Size**: **{report.get('filtered_rows', 0):,}** records across **{report.get('unique_countries', 0):,}** countries/areas and **{report.get('unique_years', 0)}** years.
            - **Data Quality Checks**: **{report.get('total_missing', 0)}** missing required values, **{report.get('duplicate_loc_year', 0)}** duplicate country-year keys, and **{report.get('non_positive_population', 0)}** zero/negative population entries.
            - **Raw Columns**: {raw_cols}
            - **Derived Columns Added**: `birth_rate` / `birth_rate_per_1000`, `death_rate` / `death_rate_per_1000`, `natural_change`, `natural_change_rate` / `natural_growth_rate_per_1000`, `yoy_population_growth_pct`.
            """
        )

with col_right:
    with st.container(border=True):
        st.markdown("### Calculation Methodology")
        st.markdown(
            """
            #### 1. Crude Birth Rate & Crude Death Rate (Country-Year Level)
            Both rates are derived programmatically from raw counts and expressed per 1,000 people:
            """
        )
        st.latex(r"\text{Birth Rate} = \left(\frac{\text{Births}}{\text{Population}}\right) \times 1000")
        st.latex(r"\text{Death Rate} = \left(\frac{\text{Deaths}}{\text{Population}}\right) \times 1000")
        st.markdown(
            """
            Any zero, negative, or missing population values are guarded safely to avoid division-by-zero errors (`NaN`).

            #### 2. Global & Combined Group Aggregation
            Combined rates are **population-weighted**, never simple arithmetic averages of country rates:
            """
        )
        st.latex(r"\text{Combined Birth Rate} = \left(\frac{\sum \text{Births}}{\sum \text{Population}}\right) \times 1000")
        st.latex(r"\text{Combined Death Rate} = \left(\frac{\sum \text{Deaths}}{\sum \text{Population}}\right) \times 1000")
        st.markdown(
            """
            #### 3. Natural Change vs. Total Population Growth
            - **Natural Population Change** = `Births - Deaths`
            - **Total Population Growth** combines natural change **plus** net migration (`net_migration`) and inter-year demographic accounting.
            - **Historical Comparisons**: Multi-year views compare the latest year in the selected range against the starting year; single-year views compare against the prior historical year when available.
            """
        )

with st.container(border=True):
    lim_col, stack_col = st.columns(2)
    with lim_col:
        st.markdown("### Dataset & Analytical Limitations")
        st.markdown(
            """
            - **No Age/Sex Breakdowns**: The dataset does not contain population counts disaggregated by age group or biological sex, so age-sex population pyramids cannot be constructed without additional data.
            - **No Unverified Regional Groups**: Continent/region groupings require an external verified country-to-region mapping file and are intentionally omitted rather than guessed.
            - **Population Denominator Dependency**: Crude rates depend directly on the provided `population` denominator and represent demographic estimates rather than causal models or forecasts.
            - **Correlation vs. Causation**: Pearson correlation coefficients shown in *Trends & Statistics* quantify linear association only and do not establish causal relationships.
            """
        )
    with stack_col:
        st.markdown("### Technology Stack")
        stack_df = pd.DataFrame(
            [
                {"Layer": "Runtime & Language", "Technology": "Python 3.11", "Purpose": "Core application logic & calculations"},
                {"Layer": "Web Framework", "Technology": "Streamlit", "Purpose": "Multi-page interactive analytics UI & caching"},
                {"Layer": "Data Processing", "Technology": "Pandas & NumPy", "Purpose": "Validation, filtering, vectorized aggregations & stats"},
                {"Layer": "Visualization", "Technology": "Plotly Express & Graph Objects", "Purpose": "Interactive charts, choropleth map & hover details"},
                {"Layer": "Export & Testing", "Technology": "OpenPyXL & Pytest", "Purpose": "Excel workbook export & automated verification tests"},
            ]
        )
        st.dataframe(stack_df, use_container_width=True, hide_index=True)
