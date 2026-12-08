
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


# Illustrative recovery assumptions.
# Replace with observed recovery data when available.
RECOVERY_ASSUMPTIONS = {
    "Home": {
        "low": 0.50,
        "high": 0.80,
        "collateral": "Property",
    },
    "Auto": {
        "low": 0.35,
        "high": 0.65,
        "collateral": "Vehicle",
    },
    "Business": {
        "low": 0.20,
        "high": 0.50,
        "collateral": "Business assets",
    },
    "Personal": {
        "low": 0.05,
        "high": 0.25,
        "collateral": "Unsecured",
    },
}


def calculate_lgd(
    loans: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Estimate LGD using illustrative loan-type recovery assumptions.

    Outstanding balance is used as a proxy for EAD in this phase.
    """

    required_columns = {
        "loan_id",
        "loan_type",
        "outstanding_balance",
    }

    missing = required_columns - set(loans.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if loans.empty:
        raise ValueError("Loan dataset cannot be empty")

    if loans["loan_id"].isna().any():
        raise ValueError("Loan IDs cannot be missing")

    if not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be unique")

    if loans["outstanding_balance"].isna().any():
        raise ValueError("Outstanding balances cannot be missing")

    if not loans["outstanding_balance"].ge(0).all():
        raise ValueError("Outstanding balances cannot be negative")

    unknown_types = (
        set(loans["loan_type"].unique())
        - set(RECOVERY_ASSUMPTIONS)
    )

    if unknown_types:
        raise ValueError(
            f"Unsupported loan types: {sorted(unknown_types)}"
        )

    rng = np.random.default_rng(seed)

    results = loans[
        ["loan_id", "loan_type", "outstanding_balance"]
    ].copy()

    results["collateral_type"] = results["loan_type"].map(
        {
            loan_type: assumptions["collateral"]
            for loan_type, assumptions in RECOVERY_ASSUMPTIONS.items()
        }
    )

    recovery_rates = np.zeros(len(results))

    for loan_type, assumptions in RECOVERY_ASSUMPTIONS.items():
        mask = results["loan_type"].eq(loan_type)

        recovery_rates[mask.to_numpy()] = rng.uniform(
            assumptions["low"],
            assumptions["high"],
            size=int(mask.sum()),
        )

    results["estimated_recovery_rate"] = recovery_rates

    results["estimated_lgd"] = (
        1 - results["estimated_recovery_rate"]
    )

    results["estimated_recovery_amount"] = (
        results["outstanding_balance"]
        * results["estimated_recovery_rate"]
    ).round(2)

    results["estimated_loss_amount"] = (
        results["outstanding_balance"]
        * results["estimated_lgd"]
    ).round(2)

    results["lgd_pct"] = (
        results["estimated_lgd"] * 100
    ).round(2)

    return results


def save_lgd_report(
    results: pd.DataFrame,
    output_path: str = "reports/lgd_estimates.csv",
) -> None:
    """Save estimated LGD results."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    results.to_csv(output, index=False)

    print(f"LGD REPORT SAVED: {output}")
