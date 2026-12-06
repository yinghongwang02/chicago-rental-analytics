SELECT
    listing_id,
    square_footage
FROM {{ ref('fct_rental_listings') }}
WHERE square_footage IS NOT NULL
    AND (
        square_footage < 100
        OR square_footage > 10000
    )