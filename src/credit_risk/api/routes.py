from pathlib import Path

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from credit_risk.api.schemas import (
    LoanListResponse,
    LoanResponse,
    PDPredictionListResponse,
)
from credit_risk.database.connection import get_db
from credit_risk.database.models import Customer, Loan
from credit_risk.analytics.pd_engine import calculate_pd

router = APIRouter(prefix="/api/v1", tags=["Credit Risk API"])


@router.get("/loans", response_model=LoanListResponse)
def list_loans(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    loan_type: str | None = Query(default=None, min_length=1),
    customer_id: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
):
    filters = []

    if loan_type:
        filters.append(Loan.loan_type == loan_type)

    if customer_id:
        filters.append(Loan.customer_id == customer_id)

    total_statement = (
        select(func.count()).select_from(Loan).where(*filters)
    )
    total = db.scalar(total_statement) or 0

    statement = (
        select(Loan)
        .where(*filters)
        .order_by(Loan.loan_id)
        .offset(offset)
        .limit(limit)
    )

    loans = db.scalars(statement).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": loans,
    }


@router.get("/loans/{loan_id}", response_model=LoanResponse)
def get_loan(
    loan_id: str,
    db: Session = Depends(get_db),
):
    loan = db.get(Loan, loan_id)

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail=f"Loan {loan_id} not found",
        )

    return loan


@router.get(
    "/customers/{customer_id}/loans",
    response_model=list[LoanResponse],
)
def get_customer_loans(
    customer_id: str,
    db: Session = Depends(get_db),
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail=f"Customer {customer_id} not found",
        )

    statement = (
        select(Loan)
        .where(Loan.customer_id == customer_id)
        .order_by(Loan.origination_date.desc())
    )

    return db.scalars(statement).all()


@router.post(
    "/analytics/pd/predict",
    response_model=PDPredictionListResponse,
)
def predict_probability_of_default(
    db: Session = Depends(get_db),
):
    """Generate model-estimated PD scores for all database loans."""

    customers = db.scalars(select(Customer)).all()
    loans = db.scalars(select(Loan)).all()

    if not customers or not loans:
        raise HTTPException(
            status_code=404,
            detail="Customer or loan data not available",
        )

    customer_data = pd.DataFrame([
        {
            "customer_id": item.customer_id,
            "age": item.age,
            "monthly_income": item.monthly_income,
            "employment_type": item.employment_type,
            "city": item.city,
        }
        for item in customers
    ])

    loan_data = pd.DataFrame([
        {
            "loan_id": item.loan_id,
            "customer_id": item.customer_id,
            "loan_type": item.loan_type,
            "loan_amount": item.loan_amount,
            "interest_rate": item.interest_rate,
            "tenure_months": item.tenure_months,
        }
        for item in loans
    ])

    model_path = (
        Path.cwd() / "reports" / "models" / "default_model_v2.joblib"
    )

    try:
        predictions = calculate_pd(
            customers=customer_data,
            loans=loan_data,
            model_path=str(model_path),
        )
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="PD prediction model is unavailable",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return {
        "total": len(predictions),
        "model": "default_model_v2.joblib",
        "items": predictions.to_dict(orient="records"),
    }
