
from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def train_default_model(
    customers: pd.DataFrame,
    loans: pd.DataFrame,
    model_path: str = "reports/models/default_model_v2.joblib",
) -> dict:
    """Train and evaluate a leakage-aware default prediction model."""

    required_customers = {
        "customer_id", "age", "monthly_income",
        "employment_type", "city",
    }

    required_loans = {
        "loan_id", "customer_id", "loan_type",
        "loan_amount", "interest_rate",
        "tenure_months", "default_status",
    }

    if required_customers - set(customers.columns):
        raise ValueError("Customer dataset is missing required columns")

    if required_loans - set(loans.columns):
        raise ValueError("Loan dataset is missing required columns")

    if customers.empty or loans.empty:
        raise ValueError("Datasets cannot be empty")

    if customers["customer_id"].isna().any():
        raise ValueError("Customer IDs cannot be missing")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if loans["loan_id"].isna().any() or not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be present and unique")

    if loans["default_status"].isna().any():
        raise ValueError("Target cannot contain missing values")

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError("Target must contain only 0 and 1")

    data = loans.merge(
        customers[
            [
                "customer_id",
                "age",
                "monthly_income",
                "employment_type",
                "city",
            ]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    if data["age"].isna().any():
        raise ValueError("Some loans reference unknown customers")

    features = [
        "age",
        "monthly_income",
        "employment_type",
        "city",
        "loan_type",
        "loan_amount",
        "interest_rate",
        "tenure_months",
    ]

    X = data[features]
    y = data["default_status"].astype(int)

    if y.nunique() != 2:
        raise ValueError("Training requires both default classes")

    numeric_features = [
        "age",
        "monthly_income",
        "loan_amount",
        "interest_rate",
        "tenure_months",
    ]

    categorical_features = [
        "employment_type",
        "city",
        "loan_type",
    ]

    preprocessing = ColumnTransformer(
        transformers=[
            (
                "numeric",
                SimpleImputer(strategy="median"),
                numeric_features,
            ),
            (
                "categorical",
                Pipeline(
                    steps=[
                        (
                            "imputer",
                            SimpleImputer(strategy="most_frequent"),
                        ),
                        (
                            "encoder",
                            OneHotEncoder(handle_unknown="ignore"),
                        ),
                    ]
                ),
                categorical_features,
            ),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=300,
                    max_depth=10,
                    min_samples_split=10,
                    min_samples_leaf=4,
                    class_weight="balanced",
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    model.fit(X_train, y_train)

    # Probability scores
    probabilities = model.predict_proba(X_test)[:, 1]

    # Default threshold
    predictions = (probabilities >= 0.50).astype(int)

    # Evaluation
    accuracy = accuracy_score(y_test, predictions)
    auc = roc_auc_score(y_test, probabilities)
    matrix = confusion_matrix(y_test, predictions)

    print("\nDEFAULT PREDICTION RESULTS")
    print(f"Training records: {len(X_train):,}")
    print(f"Testing records: {len(X_test):,}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"ROC-AUC: {auc:.4f}")

    print("\nCLASSIFICATION REPORT")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Non-default", "Default"],
            zero_division=0,
        )
    )

    print("\nCONFUSION MATRIX")
    print(matrix)

    # Threshold analysis
    print("\nTHRESHOLD ANALYSIS")

    for threshold in [0.30, 0.40, 0.50, 0.60]:
        threshold_predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_test,
            threshold_predictions,
            zero_division=0,
        )

        recall = recall_score(
            y_test,
            threshold_predictions,
            zero_division=0,
        )

        f1 = f1_score(
            y_test,
            threshold_predictions,
            zero_division=0,
        )

        print(
            f"Threshold={threshold:.2f} | "
            f"Precision={precision:.4f} | "
            f"Recall={recall:.4f} | "
            f"F1={f1:.4f}"
        )

    # Save model separately from v1
    output = Path(model_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output)

    print(f"\nMODEL SAVED: {output}")

    return {
        "model": model,
        "accuracy": accuracy,
        "roc_auc": auc,
        "confusion_matrix": matrix,
    }
