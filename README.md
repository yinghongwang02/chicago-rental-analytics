# Chicago Rental Market Analytics

## Project Overview

This project explores the Chicago rental housing market
through an end-to-end data pipeline and an interactive
analytics dashboard.

The project integrates rental listing data from an external
API, cloud data warehousing, SQL-based data transformations,
automated data quality testing, and interactive visualization.

The goal is to better understand rental affordability,
property characteristics, and geographic variation across
Chicago.

### Research Questions

- Which ZIP codes have the highest and lowest rental prices?
- How do rental prices vary by bedroom count and property type?
- Which areas offer better value based on rent per square foot?
- Are there noticeable geographic patterns in rental prices
  across Chicago?

**Snapshot note:** The original analysis and demonstration video use the December 3, 2026 snapshot (10,437 listings). A subsequent Airflow refresh on December 7, 2026 produced 10,686 listings. Original analytical results are preserved below; the refresh is documented separately.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | API data extraction and data loading |
| RentCast API | Rental listing data source |
| Snowflake | Cloud data storage and SQL analytics |
| dbt | Data transformation, testing, and documentation |
| Streamlit | Interactive analytics dashboard |
| Plotly | Interactive charts and geographic visualization |
| Git and GitHub | Version control and project documentation |
| Apache Airflow | Pipeline orchestration and scheduled refresh configuration |
| Astro CLI and Docker | Local Airflow runtime |

## Data Pipeline

```text
RentCast API
     |
     v
Python Data Extraction
     |
     v
Snowflake Raw Data Storage
     |
     v
dbt Data Transformation
     |
     v
dbt Testing and Documentation
     |
     v
Streamlit Interactive Dashboard
```

The pipeline separates data extraction, raw data storage,
data transformation, data quality validation, and
visualization into different layers. Airflow orchestrates extraction, loading, and dbt build; Streamlit reads the resulting Snowflake tables independently.

## Data Extraction

Rental listing data was collected from the RentCast
Long-Term Rental Listings API using Python.

- Location: Chicago, Illinois
- Listing status: Active
- Extraction date: December 3, 2026 (Central Time)
- Total records: 10,437
- Unique listing IDs: 10,437
- ZIP codes covered: 73
- API requests for full extraction: 21
- Duplicate listing IDs: 0

The dataset represents a snapshot of active rental listings
rather than a historical rental transaction dataset.

## Initial Data Quality Findings

- All listings have rental prices, ZIP codes,
  property types, and geographic coordinates.
- Approximately 21.72% of listings are missing
  square footage.
- Approximately 78.28% of listings have positive
  rent and square footage values before outlier checks.
- Some extreme values were identified in square
  footage and bathroom counts.

Data cleaning and outlier handling are performed
in the dbt transformation layer while preserving
the original records in Snowflake.

## Snowflake Raw Data Storage

The rental listing snapshot is loaded into Snowflake
using the Snowflake Python Connector.

- Database: `DBT_DB`
- Schema: `CHICAGO_RENTAL`
- Raw table: `RAW_RENTAL_LISTINGS`

The raw table uses Snowflake's VARIANT data type
to preserve the original JSON records, including
nested fields.

### Raw Table Structure

| Column | Data Type | Description |
|---|---|---|
| RAW_ID | NUMBER | Snowflake-generated record identifier |
| RAW_DATA | VARIANT | Original rental listing JSON |
| EXTRACTED_AT | TIMESTAMP_TZ | API data extraction timestamp |
| LOADED_AT | TIMESTAMP_LTZ | Snowflake data loading timestamp |

The loading process uses a temporary table,
batch uploads, JSON validation, and transactional
snapshot replacement.

Data cleaning and transformations are performed
in the dbt layer rather than during extraction
or raw data loading.

### Snowflake Loading and Validation Results

- Total records loaded: 10,437
- Unique listing IDs: 10,437
- Missing listing IDs: 0
- Invalid JSON records: 0
- ZIP codes covered: 73
- Average monthly rent: $2,488.69
- Median monthly rent: $2,260
- Batch upload chunks: 3

