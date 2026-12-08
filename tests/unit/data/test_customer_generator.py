
import pandas as pd
import pytest

from credit_risk.data.customer_generator import generate_customers


def test_generates_expected_customer_count():
    customers = generate_customers(count=1000)

    assert len(customers) == 1000


def test_customer_ids_are_unique():
    customers = generate_customers()

    assert customers["customer_id"].is_unique


def test_customer_data_has_no_missing_values():
    customers = generate_customers()

    assert customers.isna().sum().sum() == 0


def test_customer_age_is_valid():
    customers = generate_customers()

    assert customers["age"].between(21, 65).all()


def test_generation_is_reproducible():
    first = generate_customers(count=100, seed=42)
    second = generate_customers(count=100, seed=42)

    pd.testing.assert_frame_equal(first, second)


def test_rejects_invalid_customer_count():
    with pytest.raises(ValueError):
        generate_customers(count=0)
