import pandas as pd
import pytest

from credit_risk.data.loan_generator import generate_loans


@pytest.fixture
def customers():
    return pd.DataFrame({
        "customer_id": ["C001", "C002", "C003", "C004"],
        "age": [25, 35, 45, 55],
        "monthly_income": [30000, 50000, 80000, 120000],
        "employment_type": [
            "Salaried",
            "Self-employed",
            "Business",
            "Salaried",
        ],
    })


def test_generates_expected_loan_count(customers):
    loans = generate_loans(customers, count=100)

    assert len(loans) == 100


def test_generates_unique_loan_ids(customers):
    loans = generate_loans(customers, count=100)

    assert loans["loan_id"].is_unique


def test_uses_only_existing_customer_ids(customers):
    loans = generate_loans(customers, count=100)

    assert loans["customer_id"].isin(
        customers["customer_id"]
    ).all()


def test_generates_expected_columns(customers):
    loans = generate_loans(customers, count=10)

    expected = {
        "loan_id",
        "customer_id",
        "loan_amount",
        "interest_rate",
        "tenure_months",
        "loan_type",
        "origination_date",
        "outstanding_balance",
        "days_past_due",
        "default_status",
    }

    assert set(loans.columns) == expected


def test_same_seed_generates_same_data(customers):
    first = generate_loans(customers, count=100, seed=42)
    second = generate_loans(customers, count=100, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_loan_amount_is_within_valid_range(customers):
    loans = generate_loans(customers, count=500)

    assert loans["loan_amount"].between(
        50000, 5000000
    ).all()


def test_interest_rate_is_within_valid_range(customers):
    loans = generate_loans(customers, count=500)

    assert loans["interest_rate"].between(7, 20).all()


def test_default_status_contains_only_binary_values(customers):
    loans = generate_loans(customers, count=500)

    assert loans["default_status"].isin([0, 1]).all()


def test_dpd_matches_simulated_default_outcome(customers):
    loans = generate_loans(customers, count=500)

    defaulted = loans["default_status"] == 1
    non_defaulted = loans["default_status"] == 0

    assert loans.loc[
        defaulted, "days_past_due"
    ].isin([90, 120, 150]).all()

    assert loans.loc[
        non_defaulted, "days_past_due"
    ].isin([0, 15, 30, 60]).all()


def test_outstanding_balance_does_not_exceed_loan_amount(customers):
    loans = generate_loans(customers, count=500)

    assert (
        loans["outstanding_balance"] <= loans["loan_amount"]
    ).all()

    assert (loans["outstanding_balance"] > 0).all()


def test_rejects_missing_required_column(customers):
    customers = customers.drop(columns=["monthly_income"])

    with pytest.raises(ValueError, match="Missing customer columns"):
        generate_loans(customers, count=10)


def test_rejects_empty_customers():
    customers = pd.DataFrame(columns=[
        "customer_id",
        "age",
        "monthly_income",
        "employment_type",
    ])

    with pytest.raises(ValueError, match="cannot be empty"):
        generate_loans(customers)


@pytest.mark.parametrize("count", [0, -1])
def test_rejects_non_positive_loan_count(customers, count):
    with pytest.raises(ValueError, match="greater than zero"):
        generate_loans(customers, count=count)


def test_rejects_missing_customer_ids(customers):
    customers.loc[0, "customer_id"] = None

    with pytest.raises(ValueError, match="cannot contain missing"):
        generate_loans(customers, count=10)


def test_rejects_duplicate_customer_ids(customers):
    customers.loc[1, "customer_id"] = "C001"

    with pytest.raises(ValueError, match="must be unique"):
        generate_loans(customers, count=10)


@pytest.mark.parametrize("income", [0, -1000, float("nan")])
def test_rejects_invalid_monthly_income(customers, income):
    customers.loc[0, "monthly_income"] = income

    with pytest.raises(ValueError, match="income must be positive"):
        generate_loans(customers, count=10)