All six core validation metrics matched the local
JSON snapshot, confirming successful data loading
and consistency of key metrics.

### Data Cleaning Decisions

Exploratory data analysis identified several potentially
unreliable values in the raw rental listing dataset:

- 11 listings with square footage below 100 sqft.
- 2 listings with square footage above 10,000 sqft.
- 3 listings with more than 10 bathrooms.
- 1 listing with monthly rent below $500.
- 30 listings with monthly rent above $10,000.

Square footage outside the range of 100–10,000 sqft
and bathroom counts outside the range of 0–10 are
treated as NULL for analytical purposes.

Instead of removing entire listings, the pipeline
retains valid rental prices and other available
attributes. This preserves geographic rental market
coverage while reducing the impact of unreliable
values on rent-per-square-foot calculations.

All positive rental prices are retained because
unusually high or low prices may represent genuine
market observations.

These cleaning thresholds are analytical assumptions
based on the observed dataset rather than externally
verified property characteristics.

## dbt Transformation Models

The dbt transformation layer converts raw JSON records
into structured, cleaned, and analysis-ready tables
in Snowflake.

All three dbt models are materialized as tables in
the `DBT_DB.CHICAGO_RENTAL` schema.

### Model Architecture

```text
RAW_RENTAL_LISTINGS
        |
        v
stg_rental_listings
        |
        v
fct_rental_listings
        |
        v
mart_area_rent_summary
```

| Model | Description | Granularity | Row Count |
|---|---|---|---:|
| `stg_rental_listings` | Extracts JSON fields, standardizes data types, handles missing values, and cleans outliers | One row per listing | 10,437 |
| `fct_rental_listings` | Provides analysis-ready rental listing attributes and rent-per-square-foot metrics | One row per listing | 10,437 |
| `mart_area_rent_summary` | Aggregates rental prices, listing counts, and square footage metrics by ZIP code | One row per ZIP code | 73 |

Model dependencies are managed using dbt's `source()`
and `ref()` functions.

### dbt Execution Results

The following commands were executed successfully
from the `dbt_project/` directory:

```bash
dbt debug --profiles-dir .
dbt parse --profiles-dir .
dbt ls --resource-type model --profiles-dir .
dbt compile --profiles-dir .
dbt run --profiles-dir .
```

Execution summary:

- Models successfully created: 3
- Errors: 0
- Warnings: 0
- Skipped models: 0
- Total execution time: 5.94 seconds

![dbt Run Results](docs/screenshots/05_dbt_run_success.png)

### Data Cleaning Validation

The transformed tables were validated using SQL queries
executed directly in Snowflake.

| Metric | Before Cleaning | After Cleaning |
|---|---:|---:|
| Total listings | 10,437 | 10,437 |
| Unique listing IDs | 10,437 | 10,437 |
| ZIP codes covered | 73 | 73 |
| Minimum square footage | 2 | 100 |
| Maximum square footage | 100,000 | 10,000 |
| Maximum bathrooms | 119 | 8 |
| Available square footage records | 8,170 | 8,157 |
| Missing or excluded square footage records | 2,267 | 2,280 |
| Rent per square foot coverage | 78.28% | 78.15% |

The transformation process successfully excluded
13 potentially unreliable square footage values
without removing any rental listing records.

All 10,437 listings were retained, preserving
100% of the original listing count and geographic
coverage.

The ZIP-code-level summary table was also validated
to ensure that its aggregated listing counts match
the listing-level fact table.

![Data Cleaning Validation](docs/screenshots/08_dbt_cleaning_validation.png)

## dbt Data Quality Testing

Automated data quality tests were implemented to
validate the raw source, staging model, fact model,
and ZIP-code-level summary mart.

The project contains 28 data tests, including
24 generic dbt tests and 4 custom SQL tests.

### Generic Data Tests

The generic tests validate:

