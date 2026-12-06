SELECT
    listing_id,
    bathrooms
FROM {{ ref('fct_rental_listings') }}
WHERE bathrooms IS NOT NULL
    AND (
        bathrooms < 0
        OR bathrooms > 10
    )