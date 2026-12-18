"""Reusable Plotly chart builders with a unified dark navy analytics theme."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.constants import (
    BG_CARD,
    BG_MAIN,
    COLOR_ACCENT_AMBER,
    COLOR_ACCENT_CYAN,
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
    INDICATOR_META,
    TEXT_MAIN,
    TEXT_SECONDARY,
)

CHART_PALETTE = [
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_POPULATION,
    COLOR_FERTILITY,
    COLOR_ACCENT_AMBER,
    COLOR_ACCENT_CYAN,
    "#FB7185",
    "#34D399",
    "#60A5FA",
    "#C084FC",
]


def apply_dark_layout(
    fig: go.Figure,
    title: str = "",
    height: int = 380,
    x_title: str = "",
    y_title: str = "",
    show_legend: bool = True,
) -> go.Figure:
    """Apply consistent dark navy styling, typography, gridlines, and hover formatting."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=15, color=TEXT_MAIN, family="Inter, Segoe UI, sans-serif"),
            x=0.01,
            xanchor="left",
            pad=dict(b=10),
        )
        if title
        else None,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_SECONDARY, family="Inter, Segoe UI, sans-serif", size=12),
        margin=dict(l=16, r=16, t=48 if title else 24, b=24),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT_SECONDARY, size=11),
        ),
        hoverlabel=dict(
            bgcolor=BG_CARD,
            bordercolor="rgba(148, 163, 184, 0.35)",
            font=dict(color=TEXT_MAIN, size=12),
        ),
        xaxis=dict(
            title=x_title or None,
            gridcolor="rgba(148, 163, 184, 0.12)",
            zerolinecolor="rgba(148, 163, 184, 0.2)",
            tickfont=dict(color=TEXT_SECONDARY),
            title_font=dict(color=TEXT_SECONDARY, size=12),
        ),
        yaxis=dict(
            title=y_title or None,
            gridcolor="rgba(148, 163, 184, 0.12)",
            zerolinecolor="rgba(148, 163, 184, 0.2)",
            tickfont=dict(color=TEXT_SECONDARY),
            title_font=dict(color=TEXT_SECONDARY, size=12),
        ),
    )
    return fig


