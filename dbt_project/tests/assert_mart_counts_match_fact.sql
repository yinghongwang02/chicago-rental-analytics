WITH fact_summary AS (

    SELECT
        zip_code,
        COUNT(*) AS listing_count,
        COUNT(rent_per_sqft) AS valid_sqft_count

    FROM {{ ref('fct_rental_listings') }}

    GROUP BY zip_code

),

mart_summary AS (

    SELECT
        zip_code,
        listing_count,
        rent_per_sqft_listing_count AS valid_sqft_count

    FROM {{ ref('mart_area_rent_summary') }}

)

SELECT
    COALESCE(f.zip_code, m.zip_code) AS zip_code,

    f.listing_count AS fact_listing_count,
    m.listing_count AS mart_listing_count,

    f.valid_sqft_count AS fact_valid_sqft_count,
    m.valid_sqft_count AS mart_valid_sqft_count

FROM fact_summary AS f

FULL OUTER JOIN mart_summary AS m
    ON f.zip_code = m.zip_code

WHERE
    f.zip_code IS NULL
    OR m.zip_code IS NULL
    OR f.listing_count IS DISTINCT FROM m.listing_count
    OR f.valid_sqft_count IS DISTINCT FROM m.valid_sqft_count