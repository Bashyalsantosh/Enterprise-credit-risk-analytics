from __future__ import annotations

import pandas as pd

from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import brier_score_loss


def compare_pd_calibration(
    model,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict:

    # Original model
    original_pd = model.predict_proba(X_test)[:, 1]

    # Isotonic calibration
    calibrated_model = CalibratedClassifierCV(
        estimator=model,
        method="isotonic",
        cv=3,
    )

    calibrated_model.fit(X_train, y_train)

    calibrated_pd = calibrated_model.predict_proba(X_test)[:, 1]

    original_brier = brier_score_loss(
        y_test,
        original_pd,
    )

    calibrated_brier = brier_score_loss(
        y_test,
        calibrated_pd,
    )

    print("\nPD CALIBRATION COMPARISON")

    print(f"Original Brier Score: {original_brier:.4f}")
    print(f"Calibrated Brier Score: {calibrated_brier:.4f}")

    print(
        "Original Mean PD:",
        round(original_pd.mean() * 100, 2),
        "%",
    )

    print(
        "Calibrated Mean PD:",
        round(calibrated_pd.mean() * 100, 2),
        "%",
    )

    return {
        "calibrated_model": calibrated_model,
        "original_brier": original_brier,
        "calibrated_brier": calibrated_brier,
    }