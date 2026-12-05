
import json
from pathlib import Path

import pandas as pd

from snowflake.connector.pandas_tools import write_pandas
from snowflake_connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "chicago_rental_listings.json"
)

METADATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "extraction_metadata.json"
)


def read_local_data():

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        listings = json.load(file)

    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    if not metadata["extraction_complete"]:
        raise ValueError("API extraction is incomplete")

    if not listings:
        raise ValueError("No rental listings found")

    if len(listings) != metadata["records_collected"]:
        raise ValueError("Local record count does not match metadata")

    print("Local records:", len(listings))
    print("Extraction time:", metadata["extracted_at_utc"])

    return listings, metadata


def prepare_dataframe(listings, metadata):

    rows = []

    for listing in listings:

        row = {
            "RAW_JSON": json.dumps(
                listing,
                ensure_ascii=False
            ),
            "EXTRACTED_AT_TEXT": metadata["extracted_at_utc"]
        }

        rows.append(row)

    df = pd.DataFrame(rows)

    print("Prepared rows:", len(df))

    return df


def load_data(df):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # 1. Create a temporary loading table
        cursor.execute("""
            CREATE OR REPLACE TEMPORARY TABLE
                RENTAL_LISTINGS_LOAD_TEMP (
                    RAW_JSON VARCHAR,
                    EXTRACTED_AT_TEXT VARCHAR
                )
        """)

        print("Temporary loading table created.")

        # 2. Upload the DataFrame in batches
        success, chunks, rows, _ = write_pandas(
            connection,
            df,
            table_name="RENTAL_LISTINGS_LOAD_TEMP",
            chunk_size=5000
        )

        print("Upload successful:", success)
        print("Chunks uploaded:", chunks)
        print("Rows uploaded:", rows)

        if not success or rows != len(df):
            raise ValueError("Data upload failed")

        # 3. Validate the temporary table
        cursor.execute("""
            SELECT COUNT(*)
            FROM RENTAL_LISTINGS_LOAD_TEMP
        """)

        temp_count = cursor.fetchone()[0]

        print("Temporary table records:", temp_count)

        if temp_count != len(df):
            raise ValueError("Temporary table count mismatch")

        # 4. Validate JSON before replacing raw data
        cursor.execute("""
            SELECT COUNT(*)
            FROM RENTAL_LISTINGS_LOAD_TEMP
            WHERE TRY_PARSE_JSON(RAW_JSON) IS NULL
        """)

        invalid_count = cursor.fetchone()[0]

        print("Invalid JSON records:", invalid_count)

        if invalid_count != 0:
            raise ValueError("Invalid JSON records found")

        # 5. Replace the existing snapshot safely
        cursor.execute("BEGIN")

        cursor.execute("""
            DELETE FROM RAW_RENTAL_LISTINGS
        """)

        cursor.execute("""
            INSERT INTO RAW_RENTAL_LISTINGS (
                RAW_DATA,
                EXTRACTED_AT
            )
            SELECT
                PARSE_JSON(RAW_JSON),
                TO_TIMESTAMP_TZ(EXTRACTED_AT_TEXT)
            FROM RENTAL_LISTINGS_LOAD_TEMP
        """)

        # 6. Verify the final row count
        cursor.execute("""
            SELECT COUNT(*)
            FROM RAW_RENTAL_LISTINGS
        """)

        final_count = cursor.fetchone()[0]

        print("Final raw table records:", final_count)

        if final_count != len(df):
            raise ValueError("Final table count mismatch")

        connection.commit()

        print("\nSnowflake data loading completed successfully.")

    except Exception as error:

        connection.rollback()

        print("Data loading failed:", error)

        raise

    finally:

        cursor.close()
        connection.close()


def main():

    print("Starting Snowflake raw data loading...\n")

    listings, metadata = read_local_data()

    df = prepare_dataframe(listings, metadata)

    load_data(df)


if __name__ == "__main__":
    main()
