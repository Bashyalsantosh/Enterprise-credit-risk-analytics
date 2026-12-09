SELECT loan_type, COUNT(*)
FROM loans
GROUP BY loan_type
ORDER BY loan_type;