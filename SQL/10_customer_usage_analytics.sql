
SELECT
    feature_used,
    COUNT(*) AS total_usage,
    COUNT(DISTINCT customer_id) AS unique_customers,
    SUM(session_minutes) AS total_session_minutes,
    ROUND(AVG(session_minutes), 2) AS average_session_minutes
FROM usage_logs
GROUP BY feature_used
ORDER BY total_usage DESC;
