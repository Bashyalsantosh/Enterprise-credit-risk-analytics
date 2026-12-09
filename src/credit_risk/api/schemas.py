from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class LoanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    loan_id: str
    customer_id: str
    loan_amount: float
    interest_rate: float
    tenure_months: int
    loan_type: str
    origination_date: date
    outstanding_balance: float
    days_past_due: int
    default_status: int


class LoanListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[LoanResponse]


class ErrorResponse(BaseModel):
    detail: str


class PDPredictionResponse(BaseModel):
    loan_id: str
    customer_id: str
    loan_type: str
    loan_amount: float
    pd_probability: float
    pd_pct: float
    risk_category: str


class PDPredictionListResponse(BaseModel):
    total: int
    model: str
    items: list[PDPredictionResponse]
