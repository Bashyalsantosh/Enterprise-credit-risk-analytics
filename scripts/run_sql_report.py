from sqlalchemy.orm import Session

from credit_risk.database.connection import engine
from credit_risk.repositories.loan_repository import (
    get_portfolio_by_loan_type,
    get_total_customers,
    get_total_loans,
)


def main():
    with Session(engine) as session:
        print("ENTERPRISE CREDIT RISK - SQL REPORT")
        print("=" * 65)

        print("Total Customers:", get_total_customers(session))
        print("Total Loans:", get_total_loans(session))

        print("\nPORTFOLIO BY LOAN TYPE")
        print("-" * 65)

        for row in get_portfolio_by_loan_type(session):
            print(
                f"{row['loan_type']:<12} "
                f"Loans: {row['total_loans']:<5} "
                f"Amount: {row['total_amount']:,.2f} "
                f"Outstanding: {row['total_outstanding']:,.2f} "
                f"Default Rate: {row['default_rate']:.2%}"
            )


if __name__ == "__main__":
    main()
