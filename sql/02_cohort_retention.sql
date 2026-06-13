-- Weekly acquisition cohorts and their return activity.
-- Cohort = ISO week of a visitor's first-ever event.
-- For each cohort and week offset, count distinct visitors active that week.
WITH first_week AS (
    SELECT visitorid, date_trunc('week', min(event_ts)) AS cohort_week
    FROM events
    GROUP BY visitorid
),
activity AS (
    SELECT DISTINCT visitorid, date_trunc('week', event_ts) AS active_week
    FROM events
)
SELECT
    f.cohort_week,
    datediff('week', f.cohort_week, a.active_week) AS week_offset,
    count(DISTINCT a.visitorid)                    AS active_visitors
FROM first_week f
JOIN activity a USING (visitorid)
WHERE a.active_week >= f.cohort_week
GROUP BY 1, 2
ORDER BY 1, 2;
