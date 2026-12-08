
from __future__ import annotations

import pandas as pd


def analyze_by_loan_type(loans: pd.DataFrame) -> pd.DataFrame:
    """Analyze loan portfolio by loan type."""

    required = {
        "loan_type",
        "loan_amount",
        "outstanding_balance",
        "default_status",
        "days_past_due",
    }

    missing = required - set(loans.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if loans.empty:
        raise ValueError("Loan portfolio cannot be empty")

    if loans[list(required)].isna().any().any():
        raise ValueError("Required columns contain missing values")

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError("Default status must be 0 or 1")

    if not loans["days_past_due"].ge(0).all():
        raise ValueError("Days past due cannot be negative")

    result = (
        loans.assign(
            npl_flag=loans["days_past_due"].ge(90)
        )
        .groupby("loan_type")
        .agg(
            total_loans=("loan_type", "size"),
            total_exposure=("loan_amount", "sum"),
            outstanding_balance=("outstanding_balance", "sum"),
            default_count=("default_status", "sum"),
            npl_count=("npl_flag", "sum"),
        )
        .reset_index()
    )

    result["default_rate_pct"] = (
        result["default_count"] / result["total_loans"] * 100
    )

    result["npl_count_ratio_pct"] = (
        result["npl_count"] / result["total_loans"] * 100
    )

    return result.sort_values(
        "outstanding_balance",
        ascending=False,
    ).reset_index(drop=True)


def analyze_by_city(
    customers: pd.DataFrame,
    loans: pd.DataFrame,
) -> pd.DataFrame:
    """Analyze loan portfolio by customer city."""

    if "customer_id" not in customers.columns or "city" not in customers.columns:
        raise ValueError("Customers must contain customer_id and city")

    if "customer_id" not in loans.columns:
        raise ValueError("Loans must contain customer_id")

    if "outstanding_balance" not in loans.columns:
        raise ValueError("Loans must contain outstanding_balance")

    if "loan_id" not in loans.columns:
        raise ValueError("Loans must contain loan_id")

    if customers.empty or loans.empty:
        raise ValueError("Customer and loan data cannot be empty")

    if customers["customer_id"].isna().any() or customers["city"].isna().any():
        raise ValueError("Customer IDs and cities cannot contain missing values")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if loans["customer_id"].isna().any():
        raise ValueError("Loan customer IDs cannot contain missing values")

    if loans["outstanding_balance"].isna().any():
        raise ValueError("Outstanding balances cannot contain missing values")

    if not loans["outstanding_balance"].ge(0).all():
        raise ValueError("Outstanding balances cannot be negative")

    merged = loans.merge(
        customers[["customer_id", "city"]],
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if merged["_merge"].ne("both").any():
        raise ValueError("Some loans reference unknown customers")

    return (
        merged.groupby("city")
        .agg(
            total_loans=("loan_id", "size"),
            total_outstanding=("outstanding_balance", "sum"),
            average_outstanding=("outstanding_balance", "mean"),
        )
        .reset_index()
        .sort_values(
            "total_outstanding",
            ascending=False,
        )
        .reset_index(drop=True)
    )