- Uniqueness of record identifiers.
- Non-null values in required fields.
- Relationships between staging and fact tables.
- Relationships between fact and mart tables.
- Availability of key aggregated metrics.
- Availability of extraction and loading timestamps.

### Custom SQL Data Tests

Four custom SQL tests were implemented to validate
project-specific data quality rules.

| Test | Purpose |
|---|---|
| `assert_valid_square_footage` | Ensures non-null square footage values are within the accepted range |
| `assert_valid_bathrooms` | Ensures non-null bathroom counts are within the accepted range |
| `assert_valid_rent_per_sqft` | Validates rent-per-square-foot calculations and associated data quality rules |
| `assert_mart_counts_match_fact` | Ensures aggregated listing counts are consistent with the listing-level fact table |

These tests help ensure that data cleaning rules
are applied consistently and that downstream
analytics use reliable data.

### dbt Test Results

The following command was executed:

```bash
dbt test --profiles-dir .
```

Test execution summary:

| Metric | Result |
|---|---:|
| Generic data tests | 24 |
| Custom SQL data tests | 4 |
| Total data tests | 28 |
| Passed | 28 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |
| Pass rate | 100% |
| Execution time | 7.63 seconds |

All 28 data tests passed successfully.

### dbt Build Results

The complete dbt transformation and testing workflow
was also executed using:

```bash
dbt build --profiles-dir .
```

The build command executes models and data tests
according to their dependency relationships.

| Metric | Result |
|---|---:|
| Table models | 3 |
| Data tests | 28 |
| Total executed resources | 31 |
| Passed | 31 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |
| Execution time | 9.14 seconds |

All three table models and all 28 data tests
completed successfully.

These results confirm that the current rental listing
snapshot can be transformed and validated through
the complete dbt workflow.

## dbt Documentation and Data Lineage

dbt documentation was created to describe the
data source, transformation models, key columns,
and data quality tests.

Documentation includes:

- Raw data source descriptions.
- Model descriptions and table granularity.
- Key column definitions.
- Data types and table metadata.
- Data quality test definitions.
- Model dependency relationships.

The documentation was generated and served locally
using the following commands:

