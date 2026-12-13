
SELECT
    p.product_name,
    p.category,
    COUNT(s.subscription_id) AS total_subscriptions,
    SUM(p.monthly_price) AS potential_monthly_revenue
FROM products p
JOIN subscriptions s
    ON p.product_id = s.product_id
GROUP BY
    p.product_id,
    p.product_name,
    p.category
ORDER BY total_subscriptions DESC;
