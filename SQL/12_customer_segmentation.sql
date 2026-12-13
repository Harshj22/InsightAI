
SELECT
    customer_segment,
    COUNT(*) AS total_customers,
    ROUND(AVG(total_spending), 2) AS average_spending
FROM (
    SELECT
        customer_id,
        SUM(amount) AS total_spending,
        CASE
            WHEN SUM(amount) > 500 THEN 'High Value'
            WHEN SUM(amount) >= 200 THEN 'Medium Value'
            ELSE 'Low Value'
        END AS customer_segment
    FROM transactions
    WHERE payment_status = 'Success'
    GROUP BY customer_id
) AS customer_data
GROUP BY customer_segment
ORDER BY average_spending DESC;
