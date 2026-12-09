import os
import pandas as pd

from credit_risk.analytics.pd_engine import calculate_pd
from credit_risk.api.schemas import (
    LoanListResponse,
    LoanResponse,
    PDPredictionListResponse,
)
@router.get(
    "/analytics/pd/predict",
    response_model=PDPredictionListResponse,
)
def predict_portfolio_pd(
    limit: int = Query(default=100, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    customers = pd.read_sql(
        select(Customer),
        db.connection(),
    )

    loans = pd.read_sql(
        select(Loan)
        .order_by(Loan.loan_id)
        .offset(offset)
        .limit(limit),
        db.connection(),
    )

    if loans.empty:
        return {
            "total": 0,
            "model": "default_model_v2",
            "items": [],
        }

    try:
        predictions = calculate_pd(
            customers=customers,
            loans=loans,
            model_path=os.getenv(
                "PD_MODEL_PATH",
                "/app/reports/models/default_model_v2.joblib",
            ),
        )
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "total": len(predictions),
        "model": "default_model_v2",
        "items": predictions.to_dict(orient="records"),
    }