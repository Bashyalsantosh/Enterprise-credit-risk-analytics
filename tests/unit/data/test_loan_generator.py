
import pandas as pd
import pytest

from credit_risk.data.customer_generator import generate_customers
from credit_risk.data.loan_generator import generate_loans


@pytest.fixture
def customers():
    return generate_customers(count=1000, seed=42)


def test_generates_expected_loan_count(customers):
    loans = generate_loans(customers, count=5000)

    assert len(loans) == 5000


def test_loan_ids_are_unique(customers):
    loans = generate_loans(customers)

    assert loans["loan_id"].is_unique


def test_customer_references_are_valid(customers):
    loans = generate_loans(customers)

    assert loans["customer_id"].isin(
        customers["customer_id"]
    ).all()


def test_loan_data_has_no_missing_values(customers):
    loans = generate_loans(customers)

    assert loans.isna().sum().sum() == 0


def test_loan_amounts_are_positive(customers):
    loans = generate_loans(customers)

    assert loans["loan_amount"].gt(0).all()


def test_default_status_matches_dpd(customers):
    loans = generate_loans(customers)

    expected = (loans["days_past_due"] >= 90).astype(int)

    assert loans["default_status"].equals(expected)


def test_generation_is_reproducible(customers):
    first = generate_loans(customers, count=100, seed=42)
    second = generate_loans(customers, count=100, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_rejects_empty_customers():
    empty_customers = pd.DataFrame(
        columns=["customer_id"]
    )

    with pytest.raises(ValueError):
        generate_loans(empty_customers)


def test_rejects_invalid_loan_count(customers):
    with pytest.raises(ValueError):
        generate_loans(customers, count=0)
