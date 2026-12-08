
from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd


FEATURES = [
    "age",
    "monthly_income",
    "employment_type",
    "city",
    "loan_type",
    "loan_amount",
    "interest_rate",
    "tenure_months",
]


def calculate_pd(
    customers: pd.DataFrame,
    loans: pd.DataFrame,
    model_path: str = "reports/models/default_model_v2.joblib",
) -> pd.DataFrame:
    """
    Calculate model-estimated default probabilities for loans.

    Risk bands are illustrative project thresholds, not
    regulatory or bank-approved classifications.
    """

    required_customer_columns = {
        "customer_id",
        "age",
        "monthly_income",
        "employment_type",
        "city",
    }

    required_loan_columns = {
        "loan_id",
        "customer_id",
        "loan_type",
        "loan_amount",
        "interest_rate",
        "tenure_months",
    }

    missing_customers = (
        required_customer_columns - set(customers.columns)
    )
    missing_loans = required_loan_columns - set(loans.columns)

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
        raise ValueError("Customer IDs cannot be missing")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if loans["loan_id"].isna().any():
        raise ValueError("Loan IDs cannot be missing")

    if not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be unique")

    data = loans.merge(
        customers[
            [
                "customer_id",
                "age",
                "monthly_income",
                "employment_type",
                "city",
            ]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    if data[["age", "monthly_income"]].isna().any().any():
        raise ValueError("Some loans reference unknown customers")

    if not Path(model_path).is_file():
        raise FileNotFoundError(
            f"Trained model not found: {model_path}"
        )

    model = joblib.load(model_path)

    probabilities = model.predict_proba(data[FEATURES])[:, 1]

    results = loans[
        [
            "loan_id",
            "customer_id",
            "loan_type",
            "loan_amount",
        ]
    ].copy()

    results["pd_probability"] = probabilities
    results["pd_pct"] = (probabilities * 100).round(2)

    results["risk_category"] = pd.cut(
        results["pd_probability"],
        bins=[-0.001, 0.30, 0.60, 1.00],
        labels=["Low", "Medium", "High"],
        include_lowest=True,
    )

    return results


def save_pd_report(
    pd_results: pd.DataFrame,
    output_path: str = "reports/pd_scores.csv",
) -> None:
    """Save loan-level PD scores to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    pd_results.to_csv(output, index=False)

    print(f"PD REPORT SAVED: {output}")
