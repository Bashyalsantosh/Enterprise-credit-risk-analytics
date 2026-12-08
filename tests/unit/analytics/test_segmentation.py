
import pandas as pd
import pytest

from credit_risk.analytics.segmentation import (
    analyze_by_city,
    analyze_by_loan_type,
)


@pytest.fixture
def customers():
    return pd.DataFrame({
        "customer_id": ["C001", "C002", "C003"],
        "city": ["Kathmandu", "Pokhara", "Kathmandu"],
    })


@pytest.fixture
def loans():
    return pd.DataFrame({
        "loan_id": ["L001", "L002", "L003"],
        "customer_id": ["C001", "C002", "C003"],
        "loan_type": ["Home", "Personal", "Home"],
        "loan_amount": [500000, 200000, 300000],
        "outstanding_balance": [400000, 150000, 250000],
        "days_past_due": [0, 90, 120],
        "default_status": [0, 1, 1],
    })


def test_loan_type_group_count(loans):
    result = analyze_by_loan_type(loans)
    assert len(result) == 2


def test_loan_type_total_loans(loans):
    result = analyze_by_loan_type(loans)
    assert result["total_loans"].sum() == 3


def test_loan_type_default_rate(loans):
    result = analyze_by_loan_type(loans)
    home = result.loc[result["loan_type"] == "Home"].iloc[0]
    assert home["default_rate_pct"] == pytest.approx(50.0)


def test_city_group_count(customers, loans):
    result = analyze_by_city(customers, loans)
    assert len(result) == 2


def test_city_total_loan_count(customers, loans):
    result = analyze_by_city(customers, loans)
    assert result["total_loans"].sum() == 3


def test_city_outstanding_balance(customers, loans):
    result = analyze_by_city(customers, loans)
    kathmandu = result.loc[
        result["city"] == "Kathmandu"
    ].iloc[0]

    assert kathmandu["total_outstanding"] == 650000


def test_rejects_unknown_customer(customers, loans):
    loans.loc[0, "customer_id"] = "UNKNOWN"

    with pytest.raises(ValueError):
        analyze_by_city(customers, loans)