```bash
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

The generated documentation provides an interactive
interface for exploring the Snowflake tables,
model definitions, and transformation dependencies.

### Data Lineage Graph

The lineage graph illustrates how the original
RentCast rental listing records are transformed
into cleaned listing-level data and aggregated
ZIP-code-level rental market metrics.

It also displays the custom SQL tests associated
with the fact and mart models.

![dbt Lineage Graph](docs/screenshots/18_dbt_lineage_graph.png)

### Documentation Results

| Resource | Count |
|---|---:|
| Raw data sources | 1 |
| Transformation models | 3 |
| Generic data tests | 24 |
| Custom SQL data tests | 4 |
| Total data tests | 28 |
| Exploratory SQL analyses | 1 |

The generated dbt documentation and catalog files
are excluded from version control because they
can be regenerated locally using the documented
commands.

## Streamlit Interactive Dashboard

The dashboard connects to Snowflake and uses the transformed rental data
for interactive analysis. Global filters include ZIP code, property type,
bedroom category, and monthly rent range. A reset button restores the
full snapshot.

![Dashboard Overview](docs/screenshots/20_streamlit_dashboard_overview.png)

### Market Overview

| Metric | Full Snapshot |
|---|---:|
| Total listings | 10,437 |
| ZIP codes | 73 |
| Average monthly asking rent | $2,488.69 |
| Median monthly asking rent | $2,260.00 |
| Average monthly rent per sqft | $3.17 |
| Usable area records | 8,157 (78.15%) |

### Interactive Visualizations

| Component | Interactive Features |
|---|---|
| Rental Comparison by ZIP Code | Metric selection, highest/lowest ranking, number of ZIP codes, minimum contributing listings |
| Rent vs. Square Footage | Color by property type or bedroom category, full or focused display range, hover and zoom |
| Rental Distribution by Property Characteristics | Group by bedroom category or property type, select rent or rent per sqft, minimum listings, outlier display, summary table |
| Geographic Rental Market Analysis | Metric selection, minimum contributing listings, map zoom and hover |

![ZIP Code Comparison](docs/screenshots/22_streamlit_highest_rent_zip_codes.png)

![Rent and Area Scatter Plot](docs/screenshots/26_streamlit_scatter_focused.png)

The focused scatter view limits the displayed axes to the 95th percentile
of each metric without removing eligible records from the chart data or KPI calculations.

![Rental Distribution](docs/screenshots/28_streamlit_bedroom_distribution.png)

![Geographic Analysis](docs/screenshots/31_streamlit_geographic_median_rent.png)

Map marker sizes represent contributing listing counts, and colors represent
the selected rental metric. Marker positions are median listing coordinates
within each ZIP code, not official geographic centroids or individual addresses.

### Dashboard Validation

The dashboard was launched successfully with the Snowflake connection.
Manual smoke tests confirmed combined filters, empty-result handling,
and reset behavior. Filtering to ZIP code 60611 returned 494 listings,
a median asking rent of $3,150, and 410 usable area records (83.00%).
Resetting the filters restored 10,437 listings across 73 ZIP codes.
Python compilation and dependency checks also completed successfully.

## Market Findings

Among ZIP codes with at least 20 active rental listings,
the following areas had the highest and lowest median
monthly asking rents.

| Category | ZIP Code | Median Monthly Rent | Listing Count |
|---|---|---:|---:|
| Highest | 60611 | $3,150.00 | 494 |
| Highest | 60642 | $2,960.00 | 215 |
| Highest | 60654 | $2,921.00 | 530 |
| Lowest | 60629 | $1,322.50 | 68 |
| Lowest | 60620 | $1,380.00 | 130 |
| Lowest | 60644 | $1,400.00 | 123 |

The highest median asking rent was approximately
2.38 times the lowest median asking rent among
the qualifying ZIP codes.

These findings describe the current rental listing
snapshot rather than actual signed lease prices.

Differences in property types, bedroom counts,
and property sizes may also contribute to the
observed geographic variation.

Further exploration is supported through
the interactive Streamlit dashboard.

### Additional Dashboard Findings

- Bedroom and property-type distributions can be compared interactively using the dashboard box plots and summary tables.
- The scatter plot suggests a positive association between property size
  and asking rent, with substantial variation at similar sizes.
- The geographic visualization shows relatively high asking rents in
  several central and lakefront ZIP codes. These comparisons are descriptive
  and do not control for property characteristics.

## Data Limitations

Several limitations should be considered when
interpreting the analytical results.

- Each extraction represents a snapshot of active rental listings. The two observed snapshots do not establish historical rental trends.
- Rental prices represent advertised asking rents
  rather than actual signed lease prices.
- The dataset may not include every available rental
  property in Chicago.
- Approximately 21.85% of listings do not have usable
  square footage after data cleaning.
- Rent-per-square-foot metrics are calculated only
  for listings with usable square footage.
- ZIP codes with relatively few listings may produce
  less representative rental market statistics.
- Differences in property characteristics may influence
  comparisons between ZIP codes.
- Data cleaning thresholds are based on analytical
  assumptions and may exclude some genuine values.

- Map positions summarize listing coordinates and do not represent ZIP code boundaries.
- Rent-per-square-foot comparisons may be affected by missing area data and unusual values.
- ZIP codes are used as geographic groupings rather than official neighborhood boundaries.

For preliminary geographic comparisons, a minimum
threshold of 20 listings per ZIP code is used to
reduce the influence of small sample sizes.

## Apache Airflow Orchestration (Bonus)

### Pipeline Overview

Apache Airflow orchestrates the existing Python extraction and loading scripts and the dbt transformation workflow in a local Astro CLI and Docker environment.

```text
extract_rentcast -> load_snowflake -> dbt_build
```

- `extract_rentcast`: Retrieves active Chicago rental listings from RentCast and writes raw JSON and extraction metadata.
- `load_snowflake`: Validates the completed extraction and replaces the raw Snowflake snapshot.
- `dbt_build`: Builds three table models and executes 28 data quality tests.

Downstream tasks run only after their upstream task succeeds. Streamlit reads the refreshed Snowflake tables independently.

![Airflow DAG Graph](docs/screenshots/35_airflow_dag_graph.png)

### DAG Configuration

| Configuration | Value |
|---|---|
| DAG ID | `chicago_rental_pipeline` |
| Runtime | Astro Runtime 3.4-1 / Docker |
| Schedule | `0 9 8 * *` |
| Frequency | Monthly, on the 8th at 9:00 AM |
| Time zone | America/Chicago |
| Configured start date | January 8, 2027 |
| Catchup | False |
| Retries | 0 |
| Maximum active runs | 1 |
| Current status | Paused |

The monthly schedule is configured to limit API usage. Confirm available quota before enabling the DAG; calendar-month scheduling does not guarantee alignment with the API quota reset. The DAG remains paused after a successful manual run. Automatic scheduled execution has not yet been tested, and the first scheduled run depends on Airflow's timetable. Local Docker services must remain running for scheduled execution.

### Implementation and Reproduction

```text
airflow/
├── dags/
│   └── chicago_rental_pipeline_dag.py
├── include/
│   ├── dbt_profiles/
│   │   └── profiles.yml
│   └── run_pipeline_task.py
├── docker-compose.override.yml
├── Dockerfile
├── packages.txt
└── requirements.txt
```

The Docker Compose override mounts the local project into the Airflow containers at `/opt/rental_project`. The task runner loads the project-level `.env` and creates temporary RSA key copies with Linux file permissions of `600` for Snowflake and dbt tasks. Temporary credentials are removed when the task runner exits normally or handles a subprocess failure. The Airflow-specific dbt profile uses environment variable references rather than embedded credentials.

Prerequisites: Docker Desktop, Astro CLI, configured RentCast and Snowflake credentials, the Snowflake objects described above, and sufficient API quota. Configure the project-level `.env` and RSA key before starting Airflow. The tested container used dbt Core 1.12.8 and dbt-snowflake 1.12.6. Git was added to `packages.txt` for future image builds; the successful run used the existing image without Git.

From the repository root:

```powershell
cd airflow
astro dev start
```

Open `http://localhost:8080/dags` and locate `chicago_rental_pipeline`. For a controlled manual refresh, keep the DAG paused while setting `schedule=None`, wait for the updated configuration to appear in the UI, unpause, and trigger once. After completion, pause the DAG before restoring the monthly schedule. Do not rerun extraction unnecessarily or trigger multiple runs. Restart Streamlit or clear its cached data to view the refreshed snapshot.

