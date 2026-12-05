
-- Chicago Rental Market Analytics
-- Snowflake raw data storage setup

-- 1. Use the existing database
USE DATABASE DBT_DB;

-- 2. Create an independent project schema
CREATE SCHEMA IF NOT EXISTS CHICAGO_RENTAL;

USE SCHEMA CHICAGO_RENTAL;

-- 3. Create the raw rental listings table
CREATE TABLE IF NOT EXISTS RAW_RENTAL_LISTINGS (
    RAW_ID NUMBER AUTOINCREMENT,
    RAW_DATA VARIANT NOT NULL,
    EXTRACTED_AT TIMESTAMP_TZ NOT NULL,
    LOADED_AT TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP()
);

-- 4. Verify the table structure
DESC TABLE RAW_RENTAL_LISTINGS;

-- 5. Verify the initial row count
SELECT COUNT(*) AS TOTAL_RECORDS
FROM RAW_RENTAL_LISTINGS;
