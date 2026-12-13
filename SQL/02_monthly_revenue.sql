SELECT
    YEAR(transaction_date) AS revenue_year,
    MONTH(transaction_date) AS revenue_month,
    COUNT(*) AS total_transactions,
    SUM(amount) AS monthly_revenue
FROM transactions
WHERE payment_status = 'Success'
GROUP BY
    YEAR(transaction_date),
    MONTH(transaction_date)
ORDER BY
    revenue_year,
    revenue_month;




SELECT
    YEAR(transaction_date) AS revenue_year,
    MONTH(transaction_date) AS revenue_month,
    SUM(amount) AS monthly_revenue
FROM transactions
WHERE payment_status = 'Success'
GROUP BY
    YEAR(transaction_date),
    MONTH(transaction_date)
ORDER BY monthly_revenue DESC
LIMIT 1;