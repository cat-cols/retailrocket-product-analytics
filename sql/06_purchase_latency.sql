-- Time from a buyer's first view to their first purchase.
-- Informs how long the consideration window is and when remarketing matters.
WITH firsts AS (
    SELECT
        visitorid,
        min(event_ts) FILTER (WHERE event = 'view')        AS first_view,
        min(event_ts) FILTER (WHERE event = 'transaction') AS first_purchase
    FROM events
    GROUP BY visitorid
),
latency AS (
    SELECT datediff('hour', first_view, first_purchase) AS diff_h
    FROM firsts
    WHERE first_view IS NOT NULL
      AND first_purchase IS NOT NULL
      AND first_purchase >= first_view
)
SELECT
    CASE
        WHEN diff_h < 1       THEN '1: <1 hour'
        WHEN diff_h < 24      THEN '2: 1-24 hours'
        WHEN diff_h < 24 * 7  THEN '3: 1-7 days'
        WHEN diff_h < 24 * 30 THEN '4: 1-4 weeks'
        ELSE                       '5: 4+ weeks'
    END           AS latency_bucket,
    count(*)      AS purchasers
FROM latency
GROUP BY 1
ORDER BY 1;
