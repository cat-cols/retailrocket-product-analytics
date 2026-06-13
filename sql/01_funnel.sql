-- Visitor-level conversion funnel: View -> Add to cart -> Purchase.
-- Counts DISTINCT visitors that ever reached each stage (not event volume),
-- so percentages read as "share of all visitors".
WITH per_visitor AS (
    SELECT
        visitorid,
        bool_or(event = 'view')        AS viewed,
        bool_or(event = 'addtocart')   AS carted,
        bool_or(event = 'transaction') AS purchased
    FROM events
    GROUP BY visitorid
),
stages AS (
    SELECT 'Viewed'        AS stage, 1 AS step, count(*) FILTER (WHERE viewed)    AS visitors FROM per_visitor
    UNION ALL
    SELECT 'Added to cart' AS stage, 2 AS step, count(*) FILTER (WHERE carted)    AS visitors FROM per_visitor
    UNION ALL
    SELECT 'Purchased'     AS stage, 3 AS step, count(*) FILTER (WHERE purchased) AS visitors FROM per_visitor
)
SELECT
    stage,
    step,
    visitors,
    ROUND(100.0 * visitors / MAX(visitors) OVER (), 3)                       AS pct_of_visitors,
    ROUND(100.0 * visitors / LAG(visitors) OVER (ORDER BY step), 2)          AS step_conversion_pct
FROM stages
ORDER BY step;
