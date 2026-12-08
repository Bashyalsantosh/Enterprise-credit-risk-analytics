
from pathlib import Path

import pandas as pd


def calculate_ecl(
    pd_scores: pd.DataFrame,
    lgd_estimates: pd.DataFrame,
) -> pd.DataFrame:

    pd_required = {"loan_id", "pd_probability"}
    lgd_required = {
        "loan_id",
        "loan_type",
        "outstanding_balance",
        "estimated_lgd",
    }

    if not pd_required.issubset(pd_scores.columns):
        raise ValueError("PD report is missing required columns")

    if not lgd_required.issubset(lgd_estimates.columns):
        raise ValueError("LGD report is missing required columns")

    if pd_scores.empty or lgd_estimates.empty:
        raise ValueError("Input reports cannot be empty")

    if pd_scores["loan_id"].isna().any():
        raise ValueError("PD report contains missing loan IDs")

    if lgd_estimates["loan_id"].isna().any():
        raise ValueError("LGD report contains missing loan IDs")

    if not pd_scores["loan_id"].is_unique:
        raise ValueError("Duplicate loan IDs in PD report")

    if not lgd_estimates["loan_id"].is_unique:
        raise ValueError("Duplicate loan IDs in LGD report")

    pd_data = pd_scores[["loan_id", "pd_probability"]].copy()

    lgd_data = lgd_estimates[
        [
            "loan_id",
            "loan_type",
            "outstanding_balance",
            "estimated_lgd",
        ]
    ].copy()

    pd_data["pd_probability"] = pd.to_numeric(
        pd_data["pd_probability"], errors="coerce"
    )
    lgd_data["estimated_lgd"] = pd.to_numeric(
        lgd_data["estimated_lgd"], errors="coerce"
    )
    lgd_data["outstanding_balance"] = pd.to_numeric(
        lgd_data["outstanding_balance"], errors="coerce"
    )

    if pd_data["pd_probability"].isna().any():
        raise ValueError("Invalid PD values")

    if not pd_data["pd_probability"].between(0, 1).all():
        raise ValueError("PD must be between 0 and 1")

    if lgd_data[["estimated_lgd", "outstanding_balance"]].isna().any().any():
        raise ValueError("Invalid LGD or EAD values")

    if not lgd_data["estimated_lgd"].between(0, 1).all():
        raise ValueError("LGD must be between 0 and 1")

    if (lgd_data["outstanding_balance"] < 0).any():
        raise ValueError("EAD cannot be negative")

    results = pd_data.merge(
        lgd_data,
        on="loan_id",
        how="outer",
        validate="one_to_one",
        indicator=True,
    )

    if not results["_merge"].eq("both").all():
        raise ValueError("PD and LGD loan IDs do not match")

    results = results.drop(columns="_merge")
    results = results.rename(
        columns={"outstanding_balance": "ead"}
    )

    results["ecl"] = (
        results["pd_probability"]
        * results["estimated_lgd"]
        * results["ead"]
    ).round(2)

    results["pd_pct"] = (
        results["pd_probability"] * 100
    ).round(2)

    results["lgd_pct"] = (
        results["estimated_lgd"] * 100
    ).round(2)

    results["ecl_pct_of_ead"] = (
        results["ecl"] / results["ead"].where(results["ead"] != 0)
        * 100
    ).fillna(0).round(2)

    return results.sort_values(
        "ecl", ascending=False
    ).reset_index(drop=True)


def save_ecl_report(
    results: pd.DataFrame,
    output_path: str = "reports/ecl_report.csv",
) -> None:

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    results.to_csv(path, index=False)

    print(f"ECL REPORT SAVED: {path}")
