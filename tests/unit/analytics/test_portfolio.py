
import pandas as pd
import pytest

from credit_risk.analytics.portfolio import (
    calculate_portfolio_metrics,
)


@pytest.fixture
def sample_loans():
    return pd.DataFrame(
        {
            "loan_id": ["L001", "L002", "L003", "L004"],
            "loan_amount": [100000, 200000, 300000, 400000],
            "outstanding_balance": [80000, 150000, 250000, 300000],
            "days_past_due": [0, 30, 90, 120],
            "default_status": [0, 0, 1, 1],
        }
    )


def test_calculates_total_loans(sample_loans):
    metrics = calculate_portfolio_metrics(sample_loans)
    assert metrics["total_loans"] == 4


def test_calculates_total_exposure(sample_loans):
    metrics = calculate_portfolio_metrics(sample_loans)
    assert metrics["total_exposure"] == 1000000.0


def test_calculates_default_rate(sample_loans):
    metrics = calculate_portfolio_metrics(sample_loans)
    assert metrics["default_rate_pct"] == 50.0


def test_calculates_npl_count(sample_loans):
    metrics = calculate_portfolio_metrics(sample_loans)
    assert metrics["npl_count"] == 2


def test_calculates_npl_ratio_by_balance(sample_loans):
    metrics = calculate_portfolio_metrics(sample_loans)

    # NPL balance = 250000 + 300000
    # Total outstanding = 780000
    expected = (550000 / 780000) * 100

    assert metrics["npl_ratio_pct"] == pytest.approx(expected)


def test_rejects_empty_portfolio():
    empty = pd.DataFrame()

    with pytest.raises(ValueError):
        calculate_portfolio_metrics(empty)


def test_rejects_duplicate_loan_ids(sample_loans):
    sample_loans.loc[1, "loan_id"] = "L001"

    with pytest.raises(ValueError):
        calculate_portfolio_metrics(sample_loans)


def test_rejects_invalid_default_status(sample_loans):
    sample_loans.loc[0, "default_status"] = 2

    with pytest.raises(ValueError):
        calculate_portfolio_metrics(sample_loans)
