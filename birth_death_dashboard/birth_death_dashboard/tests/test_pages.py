"""End-to-end Streamlit AppTest smoke and interactivity tests across all 7 pages."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = PROJECT_ROOT / "pages"


@pytest.mark.parametrize(
    "page_name",
    [
        "1_Overview.py",
        "2_Country_Analysis.py",
        "3_Trends_Statistics.py",
        "4_Demographics.py",
        "5_Population_Analysis.py",
        "6_Data_Explorer.py",
        "7_About_Methodology.py",
    ],
)
def test_page_renders_without_exceptions(page_name: str) -> None:
    page_path = PAGES_DIR / page_name
    at = AppTest.from_file(str(page_path), default_timeout=25)
    at.run()
    assert not at.exception, f"{page_name} raised exceptions: {[e.value for e in at.exception]}"


def test_overview_filter_and_reset_interactivity() -> None:
    at = AppTest.from_file(str(PAGES_DIR / "1_Overview.py"), default_timeout=25)
    at.run()
    assert not at.exception

    # Narrow year range and pick specific countries
    at.slider[0].set_value((2015, 2020)).run()
    assert not at.exception
    at.multiselect[0].select("India").select("Japan").run()
    assert not at.exception

    # Switch world map radio to Death Rate
    at.radio[0].set_value("Death Rate").run()
    assert not at.exception

    # Trigger Reset Filters button
    at.button[0].click().run()
    assert not at.exception
    assert at.slider[0].value == (2000, 2023)
    assert at.multiselect[0].value == []