### End-to-End Execution Results

A manual DAG run started on December 7, 2026 at 10:54 PM Central Time (December 8 UTC).

| Task | Result |
|---|---|
| `extract_rentcast` | Success |
| `load_snowflake` | Success |
| `dbt_build` | Success |
| Overall DAG run | Success |

The dbt task completed in approximately 18.6 seconds, with 3 table models and 28 data tests successfully executed (`PASS=31 WARN=0 ERROR=0 SKIP=0 TOTAL=31`).

![Successful Airflow Tasks](docs/screenshots/37_airflow_task_success.png)

![Airflow dbt Build Logs](docs/screenshots/38_airflow_dbt_build_logs.png)

### Data Refresh Validation

The Airflow extraction collected a new complete snapshot at 10:54:15 PM Central Time on December 7, 2026 (2026-12-08T04:54:15.462088+00:00 UTC).

| Metric | December 3 Snapshot | December 7 Refresh |
|---|---:|---:|
| Total listings | 10,437 | 10,686 |
| Unique listing IDs | 10,437 | 10,686 |
| Duplicate listing IDs | 0 | 0 |
| ZIP codes | 73 | 74 |
| Average monthly asking rent | $2,488.69 | $2,480.21 |
| Median monthly asking rent | $2,260 | $2,250 |
| API requests | 21 | 22 |
| Extraction complete | Yes | Yes |
| dbt tests passed | 28/28 | 28/28 |

