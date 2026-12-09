
import joblib
import pandas as pd
import pytest

from credit_risk.analytics.default_model import train_default_model


@pytest.fixture
def sample_data():
    customers = pd.DataFrame(
        {
            "customer_id": [f"C{i:03d}" for i in range(20)],
            "age": [25 + i for i in range(20)],
            "monthly_income": [30000 + i * 5000 for i in range(20)],
            "employment_type": [
                "Salaried" if i % 2 == 0 else "Business"
                for i in range(20)
            ],
            "city": [
                "Kathmandu" if i % 2 == 0 else "Pokhara"
                for i in range(20)
            ],
        }
    )

    loans = pd.DataFrame(
        {
            "loan_id": [f"L{i:03d}" for i in range(60)],
            "customer_id": [
                f"C{i // 3:03d}" for i in range(60)
            ],
            "loan_type": [
                ["Personal", "Home", "Business"][i % 3]
                for i in range(60)
            ],
            "loan_amount": [
                100000 + i * 10000 for i in range(60)
            ],
            "interest_rate": [
                8.0 + (i % 10) for i in range(60)
            ],
            "tenure_months": [
                12 + (i % 5) * 12 for i in range(60)
            ],
            "default_status": [
                i % 2 for i in range(60)
            ],
        }
    )

    return customers, loans


def test_trains_default_model_and_saves_file(
    sample_data,
    tmp_path,
):
    customers, loans = sample_data
    model_path = tmp_path / "models" / "default_model.joblib"

    result = train_default_model(
        customers,
        loans,
        str(model_path),
    )

    assert model_path.exists()
    assert result["model"] is not None
    assert isinstance(result["accuracy"], float)
    assert isinstance(result["roc_auc"], float)


def test_model_file_can_be_loaded(sample_data, tmp_path):
    customers, loans = sample_data
    model_path = tmp_path / "default_model.joblib"

    train_default_model(customers, loans, str(model_path))

    loaded_model = joblib.load(model_path)

    assert hasattr(loaded_model, "predict")
    assert hasattr(loaded_model, "predict_proba")


def test_evaluation_metrics_are_valid(sample_data, tmp_path):
    customers, loans = sample_data

    result = train_default_model(
        customers,
        loans,
        str(tmp_path / "model.joblib"),
    )

    assert 0 <= result["accuracy"] <= 1
    assert 0 <= result["roc_auc"] <= 1
    assert result["confusion_matrix"].shape == (2, 2)


def test_rejects_missing_customer_columns(sample_data, tmp_path):
    customers, loans = sample_data
    customers = customers.drop(columns=["monthly_income"])

    with pytest.raises(ValueError, match="Customer dataset"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_missing_loan_columns(sample_data, tmp_path):
    customers, loans = sample_data
    loans = loans.drop(columns=["loan_amount"])

    with pytest.raises(ValueError, match="Loan dataset"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_empty_customer_dataset(sample_data, tmp_path):
    customers, loans = sample_data

    with pytest.raises(ValueError, match="cannot be empty"):
        train_default_model(
            customers.iloc[0:0],
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_duplicate_customer_ids(sample_data, tmp_path):
    customers, loans = sample_data
    customers.loc[1, "customer_id"] = customers.loc[0, "customer_id"]

    with pytest.raises(ValueError, match="Customer IDs must be unique"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_duplicate_loan_ids(sample_data, tmp_path):
    customers, loans = sample_data
    loans.loc[1, "loan_id"] = loans.loc[0, "loan_id"]

    with pytest.raises(ValueError, match="Loan IDs"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_invalid_default_status(sample_data, tmp_path):
    customers, loans = sample_data
    loans.loc[0, "default_status"] = 2

    with pytest.raises(ValueError, match="only 0 and 1"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_missing_target(sample_data, tmp_path):
    customers, loans = sample_data
    loans.loc[0, "default_status"] = None

    with pytest.raises(ValueError, match="missing values"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_unknown_customer(sample_data, tmp_path):
    customers, loans = sample_data
    loans.loc[0, "customer_id"] = "UNKNOWN"

    with pytest.raises(ValueError, match="unknown customers"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )


def test_rejects_single_target_class(sample_data, tmp_path):
    customers, loans = sample_data
    loans["default_status"] = 0

    with pytest.raises(ValueError, match="both default classes"):
        train_default_model(
            customers,
            loans,
            str(tmp_path / "model.joblib"),
        )
