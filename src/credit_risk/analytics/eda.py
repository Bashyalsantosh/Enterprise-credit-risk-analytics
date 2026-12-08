
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def validate_loan_data(loans: pd.DataFrame) -> None:
    """Validate loan data before exploratory analysis."""

    loan_columns = {
        "loan_id",
        "customer_id",
        "loan_type",
        "loan_amount",
        "interest_rate",
        "tenure_months",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    }

    missing_columns = loan_columns - set(loans.columns)

    if missing_columns:
        raise ValueError(
            f"Missing loan columns: {sorted(missing_columns)}"
        )

    if loans.empty:
        raise ValueError("Loan dataset cannot be empty")

    if loans["loan_id"].isna().any():
        raise ValueError("Loan IDs cannot be missing")

    if not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be unique")

    if loans["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be missing")

    numeric_columns = [
        "loan_amount",
        "interest_rate",
        "tenure_months",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    ]

    if loans[numeric_columns].isna().any().any():
        raise ValueError(
            "Required numeric loan fields contain missing values"
        )

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError(
            "Default status must contain only 0 or 1"
        )

    if (loans["loan_amount"] <= 0).any():
        raise ValueError("Loan amount must be positive")


def generate_eda(
    loans: pd.DataFrame,
    output_dir: str = "reports/figures",
) -> None:
    """Generate exploratory data analysis charts."""

    validate_loan_data(loans)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 1. Loan type distribution
    loan_counts = loans["loan_type"].value_counts()

    plt.figure(figsize=(9, 5))
    loan_counts.plot(kind="bar")
    plt.title("Loan Type Distribution")
    plt.xlabel("Loan Type")
    plt.ylabel("Number of Loans")
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.savefig(
        output_path / "loan_type_distribution.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    # 2. Default distribution
    default_counts = loans["default_status"].value_counts()

    plt.figure(figsize=(7, 5))
    default_counts.plot(kind="bar")
    plt.title("Default Distribution")
    plt.xlabel("Default Status (0 = No, 1 = Yes)")
    plt.ylabel("Number of Loans")
    plt.tight_layout()

    plt.savefig(
        output_path / "default_distribution.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    # 3. Days past due distribution
    plt.figure(figsize=(9, 5))
    loans["days_past_due"].hist(bins=30)
    plt.title("Days Past Due Distribution")
    plt.xlabel("Days Past Due")
    plt.ylabel("Frequency")
    plt.tight_layout()

    plt.savefig(
        output_path / "dpd_distribution.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    # 4. Income vs loan amount is not available in loans alone.
    # Generate outstanding balance vs loan amount instead.
    plt.figure(figsize=(9, 5))
    plt.scatter(
        loans["loan_amount"],
        loans["outstanding_balance"],
        alpha=0.5,
    )
    plt.title("Loan Amount vs Outstanding Balance")
    plt.xlabel("Loan Amount")
    plt.ylabel("Outstanding Balance")
    plt.tight_layout()

    plt.savefig(
        output_path / "loan_amount_vs_outstanding.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    print("EDA CHARTS GENERATED")

    for chart in [
        "loan_type_distribution.png",
        "default_distribution.png",
        "dpd_distribution.png",
        "loan_amount_vs_outstanding.png",
    ]:
        print(f"{output_path / chart}")


def run_eda(
    input_path: str = "data/sample/loans.csv",
) -> None:
    """Load loan data and generate EDA charts."""

    loans = pd.read_csv(input_path)
    generate_eda(loans)


if __name__ == "__main__":
    run_eda()
