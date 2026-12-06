# Chicago Rental Market Analytics

## Project Overview

This project explores the Chicago rental housing market
through an end-to-end data pipeline and an interactive
analytics dashboard.

## Technology Stack

- Python
- RentCast API
- Snowflake
- dbt
- Streamlit

## Data Pipeline

RentCast API -> Python -> Snowflake -> dbt -> Streamlit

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

Database: DBT_DB

Schema: CHICAGO_RENTAL

Raw table: RAW_RENTAL_LISTINGS

The raw table uses Snowflake's VARIANT data type
to preserve the original JSON records, including
nested fields.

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

The following commands were executed successfully:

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

### Preliminary Market Findings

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

Further exploration will be supported through
the interactive Streamlit dashboard.

### Validation Screenshots

Additional execution and validation evidence is available below:

- [Snowflake Raw Table](docs/screenshots/01_snowflake_raw_table.png)
- [Snowflake Loading Results](docs/screenshots/02_snowflake_load_success.png)
- [Raw Data Validation](docs/screenshots/03_snowflake_validation.png)
- [Sample Rental Records](docs/screenshots/04_snowflake_sample_records.png)
- [dbt Execution Results](docs/screenshots/05_dbt_run_success.png)
- [Snowflake dbt Tables](docs/screenshots/06_snowflake_dbt_tables.png)
- [Model Row Counts](docs/screenshots/07_dbt_model_row_counts.png)
- [Data Cleaning Validation](docs/screenshots/08_dbt_cleaning_validation.png)
- [Area Summary Validation](docs/screenshots/09_area_rent_summary.png)
- [Highest Rent ZIP Codes](docs/screenshots/10_top_rent_zip_codes.png)
- [Lowest Rent ZIP Codes](docs/screenshots/11_bottom_rent_zip_codes.png)

## Project Status

Work in progress.

MLDS 430 Data Warehousing Final Project
Northwestern University, Fall 2026.

