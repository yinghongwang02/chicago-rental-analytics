
WITH source_data AS (

    SELECT
        raw_id,
        raw_data,
        extracted_at,
        loaded_at

    FROM {{ source('rentcast', 'raw_rental_listings') }}

),

parsed AS (

    SELECT
        raw_id,

        raw_data:id::VARCHAR AS listing_id,
        raw_data:city::VARCHAR AS city,
        raw_data:state::VARCHAR AS state,
        raw_data:zipCode::VARCHAR AS zip_code,
        raw_data:county::VARCHAR AS county,

        raw_data:propertyType::VARCHAR AS property_type,
        raw_data:status::VARCHAR AS listing_status,
        raw_data:listingType::VARCHAR AS listing_type,

        TRY_TO_DECIMAL(
            raw_data:price::VARCHAR, 12, 2
        ) AS rent,

        TRY_TO_DOUBLE(
            raw_data:bedrooms::VARCHAR
        ) AS bedrooms,

        TRY_TO_DOUBLE(
            raw_data:bathrooms::VARCHAR
        ) AS bathrooms,

        TRY_TO_DOUBLE(
            raw_data:squareFootage::VARCHAR
        ) AS square_footage,

        TRY_TO_NUMBER(
            raw_data:yearBuilt::VARCHAR
        ) AS year_built,

        TRY_TO_DOUBLE(
            raw_data:latitude::VARCHAR
        ) AS latitude,

        TRY_TO_DOUBLE(
            raw_data:longitude::VARCHAR
        ) AS longitude,

        TRY_TO_NUMBER(
            raw_data:daysOnMarket::VARCHAR
        ) AS days_on_market,

        TRY_TO_TIMESTAMP_TZ(
            raw_data:listedDate::VARCHAR
        ) AS listed_at,

        TRY_TO_TIMESTAMP_TZ(
            raw_data:lastSeenDate::VARCHAR
        ) AS last_seen_at,

        extracted_at,
        loaded_at

    FROM source_data

),

cleaned AS (

    SELECT
        raw_id,
        listing_id,
        city,
        state,
        zip_code,
        county,
        property_type,
        listing_status,
        listing_type,

        CASE
            WHEN rent > 0 THEN rent
            ELSE NULL
        END AS rent,

        CASE
            WHEN bedrooms >= 0 THEN bedrooms
            ELSE NULL
        END AS bedrooms,

        CASE
            WHEN bathrooms BETWEEN 0 AND 10
                THEN bathrooms
            ELSE NULL
        END AS bathrooms,

        CASE
            WHEN square_footage BETWEEN 100 AND 10000
                THEN square_footage
            ELSE NULL
        END AS square_footage,

        CASE
            WHEN year_built BETWEEN 1800
                AND YEAR(extracted_at)
                THEN year_built
            ELSE NULL
        END AS year_built,

        CASE
            WHEN latitude BETWEEN -90 AND 90
                THEN latitude
            ELSE NULL
        END AS latitude,

        CASE
            WHEN longitude BETWEEN -180 AND 180
                THEN longitude
            ELSE NULL
        END AS longitude,

        CASE
            WHEN days_on_market >= 0
                THEN days_on_market
            ELSE NULL
        END AS days_on_market,

        listed_at,
        last_seen_at,
        extracted_at,
        loaded_at

    FROM parsed

    WHERE listing_id IS NOT NULL
      AND TRIM(listing_id) <> ''
      AND LOWER(TRIM(listing_id)) <> 'null'

),

deduplicated AS (

    SELECT
        *

    FROM cleaned

    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY listing_id
        ORDER BY
            extracted_at DESC,
            loaded_at DESC,
            raw_id DESC
    ) = 1

)

SELECT *
FROM deduplicated
