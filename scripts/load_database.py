import pandas as pd
from sqlalchemy.orm import Session

from credit_risk.database.connection import engine
from credit_risk.database.models import Customer, Loan


def load_customers(session: Session, file_path: str) -> int:
    df = pd.read_csv(file_path)

    required = {
        "customer_id",
        "age",
        "monthly_income",
        "employment_type",
        "city",
    }

    if not required.issubset(df.columns):
        raise ValueError("Customer CSV has missing columns")

    if df["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be missing")

    if df["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs detected")

    records = df.to_dict(orient="records")

    session.add_all(
        Customer(**record) for record in records
    )

    session.flush()
    return len(records)


def load_loans(session: Session, file_path: str) -> int:
    df = pd.read_csv(file_path)

    required = {
        "loan_id",
        "customer_id",
        "loan_amount",
        "interest_rate",
        "tenure_months",
        "loan_type",
        "origination_date",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    }

    if not required.issubset(df.columns):
        raise ValueError("Loan CSV has missing columns")

    if df["loan_id"].isna().any():
        raise ValueError("Loan IDs cannot be missing")

    if df["loan_id"].duplicated().any():
        raise ValueError("Duplicate loan IDs detected")

    df["origination_date"] = pd.to_datetime(
        df["origination_date"],
        errors="raise",
    ).dt.date

    records = df.to_dict(orient="records")

    session.add_all(
        Loan(**record) for record in records
    )

    session.flush()
    return len(records)


def main():
    with Session(engine) as session:
        try:
            customer_count = load_customers(
                session,
                "data/sample/customers.csv",
            )

            loan_count = load_loans(
                session,
                "data/sample/loans.csv",
            )

            session.commit()

            print("DATABASE ETL COMPLETED")
            print("Customers loaded:", customer_count)
            print("Loans loaded:", loan_count)

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":
    main()