The refreshed snapshot contains 249 additional listings (2.39% increase in snapshot size). Snowflake fact-table validation confirmed 10,686 unique listings across 74 ZIP codes. The Streamlit dashboard was also checked after refreshing its data. These differences demonstrate refresh capability, not a statistically established market trend.

![Snowflake Refresh Validation](docs/screenshots/39_airflow_snowflake_refresh_validation.png)

![Streamlit After Airflow Refresh](docs/screenshots/41_streamlit_after_airflow_refresh.png)

The original December 3 analysis, screenshots, and submitted video remain unchanged. The December 7 snapshot demonstrates the additional orchestration and refresh capability.

## Validation Screenshots

Additional execution and validation evidence is
available in the `docs/screenshots/` directory.

### Snowflake Data Storage

- [01 - Snowflake Raw Table](docs/screenshots/01_snowflake_raw_table.png)
- [02 - Snowflake Loading Results](docs/screenshots/02_snowflake_load_success.png)
- [03 - Raw Data Validation](docs/screenshots/03_snowflake_validation.png)
- [04 - Sample Rental Records](docs/screenshots/04_snowflake_sample_records.png)

### dbt Data Transformation

- [05 - dbt Execution Results](docs/screenshots/05_dbt_run_success.png)
- [06 - Snowflake dbt Tables](docs/screenshots/06_snowflake_dbt_tables.png)
- [07 - Model Row Counts](docs/screenshots/07_dbt_model_row_counts.png)
- [08 - Data Cleaning Validation](docs/screenshots/08_dbt_cleaning_validation.png)
- [09 - Area Summary Validation](docs/screenshots/09_area_rent_summary.png)
- [10 - Highest Rent ZIP Codes](docs/screenshots/10_top_rent_zip_codes.png)
- [11 - Lowest Rent ZIP Codes](docs/screenshots/11_bottom_rent_zip_codes.png)

### dbt Testing and Build

- [12 - Custom SQL Test Results](docs/screenshots/12_dbt_custom_tests.png)
- [13 - dbt Test Summary](docs/screenshots/13_dbt_test_success.png)
- [14 - dbt Build Summary](docs/screenshots/14_dbt_build_success.png)

### dbt Documentation

- [15 - dbt Documentation Generation](docs/screenshots/15_dbt_docs_generate.png)
- [16 - Fact Model Documentation](docs/screenshots/16_dbt_docs_fact_model.png)
- [17 - Mart Model Documentation](docs/screenshots/17_dbt_docs_mart_model.png)
- [18 - dbt Lineage Graph](docs/screenshots/18_dbt_lineage_graph.png)

### Streamlit Dashboard

- [19 - Data Loading](docs/screenshots/19_streamlit_data_loading.png)
- [20 - Dashboard Overview](docs/screenshots/20_streamlit_dashboard_overview.png)
- [21 - Filter Validation](docs/screenshots/21_streamlit_filter_validation.png)
- [22 - Highest Rent Zip Codes](docs/screenshots/22_streamlit_highest_rent_zip_codes.png)
- [23 - Lowest Rent Zip Codes](docs/screenshots/23_streamlit_lowest_rent_zip_codes.png)
- [24 - Rent Per Sqft](docs/screenshots/24_streamlit_rent_per_sqft.png)
- [25 - Rent Sqft Scatter](docs/screenshots/25_streamlit_rent_sqft_scatter.png)
- [26 - Scatter Focused](docs/screenshots/26_streamlit_scatter_focused.png)
- [27 - Scatter Filtered](docs/screenshots/27_streamlit_scatter_filtered.png)
- [28 - Bedroom Distribution](docs/screenshots/28_streamlit_bedroom_distribution.png)
- [29 - Property Type Distribution](docs/screenshots/29_streamlit_property_type_distribution.png)
- [30 - Rent Per Sqft Distribution](docs/screenshots/30_streamlit_rent_per_sqft_distribution.png)
- [31 - Geographic Median Rent](docs/screenshots/31_streamlit_geographic_median_rent.png)
- [32 - Geographic Rent Per Sqft](docs/screenshots/32_streamlit_geographic_rent_per_sqft.png)
- [33 - Geographic Filter Validation](docs/screenshots/33_streamlit_geographic_filter_validation.png)

