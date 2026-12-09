
import pandas as pd
import pytest

from credit_risk.analytics.ecl_engine import calculate_ecl


@pytest.fixture
def valid_inputs():
    pd_scores = pd.DataFrame({
        "loan_id": ["L001", "L002"],
        "pd_probability": [0.20, 0.50],
    })

    lgd_estimates = pd.DataFrame({
        "loan_id": ["L001", "L002"],
        "loan_type": ["Personal", "Home"],
        "outstanding_balance": [100000.0, 200000.0],
        "estimated_lgd": [0.40, 0.30],
    })

    return pd_scores, lgd_estimates


def test_calculates_correct_ecl(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    result = calculate_ecl(pd_scores, lgd_estimates)

    row = result.loc[result["loan_id"] == "L001"].iloc[0]

    assert row["ecl"] == 8000.00
    assert len(result) == 2


def test_zero_pd_produces_zero_ecl(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    pd_scores.loc[0, "pd_probability"] = 0.0

    result = calculate_ecl(pd_scores, lgd_estimates)

    assert result.loc[result["loan_id"] == "L001", "ecl"].iloc[0] == 0


def test_zero_lgd_produces_zero_ecl(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    lgd_estimates.loc[0, "estimated_lgd"] = 0.0

    result = calculate_ecl(pd_scores, lgd_estimates)

    assert result.loc[result["loan_id"] == "L001", "ecl"].iloc[0] == 0


def test_rejects_duplicate_pd_loan_ids(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    pd_scores.loc[1, "loan_id"] = "L001"

    with pytest.raises(ValueError, match="Duplicate loan IDs"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_missing_loan_id(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    pd_scores.loc[0, "loan_id"] = None

    with pytest.raises(ValueError, match="missing loan IDs"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_invalid_pd(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    pd_scores.loc[0, "pd_probability"] = 1.5

    with pytest.raises(ValueError, match="PD must be between"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_invalid_lgd(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    lgd_estimates.loc[0, "estimated_lgd"] = -0.1

    with pytest.raises(ValueError, match="LGD must be between"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_negative_ead(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    lgd_estimates.loc[0, "outstanding_balance"] = -1000

    with pytest.raises(ValueError, match="EAD cannot be negative"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_unmatched_loan_ids(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    lgd_estimates.loc[0, "loan_id"] = "L999"

    with pytest.raises(ValueError, match="Unmatched loan IDs"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_missing_ead(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    lgd_estimates.loc[0, "outstanding_balance"] = float("nan")

    with pytest.raises(ValueError, match="non-finite"):
        calculate_ecl(pd_scores, lgd_estimates)


def test_rejects_missing_pd_value(valid_inputs):
    pd_scores, lgd_estimates = valid_inputs
    pd_scores.loc[0, "pd_probability"] = float("nan")

    with pytest.raises(ValueError, match="non-finite"):
        calculate_ecl(pd_scores, lgd_estimates)
