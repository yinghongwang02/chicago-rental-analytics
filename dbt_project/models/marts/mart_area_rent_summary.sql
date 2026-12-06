
WITH rental_listings AS (

    SELECT *
    FROM {{ ref('fct_rental_listings') }}

),

area_summary AS (

    SELECT
        zip_code,

        COUNT(*) AS listing_count,

        ROUND(
            AVG(rent), 2
        ) AS avg_rent,

        ROUND(
            MEDIAN(rent), 2
        ) AS median_rent,

        MIN(rent) AS min_rent,

        MAX(rent) AS max_rent,

        ROUND(
            AVG(square_footage), 2
        ) AS avg_square_footage,

        ROUND(
            AVG(rent_per_sqft), 2
        ) AS avg_rent_per_sqft,

        ROUND(
            MEDIAN(rent_per_sqft), 2
        ) AS median_rent_per_sqft,

        ROUND(
            AVG(bedrooms), 2
        ) AS avg_bedrooms,

        COUNT(
            rent_per_sqft
        ) AS rent_per_sqft_listing_count,

        ROUND(
            COUNT(rent_per_sqft) * 100.0
            / NULLIF(COUNT(*), 0),
            2
        ) AS sqft_coverage_pct

    FROM rental_listings

    WHERE zip_code IS NOT NULL
      AND TRIM(zip_code) <> ''

    GROUP BY zip_code

)

SELECT *
FROM area_summary
