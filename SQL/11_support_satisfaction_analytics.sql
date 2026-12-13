
SELECT
    issue_type,
    COUNT(*) AS total_tickets,
    ROUND(AVG(resolution_hours), 2) AS average_resolution_hours,
    ROUND(AVG(satisfaction_score), 2) AS average_satisfaction
FROM support_tickets
GROUP BY issue_type
ORDER BY total_tickets DESC;
