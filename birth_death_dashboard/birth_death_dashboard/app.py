"""Entrypoint for the Birth & Death Rate Analytics Dashboard."""

from __future__ import annotations

import streamlit as st

from utils.data_loader import get_active_dashboard_data
from utils.ui import inject_custom_css, render_sidebar_info

st.set_page_config(
    page_title="Birth & Death Rate Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

with st.sidebar:
    st.toggle(
        "Include 1990–1999 History (8,058 rows)",
        key="include_1990s",
        value=False,
        help="Default keeps 2000–2023 historical focus (5,688 rows). Enable to view all 1990–2023 records.",
    )

_, validation_report = get_active_dashboard_data()
render_sidebar_info(validation_report)

pages = [
    st.Page("pages/1_Overview.py", title="Overview Dashboard", icon=":material/dashboard:", default=True),
    st.Page("pages/2_Country_Analysis.py", title="Country Analysis", icon=":material/public:"),
    st.Page("pages/3_Trends_Statistics.py", title="Trends & Statistics", icon=":material/analytics:"),
    st.Page("pages/4_Demographics.py", title="Demographics", icon=":material/groups:"),
    st.Page("pages/5_Population_Analysis.py", title="Population Analysis", icon=":material/trending_up:"),
    st.Page("pages/6_Data_Explorer.py", title="Data Explorer", icon=":material/table_view:"),
    st.Page("pages/7_About_Methodology.py", title="About & Methodology", icon=":material/menu_book:"),
]

navigation = st.navigation(pages)
navigation.run()
