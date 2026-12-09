from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from credit_risk.database.base import Base
from credit_risk.database.models import Customer, Loan
from credit_risk.repositories.loan_repository import (
    get_customer_loans,
    get_portfolio_by_loan_type,
    get_total_customers,
    get_total_loans,
)


@pytest.fixture
def db_session():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    with Session(test_engine) as session:
        session.add_all([
            Customer(
                customer_id="CUST000001",
                age=30,
                monthly_income=50000,
                employment_type="Salaried",
                city="Kathmandu",
            ),
            Customer(
                customer_id="CUST000002",
                age=35,
                monthly_income=80000,
                employment_type="Business",
                city="Pokhara",
            ),
        ])

        session.flush()

        session.add_all([
            Loan(
                loan_id="LOAN000001",
                customer_id="CUST000001",
                loan_amount=500000,
                interest_rate=12,
                tenure_months=36,
                loan_type="Personal",
                origination_date=date(2025, 1, 1),
                outstanding_balance=400000,
                days_past_due=0,
                default_status=0,
            ),
            Loan(
                loan_id="LOAN000002",
                customer_id="CUST000002",
                loan_amount=1000000,
                interest_rate=14,
                tenure_months=60,
                loan_type="Home",
                origination_date=date(2025, 2, 1),
                outstanding_balance=800000,
                days_past_due=120,
                default_status=1,
            ),
        ])

        session.commit()
        yield session

    test_engine.dispose()


def test_total_customers(db_session):
    assert get_total_customers(db_session) == 2


def test_total_loans(db_session):
    assert get_total_loans(db_session) == 2


def test_portfolio_by_loan_type(db_session):
    results = get_portfolio_by_loan_type(db_session)

    assert len(results) == 2

    home = next(
        row for row in results
        if row["loan_type"] == "Home"
    )

    assert home["total_loans"] == 1
    assert home["default_rate"] == 1.0


def test_customer_loan_query(db_session):
    loans = get_customer_loans(
        db_session,
        "CUST000001",
    )

    assert len(loans) == 1
    assert loans[0].loan_id == "LOAN000001"


def test_unknown_customer_has_no_loans(db_session):
    loans = get_customer_loans(
        db_session,
        "UNKNOWN",
    )

    assert loans == []
