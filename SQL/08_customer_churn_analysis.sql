
SELECT
    status,
    COUNT(*) AS total_subscriptions,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM subscriptions),
        2
    ) AS subscription_percentage
FROM subscriptions
GROUP BY status
ORDER BY total_subscriptions DESC;