def empty_figure(message: str = "No data matches the selected filters.", height: int = 340) -> go.Figure:
    """Create a clean themed empty-state figure."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(color=TEXT_SECONDARY, size=14),
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return apply_dark_layout(fig, height=height, show_legend=False)


def build_birth_death_trend_chart(
    yearly_df: pd.DataFrame,
    title: str = "Global Birth & Death Rate Trends",
) -> go.Figure:
    """Line chart showing birth rate (blue) and death rate (pink) over time."""
    if yearly_df.empty:
        return empty_figure()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=yearly_df["year"],
            y=yearly_df["birth_rate"],
            mode="lines+markers",
            name="Birth Rate",
            line=dict(color=COLOR_BIRTH, width=3),
            marker=dict(size=6, color=COLOR_BIRTH),
            hovertemplate="Year %{x}<br>Birth Rate: <b>%{y:.2f}</b> per 1,000<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=yearly_df["year"],
            y=yearly_df["death_rate"],
            mode="lines+markers",
            name="Death Rate",
            line=dict(color=COLOR_DEATH, width=3),
            marker=dict(size=6, color=COLOR_DEATH),
            hovertemplate="Year %{x}<br>Death Rate: <b>%{y:.2f}</b> per 1,000<extra></extra>",
        )
    )
    fig.update_layout(hovermode="x unified")
    return apply_dark_layout(
        fig,
        title=title,
        height=390,
        x_title="Year",
        y_title="Rate per 1,000 people",
    )


def build_birth_vs_death_grouped_bar(
    yearly_df: pd.DataFrame,
    country_df: pd.DataFrame | None = None,
    selected_countries: list[str] | None = None,
    title: str = "Birth Rate vs Death Rate",
) -> go.Figure:
    """Grouped bar chart comparing birth and death rates by selected countries or global view by year."""
    if selected_countries and country_df is not None and not country_df.empty:
        sub = country_df[country_df["location"].isin(selected_countries)].copy()
        if sub.empty:
            return empty_figure()
        sub = sub.sort_values("birth_rate", ascending=False).head(12)
        x_vals = sub["location"]
        x_label = "Country"
        b_vals = sub["birth_rate"]
        d_vals = sub["death_rate"]
    else:
        if yearly_df.empty:
            return empty_figure()
        x_vals = yearly_df["year"].astype(str)
        x_label = "Year"
        b_vals = yearly_df["birth_rate"]
        d_vals = yearly_df["death_rate"]

    fig = go.Figure(
        data=[
            go.Bar(
                name="Birth Rate",
                x=x_vals,
                y=b_vals,
                marker_color=COLOR_BIRTH,
                hovertemplate="%{x}<br>Birth Rate: <b>%{y:.2f}</b> per 1,000<extra></extra>",
            ),
            go.Bar(
                name="Death Rate",
                x=x_vals,
                y=d_vals,
                marker_color=COLOR_DEATH,
                hovertemplate="%{x}<br>Death Rate: <b>%{y:.2f}</b> per 1,000<extra></extra>",
            ),
        ]
    )
    fig.update_layout(barmode="group")
    return apply_dark_layout(
        fig,
        title=title,
        height=390,
        x_title=x_label,
        y_title="Rate per 1,000 people",
    )


def build_horizontal_ranking_chart(
    ranking_df: pd.DataFrame,
    indicator: str,
    title: str,
    color: str | None = None,
    height: int = 340,
) -> go.Figure:
    """Horizontal bar chart for country rankings."""
    if ranking_df.empty:
        return empty_figure(height=height)

    meta = INDICATOR_META.get(indicator, {})
    bar_color = color or meta.get("color", COLOR_BIRTH)
    unit = meta.get("unit", "")
    col = "latest_population" if indicator == "population" and "latest_population" in ranking_df.columns and "population" not in ranking_df.columns else indicator

    plot_df = ranking_df.sort_values(col, ascending=True).copy()
    is_count = indicator in {"population", "births", "deaths", "net_migration", "natural_change"}
    text_vals = (
        [f"{v:,.0f}" for v in plot_df[col]]
        if is_count
        else [f"{v:.2f}" for v in plot_df[col]]
    )

    fig = go.Figure(
        go.Bar(
            x=plot_df[col],
            y=plot_df["location"],
            orientation="h",
            marker=dict(color=bar_color, opacity=0.9),
            text=text_vals,
            textposition="outside",
            textfont=dict(color=TEXT_MAIN, size=11),
            cliponaxis=False,
            hovertemplate=f"%{{y}}<br>{meta.get('label', indicator)}: <b>%{{x:,.2f}}</b> {unit}<extra></extra>"
            if not is_count
            else f"%{{y}}<br>{meta.get('label', indicator)}: <b>%{{x:,.0f}}</b> {unit}<extra></extra>",
        )
    )
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title=meta.get("label", indicator),
        y_title="",
        show_legend=False,
    )


def build_world_choropleth(
    country_df: pd.DataFrame,
    indicator: str = "birth_rate",
    title: str = "Global Demographic Choropleth Map",
) -> go.Figure:
    """ISO3 choropleth map switching cleanly between birth_rate and death_rate."""
    if country_df.empty:
        return empty_figure(height=450)

    valid = country_df[country_df["iso3"].str.match(r"^[A-Z]{3}$", na=False)].dropna(subset=[indicator]).copy()
    if valid.empty:
        return empty_figure("No valid ISO3 records available to render map.", height=450)

    meta = INDICATOR_META.get(indicator, {"label": indicator, "unit": ""})
    color_scale = (
        [[0.0, "#102347"], [0.5, "#2563EB"], [1.0, "#60A5FA"]]
        if indicator == "birth_rate"
        else [[0.0, "#1E1B3A"], [0.5, "#BE185D"], [1.0, "#FB7185"]]
    )

    fig = px.choropleth(
        valid,
        locations="iso3",
        color=indicator,
        hover_name="location",
        hover_data={
            "iso3": True,
            "birth_rate": ":.2f",
            "death_rate": ":.2f",
            "latest_population": ":,.0f",
        },
        color_continuous_scale=color_scale,
        labels={
            indicator: f"{meta['label']} ({meta.get('short_unit', '')})",
            "birth_rate": "Birth Rate (/1,000)",
            "death_rate": "Death Rate (/1,000)",
            "latest_population": "Latest Population",
            "iso3": "ISO3",
        },
    )
    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="rgba(148, 163, 184, 0.25)",
        showland=True,
        landcolor="#121D36",
        showocean=True,
        oceancolor=BG_MAIN,
        bgcolor="rgba(0,0,0,0)",
        projection_type="natural earth",
    )
    fig.update_layout(
        coloraxis_colorbar=dict(
            title=dict(text=meta.get("short_unit", ""), font=dict(color=TEXT_SECONDARY, size=11)),
            tickfont=dict(color=TEXT_SECONDARY, size=11),
            thickness=12,
            len=0.72,
        )
    )
    return apply_dark_layout(fig, title=title, height=450, show_legend=False)


def build_single_series_line_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color: str = COLOR_BIRTH,
    y_title: str = "",
    height: int = 330,
    fill_area: bool = False,
) -> go.Figure:
    """Line (or area) chart for single series over time."""
    if df.empty or y_col not in df.columns or df[y_col].dropna().empty:
        return empty_figure(height=height)

    is_count = y_col in {"population", "births", "deaths", "net_migration", "natural_change"}
    fmt = ",.0f" if is_count else ".2f"
    fig = go.Figure(
        go.Scatter(
            x=df[x_col],
            y=df[y_col],
            mode="lines+markers",
            line=dict(color=color, width=2.8),
            marker=dict(size=5, color=color),
            fill="tozeroy" if fill_area else None,
            fillcolor="rgba(59, 155, 255, 0.12)" if fill_area and color == COLOR_BIRTH else (
                "rgba(37, 198, 160, 0.12)" if fill_area and color == COLOR_POPULATION else None
            ),
            hovertemplate=f"Year %{{x}}<br>{y_title or y_col}: <b>%{{y:{fmt}}}</b><extra></extra>",
        )
    )
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title="Year",
        y_title=y_title,
        show_legend=False,
    )


def build_births_vs_deaths_chart(
    df: pd.DataFrame,
    x_col: str = "year",
    title: str = "Births vs Deaths",
    height: int = 340,
) -> go.Figure:
    """Grouped bar chart comparing absolute births and deaths."""
    if df.empty:
        return empty_figure(height=height)

    fig = go.Figure(
        data=[
            go.Bar(
                name="Births",
                x=df[x_col],
                y=df["births"],
                marker_color=COLOR_BIRTH,
                hovertemplate="%{x}<br>Births: <b>%{y:,.0f}</b><extra></extra>",
            ),
            go.Bar(
                name="Deaths",
                x=df[x_col],
                y=df["deaths"],
                marker_color=COLOR_DEATH,
                hovertemplate="%{x}<br>Deaths: <b>%{y:,.0f}</b><extra></extra>",
            ),
        ]
    )
    fig.update_layout(barmode="group")
    return apply_dark_layout(fig, title=title, height=height, x_title=x_col.title(), y_title="People")


def build_multi_country_line_chart(
    df: pd.DataFrame,
    indicator: str,
    title: str,
    height: int = 380,
) -> go.Figure:
    """Multi-line chart comparing an indicator across multiple countries over time."""
    if df.empty or indicator not in df.columns or df[indicator].dropna().empty:
        return empty_figure(height=height)

    meta = INDICATOR_META.get(indicator, {"label": indicator, "unit": ""})
    fig = px.line(
        df.sort_values(["location", "year"]),
        x="year",
        y=indicator,
        color="location",
        markers=True,
        color_discrete_sequence=CHART_PALETTE,
        labels={"year": "Year", indicator: meta.get("label", indicator), "location": "Country"},
    )
    fig.update_traces(line=dict(width=2.4), marker=dict(size=5))
    fig.update_layout(hovermode="x unified")
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title="Year",
        y_title=meta.get("unit", meta.get("label", indicator)),
    )


def build_yoy_change_chart(
    yearly_df: pd.DataFrame,
    value_col: str,
    title: str,
    height: int = 350,
) -> go.Figure:
    """Bar chart showing year-over-year percentage change with positive/negative coloring."""
    if yearly_df.empty or value_col not in yearly_df.columns:
        return empty_figure(height=height)

    plot_df = yearly_df.dropna(subset=[value_col]).copy()
    if plot_df.empty:
        return empty_figure("At least 2 years are required to compute year-over-year % change.", height=height)

    colors = [COLOR_POPULATION if v >= 0 else COLOR_DEATH for v in plot_df[value_col]]
    fig = go.Figure(
        go.Bar(
            x=plot_df["year"],
            y=plot_df[value_col],
            marker_color=colors,
            hovertemplate="Year %{x}<br>YoY Change: <b>%{y:+.2f}%</b><extra></extra>",
        )
    )
    fig.add_hline(y=0, line_color="rgba(148, 163, 184, 0.45)", line_width=1)
    return apply_dark_layout(fig, title=title, height=height, x_title="Year", y_title="YoY Change (%)", show_legend=False)


def build_histogram_chart(
    df: pd.DataFrame,
    indicator: str,
    title: str,
    height: int = 350,
) -> go.Figure:
    """Distribution histogram for any selected demographic indicator."""
    if df.empty or indicator not in df.columns or df[indicator].dropna().empty:
        return empty_figure(height=height)

    meta = INDICATOR_META.get(indicator, {"label": indicator, "color": COLOR_BIRTH})
    fig = px.histogram(
        df.dropna(subset=[indicator]),
        x=indicator,
        nbins=30,
        color_discrete_sequence=[meta.get("color", COLOR_BIRTH)],
        labels={indicator: f"{meta.get('label', indicator)} ({meta.get('short_unit', '')})"},
    )
    fig.update_traces(marker_line_color=BG_MAIN, marker_line_width=1, opacity=0.88)
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title=f"{meta.get('label', indicator)} ({meta.get('unit', '')})",
        y_title="Observations",
        show_legend=False,
    )


def build_box_plot_chart(
    df: pd.DataFrame,
    indicator: str,
    title: str,
    group_by_year: bool = True,
    height: int = 350,
) -> go.Figure:
    """Box plot displaying spread, median, and outliers across years or overall."""
    if df.empty or indicator not in df.columns or df[indicator].dropna().empty:
        return empty_figure(height=height)

    meta = INDICATOR_META.get(indicator, {"label": indicator, "color": COLOR_BIRTH})
    clean = df.dropna(subset=[indicator]).copy()
    if group_by_year and clean["year"].nunique() <= 24:
        fig = px.box(
            clean,
            x="year",
            y=indicator,
            color_discrete_sequence=[meta.get("color", COLOR_BIRTH)],
            points="outliers",
        )
        x_label = "Year"
    else:
        fig = px.box(
            clean,
            y=indicator,
            color_discrete_sequence=[meta.get("color", COLOR_BIRTH)],
            points="outliers",
        )
        x_label = ""
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title=x_label,
        y_title=f"{meta.get('label', indicator)}",
        show_legend=False,
    )


def build_correlation_heatmap(corr_matrix: pd.DataFrame, title: str = "Correlation Matrix (Pearson r)") -> go.Figure:
    """Heatmap of Pearson correlation coefficients across numeric indicators."""
    if corr_matrix.empty:
        return empty_figure(height=420)

    labels = [INDICATOR_META.get(c, {}).get("label", c) for c in corr_matrix.columns]
    z_vals = np.round(corr_matrix.values, 2)

    fig = go.Figure(
        data=go.Heatmap(
            z=z_vals,
            x=labels,
            y=labels,
            zmin=-1,
            zmax=1,
            colorscale=[
                [0.0, "#F05273"],
                [0.5, "#17233D"],
                [1.0, "#3B9BFF"],
            ],
            text=z_vals,
            texttemplate="%{text:.2f}",
            textfont=dict(size=11, color=TEXT_MAIN),
            hovertemplate="%{y} vs %{x}<br>Pearson r: <b>%{z:.3f}</b><extra></extra>",
        )
    )
    return apply_dark_layout(fig, title=title, height=440, show_legend=False)


def build_scatter_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color_col: str | None = None,
    size_col: str | None = None,
    height: int = 390,
) -> go.Figure:
    """Interactive scatter plot exploring relationships between two indicators."""
    required = [x_col, y_col]
    if df.empty or any(c not in df.columns for c in required):
        return empty_figure(height=height)

    valid = df.dropna(subset=required).copy()
    if valid.empty:
        return empty_figure(height=height)

    x_meta = INDICATOR_META.get(x_col, {"label": x_col, "unit": ""})
    y_meta = INDICATOR_META.get(y_col, {"label": y_col, "unit": ""})

    kwargs = dict(
        x=x_col,
        y=y_col,
        hover_name="location",
        hover_data={
            x_col: ":.2f",
            y_col: ":.2f",
        },
        labels={
            x_col: f"{x_meta.get('label', x_col)} ({x_meta.get('short_unit', '')})",
            y_col: f"{y_meta.get('label', y_col)} ({y_meta.get('short_unit', '')})",
        },
        opacity=0.82,
    )
    if size_col and size_col in valid.columns and valid[size_col].notna().any():
        valid = valid[valid[size_col] > 0].copy()
        kwargs["size"] = size_col
        kwargs["size_max"] = 36

    if color_col and color_col in valid.columns:
        kwargs["color"] = color_col
        kwargs["color_continuous_scale"] = [[0.0, COLOR_DEATH], [0.5, COLOR_FERTILITY], [1.0, COLOR_POPULATION]]
    else:
        kwargs["color_discrete_sequence"] = [COLOR_BIRTH]

    fig = px.scatter(valid, **kwargs)
    return apply_dark_layout(
        fig,
        title=title,
        height=height,
        x_title=f"{x_meta.get('label', x_col)} ({x_meta.get('unit', '')})",
        y_title=f"{y_meta.get('label', y_col)} ({y_meta.get('unit', '')})",
        show_legend=False,
    )


def build_diverging_bar_chart(
    country_df: pd.DataFrame,
    value_col: str,
    title: str,
    x_title: str = "People",
    height: int = 380,
) -> go.Figure:
    """Horizontal diverging bar chart for net natural change or net migration."""
    if country_df.empty or value_col not in country_df.columns:
        return empty_figure(height=height)

    valid = country_df.dropna(subset=[value_col]).copy()
    if valid.empty:
        return empty_figure(height=height)

    plot_df = valid.sort_values(value_col, ascending=True)
    colors = [COLOR_POPULATION if v >= 0 else COLOR_DEATH for v in plot_df[value_col]]
    fig = go.Figure(
        go.Bar(
            x=plot_df[value_col],
            y=plot_df["location"],
            orientation="h",
            marker_color=colors,
            hovertemplate="%{y}<br>Value: <b>%{x:+,.0f}</b><extra></extra>",
        )
    )
    fig.add_vline(x=0, line_color="rgba(148, 163, 184, 0.45)", line_width=1)
    return apply_dark_layout(fig, title=title, height=height, x_title=x_title, y_title="", show_legend=False)