### Airflow Orchestration

- [34 - Airflow DAG Overview](docs/screenshots/34_airflow_dag_overview.png)
- [35 - DAG Dependency Graph](docs/screenshots/35_airflow_dag_graph.png)
- [36 - Successful Pipeline Run](docs/screenshots/36_airflow_pipeline_success.png)
- [37 - Successful Tasks](docs/screenshots/37_airflow_task_success.png)
- [38 - dbt Build Logs](docs/screenshots/38_airflow_dbt_build_logs.png)
- [39 - Snowflake Refresh Validation](docs/screenshots/39_airflow_snowflake_refresh_validation.png)
- [40 - Monthly Schedule Configuration](docs/screenshots/40_airflow_monthly_schedule.png)
- [41 - Streamlit Refresh Validation](docs/screenshots/41_streamlit_after_airflow_refresh.png)

## Environment and Reproduction

The project was developed on Windows using Python 3.13.5.
The tested environment includes dbt-core 1.13.0b1, dbt-snowflake 1.12.6,
Streamlit 1.68.0, Plotly 7.2.0, and pandas 3.1.2.

From the repository root, create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Copy the configuration templates and populate them with your own credentials:

```powershell
Copy-Item .env.example .env
Copy-Item dbt_project/profiles.example.yml dbt_project/profiles.yml
```

Execute `sql/setup_snowflake.sql` in Snowflake to prepare the required database objects.

From the repository root, extract the rental listing data and load it into Snowflake:

```powershell
python scripts/extract_rentcast.py
python scripts/load_snowflake.py
```

These scripts retrieve the RentCast rental listing snapshot and populate `DBT_DB.CHICAGO_RENTAL.RAW_RENTAL_LISTINGS`.

API access, quota, Snowflake permissions, and authentication must be configured
before running the pipeline. A new extraction may produce different results
from the December 3, 2026 snapshot.

Build and validate the transformation layer:

```powershell
Set-Location dbt_project
dbt debug --profiles-dir .
dbt build --profiles-dir .
dbt docs generate --profiles-dir .
Set-Location ..
```

Launch the dashboard from the repository root:

```powershell
python -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).
The dashboard requires access to the populated Snowflake tables.

### Dashboard Source Files

| File | Purpose |
|---|---|
| `dashboard/app.py` | Dashboard entry point, filters, KPIs, and visualization integration |
| `dashboard/data_loader.py` | Snowflake data access |
| `dashboard/property_analysis.py` | Property characteristic distribution analysis |
| `dashboard/geographic_analysis.py` | Geographic rental market analysis |
| `requirements.txt` | Python dependencies |

## Security and Version Control

Sensitive credentials and locally generated files
are excluded from Git version control.

These include:

- RentCast API credentials.
- Snowflake authentication credentials.
- RSA private keys.
- Local environment configuration.
- Raw rental listing data.
- Local dbt connection profiles.
- Generated dbt artifacts and execution logs.

Configuration templates are provided through
`.env.example` and `dbt_project/profiles.example.yml`. The Airflow-specific `airflow/include/dbt_profiles/profiles.yml` is an environment-variable-only configuration intended for version control. Actual credentials, raw snapshots and local backups must remain excluded. The local Docker bind mount provides containers access to the project files and should be used only in a trusted development environment.

Users must provide their own credentials and
appropriate Snowflake permissions to reproduce
the pipeline.


## Academic Information

MLDS 430 Data Warehousing Final Project

Northwestern University

Fall 2026
