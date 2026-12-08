
from __future__ import annotations

import numpy as np
import pandas as pd


def generate_loans(
    customers: pd.DataFrame,
    count: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate reproducible synthetic banking loans.

    Default probability is simulated using origination-time
    customer and loan characteristics.
    """

    required_columns = {
        "customer_id",
        "age",
        "monthly_income",
        "employment_type",
    }

    missing_columns = required_columns - set(customers.columns)

    if missing_columns:
        raise ValueError(
            f"Missing customer columns: {sorted(missing_columns)}"
        )

    if customers.empty:
        raise ValueError("Customers dataframe cannot be empty")

    if count <= 0:
        raise ValueError("Loan count must be greater than zero")

    if customers["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot contain missing values")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if not customers["monthly_income"].gt(0).all():
        raise ValueError("Monthly income must be positive")

    rng = np.random.default_rng(seed)

    # Select customers for each loan.
    selected = customers.iloc[
        rng.integers(0, len(customers), size=count)
    ].reset_index(drop=True)

    income = selected["monthly_income"].to_numpy(dtype=float)

    employment = selected["employment_type"].to_numpy()

    # Loan product distribution.
    loan_types = rng.choice(
        ["Personal", "Home", "Auto", "Business"],
        size=count,
        p=[0.40, 0.25, 0.15, 0.20],
    )

    # Loan amount based partly on annual income.
    multipliers = {
        "Personal": (2, 12),
        "Home": (12, 60),
        "Auto": (6, 30),
        "Business": (5, 36),
    }

    loan_amount = np.empty(count)

    for loan_type, (low, high) in multipliers.items():

        mask = loan_types == loan_type

        loan_amount[mask] = (
            income[mask]
            * rng.uniform(low, high, size=mask.sum())
        )

    loan_amount = np.clip(
        loan_amount,
        50000,
        5000000,
    ).round(2)

    # Interest rate.
    interest_rate = np.clip(
        rng.normal(12, 2.5, size=count),
        7,
        20,
    ).round(2)

    # Loan tenure.
    tenure_months = rng.choice(
        [12, 24, 36, 48, 60, 120, 180, 240],
        size=count,
    )

    # Loan-to-income ratio.
    loan_to_income = loan_amount / (income * 12)

    # Employment risk assumptions.
    employment_risk = np.select(
        [
            employment == "Salaried",
            employment == "Self-employed",
            employment == "Business",
        ],
        [
            0.0,
            0.30,
            0.20,
        ],
        default=0.0,
    )

    # Simulated default risk score.
    log_odds = (
        -2.4
        + 1.1 * (loan_to_income - 0.5)
        + 0.09 * (interest_rate - 12)
        + 0.35 * (tenure_months >= 120)
        + employment_risk
        + 0.45 * (income < 40000)
    )

    # Convert score into probability.
    probability = 1 / (1 + np.exp(-log_odds))

    # Generate default outcomes independently of DPD.
    default_status = rng.binomial(
        1,
        probability,
        size=count,
    )

    # Simulate post-origination payment performance.
    days_past_due = np.where(
        default_status == 1,
        rng.choice(
            [90, 120, 150],
            size=count,
        ),
        rng.choice(
            [0, 0, 0, 15, 30, 60],
            size=count,
        ),
    )

    # Outstanding balance.
    outstanding_balance = (
        loan_amount
        * rng.uniform(0.10, 1.0, size=count)
    ).round(2)

    # Origination dates.
    origination_dates = (
        pd.Timestamp("2023-01-01")
        + pd.to_timedelta(
            rng.integers(0, 1095, size=count),
            unit="D",
        )
    )

    # Final loan dataset.
    loans = pd.DataFrame(
        {
            "loan_id": [
                f"LOAN{i:07d}"
                for i in range(1, count + 1)
            ],
            "customer_id": selected["customer_id"].to_numpy(),
            "loan_amount": loan_amount,
            "interest_rate": interest_rate,
            "tenure_months": tenure_months,
            "loan_type": loan_types,
            "origination_date": origination_dates,
            "outstanding_balance": outstanding_balance,
            "days_past_due": days_past_due,
            "default_status": default_status,
        }
    )

    return loans
