# Birth Rate and Death Rate Analysis Dashboard
## Part-by-Part Execution Plan

## Technology
- Python
- Streamlit — dashboard and navigation
- Pandas and NumPy — data loading and calculations
- Plotly — interactive charts

Install dependencies:
```bash
pip install -r requirements.txt
```

## Dataset Notes
- Input files supported in `data/`: `population-indicators.csv` and `birth_rate_project_under_10000.csv` (the uploaded `.csv.xls` file contains CSV-formatted text loaded via `pd.read_csv()`).
- Raw profile: 8,058 records, 14 columns, 237 countries/areas, years 1990–2023.
- Default historical focus: `loc_type == "Country/Area"`, `2000 <= year <= 2023`, `period == "estimate"` (5,688 records, 237 countries/areas, 24 years), with optional toggle for full 1990–2023 coverage.
- Derived fields (calculated only when `population > 0`):
  - `birth_rate` / `birth_rate_per_1000 = (births / population) * 1000`
  - `death_rate` / `death_rate_per_1000 = (deaths / population) * 1000`
  - `natural_change = births - deaths` (excludes migration)
  - `natural_growth_rate_per_1000 = birth_rate_per_1000 - death_rate_per_1000`

---

## Execution Phases

1. **Part 1 — Project Setup and Data Preparation**: Load CSV safely, validate schema and numeric fields, guard against zero/non-positive population, compute death rate / natural change / natural growth rate, inspect duplicates, and cache processed data (`app.py`, `utils/data_loader.py`, `utils/data_cleaning.py`, `utils/calculations.py`).
2. **Part 2 — Overview Dashboard and Country Analysis**: Dark navy sidebar navigation, Overview KPI cards (`Total Population`, `Total Births`, `Total Deaths`, `Birth Rate`, `Death Rate`, `Natural Growth Rate`, `Fertility Rate`), global & country comparison charts, ISO3 choropleth maps, and Country Analysis deep dive (`pages/1_Overview.py`, `pages/2_Country_Analysis.py`, `utils/charts.py`, `assets/style.css`).
3. **Part 3 — Trends, Statistics and Demographics**: Descriptive statistics (`mean`, `median`, `min`, `max`, `std`), distributions, YoY changes, Pearson correlations, and demographic indicator analysis strictly using available columns (`pages/3_Trends_Statistics.py`, `pages/4_Demographics.py`, `pages/5_Population_Analysis.py`).
4. **Part 4 — Integration, Styling, Testing and Delivery**: Data Explorer with CSV/Excel downloads (`pages/6_Data_Explorer.py`), About & Methodology (`pages/7_About_Methodology.py`), automated unit & `AppTest` verification (`tests/`), and documentation (`README.md`).
