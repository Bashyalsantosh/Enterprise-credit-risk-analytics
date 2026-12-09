SELECT
    COUNT(*) AS total_loans,
    ROUND(SUM(loan_amount)::numeric, 2) AS total_loan_amount,
    ROUND(SUM(outstanding_balance)::numeric, 2) AS total_outstanding,
    ROUND(AVG(interest_rate)::numeric, 2) AS average_interest_rate
FROM loans;