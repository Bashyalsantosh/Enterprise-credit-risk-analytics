
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def prepare_eda_data(
    customers: pd.DataFrame,
    loans: pd.DataFrame,
) -> pd.DataFrame:
    """Combine customer and loan data for credit risk analysis."""

    customer_columns = {"customer_id", "monthly_income", "city"}
    loan_columns = {
        "loan_id",
        "customer_id",
        "loan_type",
        "loan_amount",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    }

    missing_customers = customer_columns - set(customers.columns)
    missing_loans = loan_columns - set(loans.columns)

    if missing_customers:
        raise ValueError(
            f"Missing customer columns: {sorted(missing_customers)}"
        )

    if missing_loans:
        raise ValueError(
            f"Missing loan columns: {sorted(missing_loans)}"
        )

    if customers.empty or loans.empty:
        raise ValueError("Customer and loan datasets cannot be empty")

    if customers["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot contain missing values")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if loans["customer_id"].isna().any():
        raise ValueError("Loan customer IDs cannot contain missing values")

    if loans["loan_id"].isna().any() or not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be present and unique")

    if loans[list(loan_columns - {"loan_id", "customer_id", "loan_type"})].isna().any().any():
        raise ValueError("Required numeric loan fields contain missing values")

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError("Default status must be 0 or 1")

    if not loans["days_past_due"].ge(0).all():
        raise ValueError("Days past due cannot be negative")

    if not loans["loan_amount"].gt(0).all():
        raise ValueError("Loan amounts must be positive")

    if not loans["outstanding_balance"].ge(0).all():
        raise ValueError("Outstanding balances cannot be negative")

    if not customers["monthly_income"].gt(0).all():
        raise ValueError("Monthly income must be positive")

    data = loans.merge(
        customers[["customer_id", "monthly_income", "city"]],
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if data["_merge"].ne("both").any():
        raise ValueError("Some loans reference unknown customers")

    data = data.drop(columns="_merge")

    data["dpd_bucket"] = pd.cut(
        data["days_past_due"],
        bins=[-1, 0, 30, 60, 89, float("inf")],
        labels=["Current", "1-30", "31-60", "61-89", "90+"],
    )

    data["risk_category"] = "Low"
    data.loc[
        data["days_past_due"].between(1, 89),
        "risk_category",
    ] = "Medium"
    data.loc[
        (data["days_past_due"] >= 90)
        | (data["default_status"] == 1),
        "risk_category",
    ] = "High"

    return data


def create_eda_summary(data: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create summary tables for credit risk reporting."""

    loan_type_summary = (
        data.groupby("loan_type", observed=True)
        .agg(
            loan_count=("loan_id", "size"),
            total_exposure=("loan_amount", "sum"),
            outstanding_balance=("outstanding_balance", "sum"),
            default_count=("default_status", "sum"),
            average_interest_rate=("interest_rate", "mean"),
        )
        .reset_index()
    )

    loan_type_summary["default_rate_pct"] = (
        loan_type_summary["default_count"]
        / loan_type_summary["loan_count"]
        * 100
    )

    dpd_summary = (
        data.groupby("dpd_bucket", observed=False)
        .agg(
            loan_count=("loan_id", "size"),
            outstanding_balance=("outstanding_balance", "sum"),
        )
        .reset_index()
    )

    risk_summary = (
        data.groupby("risk_category", observed=True)
        .agg(
            loan_count=("loan_id", "size"),
            outstanding_balance=("outstanding_balance", "sum"),
        )
        .reset_index()
    )

    return {
        "loan_type": loan_type_summary,
        "dpd": dpd_summary,
        "risk": risk_summary,
    }


def generate_eda_charts(
    data: pd.DataFrame,
    output_dir: str = "reports/figures",
) -> list[Path]:
    """Generate and save credit portfolio EDA charts."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    chart_paths = []

    # 1. Loan type distribution
    counts = data["loan_type"].value_counts()

    fig, ax = plt.subplots(figsize=(8, 5))
    counts.plot(kind="bar", ax=ax)
    ax.set_title("Loan Distribution by Type")
    ax.set_xlabel("Loan Type")
    ax.set_ylabel("Number of Loans")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()

    path = output_path / "loan_type_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    chart_paths.append(path)

    # 2. Default vs non-default
    default_counts = (
        data["default_status"]
        .map({0: "Non-default", 1: "Default"})
        .value_counts()
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    default_counts.plot(kind="bar", ax=ax)
    ax.set_title("Default Status Distribution")
    ax.set_xlabel("Loan Status")
    ax.set_ylabel("Number of Loans")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()

    path = output_path / "default_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    chart_paths.append(path)

    # 3. Days past due distribution
    dpd_counts = data["dpd_bucket"].value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(8, 5))
    dpd_counts.plot(kind="bar", ax=ax)
    ax.set_title("Loan Distribution by Days Past Due")
    ax.set_xlabel("DPD Bucket")
    ax.set_ylabel("Number of Loans")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()

    path = output_path / "dpd_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    chart_paths.append(path)

    # 4. Customer income vs loan amount
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(
        data["monthly_income"],
        data["loan_amount"],
        alpha=0.4,
    )
    ax.set_title("Monthly Income vs Loan Amount")
    ax.set_xlabel("Monthly Income (NPR)")
    ax.set_ylabel("Loan Amount (NPR)")
    fig.tight_layout()

    path = output_path / "income_vs_loan_amount.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    chart_paths.append(path)

    return chart_paths
