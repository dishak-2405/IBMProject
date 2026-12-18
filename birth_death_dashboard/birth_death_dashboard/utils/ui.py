"""Shared UI rendering components: CSS injection, sidebar chrome, KPI & insight cards."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import streamlit as st

from utils.constants import (
    COLOR_ACCENT_AMBER,
    COLOR_BIRTH,
    COLOR_DEATH,
    COLOR_FERTILITY,
    COLOR_POPULATION,
    TEXT_SECONDARY,
)

STYLE_CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "style.css"


def inject_custom_css() -> None:
    """Load and inject custom dark navy theme CSS once per page render."""
    if STYLE_CSS_PATH.exists():
        css = STYLE_CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_sidebar_info(validation_report: dict[str, Any] | None = None) -> None:
    """Render branded sidebar header and dataset coverage summary."""
    with st.sidebar:
        year_span = (
            f"{validation_report.get('filtered_year_min', 2000)}–{validation_report.get('filtered_year_max', 2023)}"
            if validation_report
            else "2000–2023"
        )
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">Demographic Analytics</div>
                <div class="sidebar-brand-sub">Birth, Death & Population Indicators ({year_span})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if validation_report:
            st.markdown(
                f"""
                <div class="sidebar-meta-box">
                    <strong>Verified Scope</strong><br/>
                    Countries/Areas: <strong>{validation_report.get('unique_countries', 0):,}</strong><br/>
                    Years: <strong>{validation_report.get('filtered_year_min', '')}–{validation_report.get('filtered_year_max', '')}</strong>
                    ({validation_report.get('unique_years', 0)} yrs)<br/>
                    Records: <strong>{validation_report.get('filtered_rows', 0):,}</strong><br/>
                    Period Type: <strong>Historical Estimates</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_page_header(title: str, subtitle: str, badge_text: str | None = None) -> None:
    """Render a unified dashboard header across all pages."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    badge_html = (
        f'<div class="dashboard-badge">{html.escape(badge_text)}</div>'
        if badge_text
        else ""
    )
    st.markdown(
        f"""
        <div class="dashboard-header">
            <div>
                <h1 class="dashboard-title">{safe_title}</h1>
                <p class="dashboard-subtitle">{safe_sub}</p>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    unit: str,
    accent_color: str = COLOR_BIRTH,
    delta_text: str | None = None,
    delta_tone: str = "neutral",
) -> None:
    """Render a custom dark navy KPI card with colored accent bar and optional delta pill."""
    delta_html = ""
    if delta_text:
        tone_cls = delta_tone if delta_tone in {"positive", "negative", "neutral"} else "neutral"
        delta_html = f'<span class="kpi-delta {tone_cls}">{html.escape(delta_text)}</span>'

    st.markdown(
        f"""
        <div class="kpi-card" style="--kpi-accent: {accent_color};">
            <div class="kpi-header">
                <span class="kpi-label">{html.escape(label)}</span>
                <span class="kpi-dot" style="background-color: {accent_color}; box-shadow: 0 0 8px {accent_color};"></span>
            </div>
            <div class="kpi-value">{html.escape(value)}</div>
            <div class="kpi-footer">
                <span class="kpi-unit">{html.escape(unit)}</span>
                {delta_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_mini_card(label: str, value: str, accent_color: str = COLOR_BIRTH) -> None:
    """Render a compact statistical summary card (mean, median, min, max, std)."""
    st.markdown(
        f"""
        <div class="stat-mini-card" style="border-left: 3px solid {accent_color};">
            <div class="stat-mini-label">{html.escape(label)}</div>
            <div class="stat-mini-val">{html.escape(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_card(category: str, title: str, detail: str, tone: str = "birth") -> None:
    """Render a data-driven insight card."""
    tone_colors = {
        "birth": COLOR_BIRTH,
        "death": COLOR_DEATH,
        "population": COLOR_POPULATION,
        "fertility": COLOR_FERTILITY,
        "warning": COLOR_ACCENT_AMBER,
        "neutral": TEXT_SECONDARY,
    }
    accent = tone_colors.get(tone, COLOR_BIRTH)
    st.markdown(
        f"""
        <div class="insight-card" style="--insight-accent: {accent};">
            <div class="insight-cat">{html.escape(category)}</div>
            <div class="insight-title">{html.escape(title)}</div>
            <div class="insight-detail">{html.escape(detail)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
