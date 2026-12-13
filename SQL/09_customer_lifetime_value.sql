
SELECT
    c.customer_id,
    c.customer_name,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(t.amount) AS customer_lifetime_value,
    AVG(t.amount) AS average_transaction_value
FROM customers c
JOIN transactions t
    ON c.customer_id = t.customer_id
WHERE t.payment_status = 'Success'
GROUP BY
    c.customer_id,
    c.customer_name
ORDER BY customer_lifetime_value DESC;
