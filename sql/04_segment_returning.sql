-- Segment readout: single-day vs multi-day (returning) visitors.
-- Shows how strongly repeat engagement correlates with purchase conversion.
WITH v AS (
    SELECT
        visitorid,
        count(DISTINCT event_ts::date)  AS active_days,
        bool_or(event = 'transaction')  AS purchased
    FROM events
    GROUP BY visitorid
)
SELECT
    CASE WHEN active_days = 1 THEN 'Single-day visitor'
         ELSE 'Multi-day (returning)' END               AS segment,
    count(*)                                             AS visitors,
    count(*) FILTER (WHERE purchased)                    AS buyers,
    ROUND(100.0 * count(*) FILTER (WHERE purchased) / count(*), 3) AS conversion_pct
FROM v
GROUP BY 1
ORDER BY conversion_pct DESC;
