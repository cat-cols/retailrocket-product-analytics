-- Category-level conversion (event volume), for categories with enough traffic.
-- Surfaces where browsing interest does / doesn't translate into purchases.
-- Requires item_category (built from item_properties); returns nothing if that
-- table is empty.
WITH ev AS (
    SELECT e.event, ic.categoryid
    FROM events e
    JOIN item_category ic USING (itemid)
    WHERE ic.categoryid IS NOT NULL
)
SELECT
    categoryid,
    count(*) FILTER (WHERE event = 'view')        AS views,
    count(*) FILTER (WHERE event = 'addtocart')   AS carts,
    count(*) FILTER (WHERE event = 'transaction') AS purchases,
    ROUND(100.0 * count(*) FILTER (WHERE event = 'addtocart')
          / NULLIF(count(*) FILTER (WHERE event = 'view'), 0), 3) AS view_to_cart_pct,
    ROUND(100.0 * count(*) FILTER (WHERE event = 'transaction')
          / NULLIF(count(*) FILTER (WHERE event = 'view'), 0), 3) AS view_to_purchase_pct
FROM ev
GROUP BY categoryid
HAVING count(*) FILTER (WHERE event = 'view') >= 5000
ORDER BY views DESC
LIMIT 20;
