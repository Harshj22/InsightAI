SELECT
    YEAR(transaction_date) AS revenue_year,
    COUNT(*) AS total_transactions,
    SUM(amount) AS yearly_revenue,
    AVG(amount) AS average_transaction_value
FROM transactions
WHERE payment_status = 'Success'
GROUP BY YEAR(transaction_date)
ORDER BY revenue_year;