from sqlalchemy import func, select
from sqlalchemy.orm import Session

from credit_risk.database.connection import engine
from credit_risk.database.models import Customer, Loan


def main():
    with Session(engine) as session:
        orphan_query = (
            select(func.count())
            .select_from(Loan)
            .outerjoin(
                Customer,
                Loan.customer_id == Customer.customer_id,
            )
            .where(Customer.customer_id.is_(None))
        )

        orphan_count = session.scalar(orphan_query)

        unique_query = select(
            func.count(func.distinct(Loan.loan_id))
        )

        unique_count = session.scalar(unique_query)

        total_loans = session.scalar(
            select(func.count()).select_from(Loan)
        )

        total_customers = session.scalar(
            select(func.count()).select_from(Customer)
        )

        print("DATABASE INTEGRITY REPORT")
        print("Total customers:", total_customers)
        print("Total loans:", total_loans)
        print("Orphan loans:", orphan_count)
        print("Unique loans:", unique_count)

        if orphan_count != 0:
            raise SystemExit("FAILED: Orphan loans detected")

        if unique_count != total_loans:
            raise SystemExit("FAILED: Duplicate loan IDs detected")

        print("RESULT: DATABASE INTEGRITY PASSED")


if __name__ == "__main__":
    main()
