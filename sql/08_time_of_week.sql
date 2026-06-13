-- Purchase distribution by day of week (timestamps are UTC).
SELECT
    dayofweek(event_ts)             AS dow_num,   -- 0 = Sunday
    strftime(event_ts, '%a')        AS dow,
    count(*)                        AS purchases
FROM events
WHERE event = 'transaction'
GROUP BY 1, 2
ORDER BY 1;
