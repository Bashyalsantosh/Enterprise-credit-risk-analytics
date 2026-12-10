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