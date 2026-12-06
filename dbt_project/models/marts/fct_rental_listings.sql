
WITH staging AS (

    SELECT *
    FROM {{ ref('stg_rental_listings') }}

),

final AS (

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

        -- Monthly rent per square foot
        CASE
            WHEN rent > 0
                AND square_footage > 0
            THEN ROUND(
                rent / square_footage, 2
            )
            ELSE NULL
        END AS rent_per_sqft,

        -- Bedroom categories for dashboard filters
        CASE
            WHEN bedrooms IS NULL THEN 'Unknown'
            WHEN bedrooms = 0 THEN 'Studio'
            WHEN bedrooms = 1 THEN '1 Bedroom'
            WHEN bedrooms = 2 THEN '2 Bedrooms'
            WHEN bedrooms = 3 THEN '3 Bedrooms'
            WHEN bedrooms >= 4 THEN '4+ Bedrooms'
            ELSE 'Unknown'
        END AS bedroom_category,

        -- Data availability flags
        CASE
            WHEN square_footage IS NOT NULL
                THEN TRUE
            ELSE FALSE
        END AS has_square_footage,

        CASE
            WHEN latitude IS NOT NULL
                AND longitude IS NOT NULL
                THEN TRUE
            ELSE FALSE
        END AS has_coordinates

    FROM staging

    WHERE rent > 0
      AND UPPER(TRIM(city)) = 'CHICAGO'
      AND UPPER(TRIM(state)) = 'IL'
      AND UPPER(TRIM(listing_status)) = 'ACTIVE'

)

SELECT *
FROM final
