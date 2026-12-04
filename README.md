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

Data cleaning and outlier handling will be performed
in the dbt transformation layer.


## Project Status

Work in progress.

MLDS 430 Data Warehousing Final Project
Northwestern University, Fall 2026.

