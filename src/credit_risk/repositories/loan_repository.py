from sqlalchemy import func, select
from sqlalchemy.orm import Session

from credit_risk.database.models import Customer, Loan


def get_total_loans(session: Session) -> int:
    statement = select(func.count()).select_from(Loan)
    return session.scalar(statement) or 0


def get_total_customers(session: Session) -> int:
    statement = select(func.count()).select_from(Customer)
    return session.scalar(statement) or 0


def get_portfolio_by_loan_type(session: Session):
    statement = (
        select(
            Loan.loan_type,
            func.count(Loan.loan_id).label("total_loans"),
            func.sum(Loan.loan_amount).label("total_amount"),
            func.sum(Loan.outstanding_balance).label(
                "total_outstanding"
            ),
            func.avg(Loan.default_status).label("default_rate"),
        )
        .group_by(Loan.loan_type)
        .order_by(Loan.loan_type)
    )

    return session.execute(statement).mappings().all()


def get_customer_loans(session: Session, customer_id: str):
    statement = (
        select(Loan)
        .where(Loan.customer_id == customer_id)
        .order_by(Loan.origination_date.desc())
    )

    return session.scalars(statement).all()
