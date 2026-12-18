# Birth & Death Rate Analytics Dashboard

An interactive, dark-themed demographic analytics dashboard built with **Python**, **Streamlit**, **Pandas**, **NumPy**, and **Plotly** to explore global and country-level birth rates, death rates, fertility, life expectancy, median age, and population dynamics from **2000 to 2023**.

---

## Project Objective

This academic Data Analytics project analyzes historical demographic indicators across countries/areas over time using descriptive statistics, weighted global aggregations, interactive visualizations, and country comparisons. It focuses strictly on verified historical statistics and data interpretation without machine learning or predictive forecasting models.

---

## Features & Dashboard Pages

1. **Overview Dashboard (`1_Overview.py`)**
   - Global & country-filtered KPI cards: Birth Rate, Death Rate, Total Population, Fertility Rate (with period-over-period comparisons).
   - Interactive filters: Year range (`2000–2023`), Country/Area multi-select, and Reset Filters button.
   - Global Birth & Death Rate trend line chart, grouped Birth vs Death comparison bar chart, Top 5 Countries by Birth Rate, Top 5 Countries by Death Rate, dynamic Key Demographic Insights, and an interactive ISO3 World Choropleth Map (switchable between Birth Rate and Death Rate).

2. **Country Analysis (`2_Country_Analysis.py`)**
   - Country selector, year range slider, and comparison indicator selector.
   - 6 Country KPI cards: Population, Birth Rate, Death Rate, Fertility Rate, Life Expectancy, Median Age.
   - 6 dedicated country charts plus a Multi-Country Comparison section with interactive overlay trends and a comparison summary table.

3. **Trends & Statistics (`3_Trends_Statistics.py`)**
   - 9-indicator selector (Birth Rate, Death Rate, Population, Births, Deaths, Fertility Rate, Life Expectancy, Median Age, Net Migration).
   - 5 Statistical Summary Cards: Mean, Median, Minimum, Maximum, Standard Deviation.
   - Historical trend, birth vs death comparison, year-over-year percentage change, top-10 ranking, distribution histogram, yearly box plot, and a Pearson Correlation Matrix heatmap + scatter inspector (with clear correlation-vs-causation guidance).

4. **Demographics (`4_Demographics.py`)**
   - Country rankings and scatter relationships across Fertility Rate, Median Age, Life Expectancy, Birth Rate, and Death Rate.
   - Explicitly avoids fabricated age/sex population pyramids because age-group and sex breakdowns are not present in the dataset.

5. **Population Analysis (`5_Population_Analysis.py`)**
   - 5 KPI cards: Total Population, Cumulative Births, Cumulative Deaths, Natural Population Change, Net Migration.
   - 6 charts covering population trends, multi-country comparison, population ranking, births vs deaths, diverging natural change, and diverging net migration.
   - Clearly distinguishes **Natural Population Change** (`Births - Deaths`) from **Total Population Growth** (which also includes net migration and inter-period accounting).

6. **Data Explorer (`6_Data_Explorer.py`)**
   - Search by country or ISO3 code, filter by year(s), customize visible columns, sort ascending/descending, inspect missing-value & data-type diagnostics, and export filtered views directly as **CSV** or **Excel (`.xlsx`)**.

7. **About & Methodology (`7_About_Methodology.py`)**
   - Dynamic dataset validation summary, demographic formulas, aggregation rules, dataset limitations, and technology stack overview.

---

## Dataset Information

- **Raw Input**: `data/population-indicators.csv` and `data/birth_rate_project_under_10000.csv` (CSV-formatted text loaded via `pd.read_csv()`, kept unmodified; enriched historical dataset written to `data/processed_data.csv`).
- **Raw Size**: 8,058 rows × 14 columns covering years 1990–2023 (`loc_type == "Country/Area"`, `period == "estimate"`, accessible via the sidebar full-history toggle).
- **Historical Analysis Subset**: Filtered to `loc_type == "Country/Area"`, `2000 <= year <= 2023`, and `period == "estimate"`:
  - **5,688** country-year records
  - **237** unique countries/areas (237 valid ISO3 codes)
  - **24** years (2000–2023)
  - **0** missing values and **0** duplicate `(loc_id, year)` records

---

## Methodology & Rate Formulas

- **Country-Year Birth Rate**:
  `birth_rate = (births / population) * 1000` (births per 1,000 people)
- **Country-Year Death Rate**:
  `death_rate = (deaths / population) * 1000` (deaths per 1,000 people)
- **Global / Combined Rates (Population-Weighted)**:
  `combined_birth_rate = (sum(births) / sum(population)) * 1000`
  `combined_death_rate = (sum(deaths) / sum(population)) * 1000`
  *(Never calculated as a simple unweighted average of country rates.)*
- **Natural Population Change**:
  `natural_change = births - deaths`

Zero, negative, or missing population values are safely guarded to return `NaN` rather than failing on division by zero.

---

## Folder Structure

```text
birth_death_dashboard/
├── .streamlit/
│   └── config.toml
├── assets/
│   └── style.css
├── data/
│   ├── birth_rate_project_under_10000.csv
│   ├── population-indicators.csv
│   └── processed_data.csv
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Country_Analysis.py
│   ├── 3_Trends_Statistics.py
│   ├── 4_Demographics.py
│   ├── 5_Population_Analysis.py
│   ├── 6_Data_Explorer.py
│   └── 7_About_Methodology.py
├── tests/
│   ├── test_calculations.py
│   ├── test_data.py
│   └── test_pages.py
├── utils/
│   ├── calculations.py
│   ├── charts.py
│   ├── constants.py
│   ├── data_cleaning.py
│   ├── data_loader.py
│   ├── filters.py
│   ├── insights.py
│   ├── statistics.py
│   └── ui.py
├── .gitignore
├── app.py
├── plan.md
├── README.md
└── requirements.txt
```

---

## Installation & Running Locally

1. **Navigate to the project directory**:
   ```bash
   cd birth_death_dashboard
   ```

2. **Create and activate a virtual environment (recommended)**:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the automated tests**:
   ```bash
   pytest -v
   ```

5. **Launch the Streamlit dashboard**:
   ```bash
   streamlit run app.py
   ```

---

## Known Limitations

- **No Age or Sex Breakdown**: The dataset does not include age-group or male/female population counts, so age-sex population pyramids cannot be plotted from this file alone.
- **No Unverified Regional Groups**: Region/continent comparisons are intentionally omitted unless a verified country-to-region mapping file is provided.
- **Descriptive Analytics Only**: Statistics, rankings, and correlations summarize historical estimates and do not imply causation or forecast future demographic outcomes.
