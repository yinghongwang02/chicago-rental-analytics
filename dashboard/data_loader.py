
from pathlib import Path
import sys

import pandas as pd
import streamlit as st


# Add the project root to the Python import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from scripts.snowflake_connection import get_connection


# Snowflake analytical tables
FACT_TABLE = (
    "DBT_DB.CHICAGO_RENTAL.FCT_RENTAL_LISTINGS"
)

AREA_TABLE = (
    "DBT_DB.CHICAGO_RENTAL.MART_AREA_RENT_SUMMARY"
)


def execute_query(query):
    """
    Execute a Snowflake SQL query and return
    the results as a pandas DataFrame.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(query)

            df = cursor.fetch_pandas_all()

        finally:
            cursor.close()

    finally:
        connection.close()

    # Standardize column names.
    df.columns = df.columns.str.lower()

    # Preserve ZIP codes as strings.
    if "zip_code" in df.columns:
        df["zip_code"] = df["zip_code"].astype("string")

    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_rental_listings():
    """
    Load listing-level rental data from
    the dbt fact table.
    """

    query = f"""
        SELECT
            listing_id,
            city,
            state,
            zip_code,
            county,
            property_type,
            listing_status,
            listing_type,
            rent,
            bedrooms,
            bathrooms,
            square_footage,
            year_built,
            latitude,
            longitude,
            days_on_market,
            listed_at,
            last_seen_at,
            extracted_at,
            rent_per_sqft,
            bedroom_category,
            has_square_footage,
            has_coordinates
        FROM {FACT_TABLE}
    """

    df = execute_query(query)

    numeric_columns = [
        "rent",
        "bedrooms",
        "bathrooms",
        "square_footage",
        "year_built",
        "latitude",
        "longitude",
        "days_on_market",
        "rent_per_sqft"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_area_summary():
    """
    Load ZIP-code-level rental market statistics
    from the dbt area summary table.
    """

    query = f"""
        SELECT
            zip_code,
            listing_count,
            avg_rent,
            median_rent,
            min_rent,
            max_rent,
            avg_square_footage,
            avg_rent_per_sqft,
            median_rent_per_sqft,
            avg_bedrooms,
            rent_per_sqft_listing_count,
            sqft_coverage_pct
        FROM {AREA_TABLE}
        ORDER BY zip_code
    """

    df = execute_query(query)

    numeric_columns = [
        "listing_count",
        "avg_rent",
        "median_rent",
        "min_rent",
        "max_rent",
        "avg_square_footage",
        "avg_rent_per_sqft",
        "median_rent_per_sqft",
        "avg_bedrooms",
        "rent_per_sqft_listing_count",
        "sqft_coverage_pct"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df
