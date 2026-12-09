from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from credit_risk.database.base import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(
        String(20), primary_key=True
    )
    age: Mapped[int] = mapped_column(Integer)
    monthly_income: Mapped[float] = mapped_column(Float)
    employment_type: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(50))


class Loan(Base):
    __tablename__ = "loans"

    loan_id: Mapped[str] = mapped_column(
        String(20), primary_key=True
    )
    customer_id: Mapped[str] = mapped_column(
        ForeignKey("customers.customer_id"), index=True
    )
    loan_amount: Mapped[float] = mapped_column(Float)
    interest_rate: Mapped[float] = mapped_column(Float)
    tenure_months: Mapped[int] = mapped_column(Integer)
    loan_type: Mapped[str] = mapped_column(String(30))
    origination_date: Mapped[date] = mapped_column(Date)
    outstanding_balance: Mapped[float] = mapped_column(Float)
    days_past_due: Mapped[int] = mapped_column(Integer)
    default_status: Mapped[int] = mapped_column(Integer)