SELECT
    payment_method,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_revenue
FROM transactions
WHERE payment_status = 'Success'
GROUP BY payment_method
ORDER BY total_revenue DESC;