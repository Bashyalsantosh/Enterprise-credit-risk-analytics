import pandas as pd
import pytest

from credit_risk.analytics.eda import (
    generate_eda,
    run_eda,
    validate_loan_data,
)


@pytest.fixture
def loan_data():
    return pd.DataFrame({
        "loan_id": ["L001", "L002", "L003", "L004"],
        "customer_id": ["C001", "C002", "C003", "C004"],
        "loan_type": ["Personal", "Home", "Auto", "Business"],
        "loan_amount": [200000, 1500000, 800000, 500000],
        "interest_rate": [12.0, 10.5, 11.0, 13.0],
        "tenure_months": [36, 120, 60, 48],
        "outstanding_balance": [150000, 1200000, 600000, 300000],
        "days_past_due": [0, 90, 30, 120],
        "default_status": [0, 1, 0, 1],
    })


def test_validates_correct_loan_data(loan_data):
    assert validate_loan_data(loan_data) is None


@pytest.mark.parametrize(
    "column",
    [
        "loan_id", "customer_id", "loan_type", "loan_amount",
        "interest_rate", "tenure_months", "outstanding_balance",
        "days_past_due", "default_status",
    ],
)
def test_rejects_missing_required_column(loan_data, column):
    loan_data = loan_data.drop(columns=[column])
    with pytest.raises(ValueError, match="Missing loan columns"):
        validate_loan_data(loan_data)


def test_rejects_empty_dataset(loan_data):
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_loan_data(loan_data.iloc[0:0])


def test_rejects_missing_loan_id(loan_data):
    loan_data.loc[0, "loan_id"] = None
    with pytest.raises(ValueError, match="Loan IDs cannot be missing"):
        validate_loan_data(loan_data)


def test_rejects_duplicate_loan_ids(loan_data):
    loan_data.loc[1, "loan_id"] = "L001"
    with pytest.raises(ValueError, match="Loan IDs must be unique"):
        validate_loan_data(loan_data)


def test_rejects_missing_customer_id(loan_data):
    loan_data.loc[0, "customer_id"] = None
    with pytest.raises(ValueError, match="Customer IDs cannot be missing"):
        validate_loan_data(loan_data)


@pytest.mark.parametrize(
    "column",
    [
        "loan_amount", "interest_rate", "tenure_months",
        "outstanding_balance", "days_past_due", "default_status",
    ],
)
def test_rejects_missing_numeric_values(loan_data, column):
    loan_data.loc[0, column] = None
    with pytest.raises(
        ValueError,
        match="Required numeric loan fields contain missing values",
    ):
        validate_loan_data(loan_data)


def test_rejects_invalid_default_status(loan_data):
    loan_data.loc[0, "default_status"] = 2
    with pytest.raises(
        ValueError,
        match="Default status must contain only 0 or 1",
    ):
        validate_loan_data(loan_data)


def test_rejects_non_positive_loan_amount(loan_data):
    loan_data.loc[0, "loan_amount"] = 0
    with pytest.raises(ValueError, match="Loan amount must be positive"):
        validate_loan_data(loan_data)


def test_generates_all_four_charts(loan_data, tmp_path):
    output_dir = tmp_path / "eda_output"
    generate_eda(loan_data, output_dir=str(output_dir))

    expected = [
        "loan_type_distribution.png",
        "default_distribution.png",
        "dpd_distribution.png",
        "loan_amount_vs_outstanding.png",
    ]

    for filename in expected:
        chart = output_dir / filename
        assert chart.is_file()
        assert chart.stat().st_size > 0


def test_run_eda_reads_csv_and_generates_charts(
    loan_data, tmp_path, monkeypatch
):
    input_file = tmp_path / "loans.csv"
    loan_data.to_csv(input_file, index=False)
    monkeypatch.chdir(tmp_path)

    run_eda(input_path=str(input_file))

    output_dir = tmp_path / "reports" / "figures"
    assert output_dir.is_dir()
    assert len(list(output_dir.glob("*.png"))) == 4
