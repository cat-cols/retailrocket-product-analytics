-- Weekly event volume over the observation window (engagement trend).
SELECT
    date_trunc('week', event_ts)                  AS week,
    count(*) FILTER (WHERE event = 'view')        AS views,
    count(*) FILTER (WHERE event = 'addtocart')   AS carts,
    count(*) FILTER (WHERE event = 'transaction') AS purchases
FROM events
GROUP BY 1
ORDER BY 1;
