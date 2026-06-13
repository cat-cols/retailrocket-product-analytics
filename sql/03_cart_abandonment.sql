-- Cart abandonment: of visitors that added an item to cart, how many never
-- completed a purchase in the observation window.
WITH per_visitor AS (
    SELECT
        visitorid,
        bool_or(event = 'addtocart')   AS carted,
        bool_or(event = 'transaction') AS purchased
    FROM events
    GROUP BY visitorid
)
SELECT
    count(*) FILTER (WHERE carted)                       AS visitors_with_cart,
    count(*) FILTER (WHERE carted AND purchased)         AS converted,
    count(*) FILTER (WHERE carted AND NOT purchased)     AS abandoned,
    ROUND(100.0 * count(*) FILTER (WHERE carted AND NOT purchased)
          / count(*) FILTER (WHERE carted), 2)           AS abandon_rate_pct
FROM per_visitor;
