
from __future__ import annotations

import pandas as pd


def calculate_portfolio_metrics(
    loans: pd.DataFrame,
) -> dict[str, float | int]:
    """Calculate basic banking credit portfolio metrics."""

    required_columns = {
        "loan_id",
        "loan_amount",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    }

    missing = required_columns - set(loans.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if loans.empty:
        raise ValueError("Loan portfolio cannot be empty")

    if loans["loan_id"].isna().any():
        raise ValueError("Loan IDs cannot contain missing values")

    if not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be unique")

    metric_columns = [
        "loan_amount",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    ]

    if loans[metric_columns].isna().any().any():
        raise ValueError("Required metric columns cannot contain missing values")

    if not loans["loan_amount"].gt(0).all():
        raise ValueError("Loan amounts must be positive")

    if not loans["outstanding_balance"].ge(0).all():
        raise ValueError("Outstanding balances cannot be negative")

    if not loans["days_past_due"].ge(0).all():
        raise ValueError("Days past due cannot be negative")

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError("Default status must be 0 or 1")

    total_loans = len(loans)
    default_count = int(loans["default_status"].sum())

    npl_loans = loans["days_past_due"] >= 90
    npl_count = int(npl_loans.sum())

    total_exposure = float(loans["loan_amount"].sum())
    total_outstanding = float(loans["outstanding_balance"].sum())

    npl_outstanding = float(
        loans.loc[npl_loans, "outstanding_balance"].sum()
    )

    return {
        "total_loans": total_loans,
        "total_exposure": total_exposure,
        "total_outstanding_balance": total_outstanding,
        "average_loan_size": float(loans["loan_amount"].mean()),
        "default_count": default_count,
        "default_rate_pct": default_count / total_loans * 100,
        "npl_count": npl_count,
        "npl_loan_count_ratio_pct": npl_count / total_loans * 100,
        "npl_outstanding_balance": npl_outstanding,
        "npl_ratio_pct": (
            npl_outstanding / total_outstanding * 100
            if total_outstanding > 0
            else 0.0
        ),
    }
