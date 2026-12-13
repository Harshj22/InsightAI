SELECT
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_revenue,
    AVG(amount) AS average_transaction_value,
    MIN(amount) AS minimum_transaction,
    MAX(amount) AS maximum_transaction
FROM transactions
WHERE payment_status = 'Success';