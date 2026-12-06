SELECT
    listing_id,
    rent,
    square_footage,
    rent_per_sqft
FROM {{ ref('fct_rental_listings') }}
WHERE
    rent IS NULL
    OR rent <= 0

    OR (
        square_footage IS NULL
        AND rent_per_sqft IS NOT NULL
    )

    OR (
        square_footage > 0
        AND (
            rent_per_sqft IS NULL
            OR rent_per_sqft <= 0
            OR ABS(
                rent_per_sqft
                - rent / NULLIF(square_footage, 0)
            ) > 0.01
        )
    )