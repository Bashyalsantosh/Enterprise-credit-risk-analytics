
from __future__ import annotations

import numpy as np
import pandas as pd


def generate_loans(
    customers: pd.DataFrame,
    count: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate reproducible synthetic banking loan records."""

    if count <= 0:
        raise ValueError("Loan count must be greater than zero")

    if customers.empty:
        raise ValueError("Customers dataframe cannot be empty")

    if "customer_id" not in customers.columns:
        raise ValueError("customer_id column is required")

    if customers["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot contain missing values")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    rng = np.random.default_rng(seed)

    customer_ids = rng.choice(
        customers["customer_id"].to_numpy(),
        size=count,
        replace=True,
    )

    loan_types = rng.choice(
        ["Personal", "Home", "Auto", "Business"],
        size=count,
        p=[0.40, 0.25, 0.15, 0.20],
    )

    loan_amounts = rng.integers(
        50000,
        5000001,
        size=count,
    )

    interest_rates = np.round(
        rng.uniform(7.0, 18.0, size=count),
        2,
    )

    tenure_months = rng.choice(
        [12, 24, 36, 48, 60, 120, 180, 240],
        size=count,
    )

    origination_dates = (
        pd.Timestamp("2023-01-01")
        + pd.to_timedelta(
            rng.integers(0, 1095, size=count),
            unit="D",
        )
    )

    days_past_due = rng.choice(
        [0, 0, 0, 0, 15, 30, 60, 90, 120],
        size=count,
    )

    default_status = (days_past_due >= 90).astype(int)

    outstanding_balance = np.round(
        loan_amounts * rng.uniform(0.1, 1.0, size=count),
        2,
    )

    loans = pd.DataFrame(
        {
            "loan_id": [
                f"LOAN{i:07d}" for i in range(1, count + 1)
            ],
            "customer_id": customer_ids,
            "loan_amount": loan_amounts,
            "interest_rate": interest_rates,
            "tenure_months": tenure_months,
            "loan_type": loan_types,
            "origination_date": origination_dates,
            "outstanding_balance": outstanding_balance,
            "days_past_due": days_past_due,
            "default_status": default_status,
        }
    )

    return loans
