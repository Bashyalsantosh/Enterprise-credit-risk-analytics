SELECT COUNT(*) AS orphan_loans
FROM loans l
LEFT JOIN customers c
ON l.customer_id = c.customer_id
WHERE c.customer_id IS NULL;