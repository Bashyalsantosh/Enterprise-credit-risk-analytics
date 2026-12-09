
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_PD_COLUMNS = {
    "loan_id",
    "pd_probability",
}

REQUIRED_LGD_COLUMNS = {
    "loan_id",
    "loan_type",
    "outstanding_balance",
    "estimated_lgd",
}


def calculate_ecl(
    pd_scores: pd.DataFrame,
    lgd_estimates: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate illustrative loan-level expected credit loss."""

    missing_pd = REQUIRED_PD_COLUMNS - set(pd_scores.columns)
    missing_lgd = REQUIRED_LGD_COLUMNS - set(lgd_estimates.columns)

    if missing_pd:
        raise ValueError(f"Missing PD columns: {sorted(missing_pd)}")

    if missing_lgd:
        raise ValueError(f"Missing LGD columns: {sorted(missing_lgd)}")

    if pd_scores.empty or lgd_estimates.empty:
        raise ValueError("Input reports cannot be empty")

    if pd_scores["loan_id"].isna().any():
        raise ValueError("PD report contains missing loan IDs")

    if lgd_estimates["loan_id"].isna().any():
        raise ValueError("LGD report contains missing loan IDs")

    if pd_scores["loan_id"].duplicated().any():
        raise ValueError("Duplicate loan IDs in PD report")

    if lgd_estimates["loan_id"].duplicated().any():
        raise ValueError("Duplicate loan IDs in LGD report")

    pd_data = pd_scores[
        ["loan_id", "pd_probability"]
    ].copy()

    lgd_data = lgd_estimates[
        [
            "loan_id",
            "loan_type",
            "outstanding_balance",
            "estimated_lgd",
        ]
    ].copy()

    pd_data["pd_probability"] = pd.to_numeric(
        pd_data["pd_probability"], errors="raise"
    )

    for column in ["outstanding_balance", "estimated_lgd"]:
        lgd_data[column] = pd.to_numeric(
            lgd_data[column], errors="raise"
        )

    numeric_columns = [
        pd_data["pd_probability"],
        lgd_data["outstanding_balance"],
        lgd_data["estimated_lgd"],
    ]

    for column in numeric_columns:
        if not np.isfinite(column.to_numpy(dtype=float)).all():
            raise ValueError("Numeric inputs contain missing or non-finite values")

    if not pd_data["pd_probability"].between(0, 1).all():
        raise ValueError("PD must be between 0 and 1")

    if not lgd_data["estimated_lgd"].between(0, 1).all():
        raise ValueError("LGD must be between 0 and 1")

    if (lgd_data["outstanding_balance"] < 0).any():
        raise ValueError("EAD cannot be negative")

    if lgd_data["loan_type"].isna().any():
        raise ValueError("LGD report contains missing loan types")

    result = pd_data.merge(
        lgd_data,
        on="loan_id",
        how="outer",
        validate="one_to_one",
        indicator=True,
    )

    unmatched = result["_merge"] != "both"

    if unmatched.any():
        raise ValueError(
            f"Unmatched loan IDs: {int(unmatched.sum())}"
        )

    result = result.drop(columns="_merge")

    result = result.rename(
        columns={"outstanding_balance": "ead"}
    )

    result["ecl"] = (
        result["pd_probability"]
        * result["estimated_lgd"]
        * result["ead"]
    ).round(2)

    result["pd_pct"] = (
        result["pd_probability"] * 100
    ).round(2)

    result["lgd_pct"] = (
        result["estimated_lgd"] * 100
    ).round(2)

    result["ecl_pct_of_ead"] = np.where(
        result["ead"] > 0,
        result["ecl"] / result["ead"] * 100,
        0.0,
    ).round(2)

    return result.sort_values(
        "ecl", ascending=False
    ).reset_index(drop=True)


def save_ecl_report(
    results: pd.DataFrame,
    output_path: str = "reports/ecl_report.csv",
) -> Path:
    """Save loan-level ECL report."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(path, index=False)

    return path
