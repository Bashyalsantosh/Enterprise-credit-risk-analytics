
from pathlib import Path

from credit_risk.data.customer_generator import generate_customers
from credit_risk.data.loan_generator import generate_loans


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "sample"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    customers = generate_customers(
        count=1000,
        seed=42,
    )

    loans = generate_loans(
        customers=customers,
        count=5000,
        seed=42,
    )

    customers.to_csv(
        OUTPUT_DIR / "customers.csv",
        index=False,
    )

    loans.to_csv(
        OUTPUT_DIR / "loans.csv",
        index=False,
    )

    print("SAMPLE DATA EXPORT SUCCESSFUL")
    print(f"Customers exported: {len(customers)}")
    print(f"Loans exported: {len(loans)}")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
