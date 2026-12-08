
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
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def train_default_model(
    customers: pd.DataFrame,
    loans: pd.DataFrame,
    model_path: str = "reports/models/default_model.joblib",
) -> dict:
    """Train and evaluate a leakage-aware default prediction model."""

    customer_features = [
        "customer_id",
        "age",
        "monthly_income",
        "employment_type",
        "city",
    ]

    loan_features = [
        "loan_id",
        "customer_id",
        "loan_type",
        "loan_amount",
        "interest_rate",
        "tenure_months",
    ]

    required_customer = set(customer_features)
    required_loan = set(loan_features + ["default_status"])

    if required_customer - set(customers.columns):
        raise ValueError("Customer dataset is missing required columns")

    if required_loan - set(loans.columns):
        raise ValueError("Loan dataset is missing required columns")

    if customers.empty or loans.empty:
        raise ValueError("Datasets cannot be empty")

    if not customers["customer_id"].is_unique:
        raise ValueError("Customer IDs must be unique")

    if not loans["loan_id"].is_unique:
        raise ValueError("Loan IDs must be unique")

    if not loans["default_status"].isin([0, 1]).all():
        raise ValueError("Target must contain only 0 and 1")

    data = loans.merge(
        customers[customer_features],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    if data["age"].isna().any():
        raise ValueError("Some loans have unknown customer records")

    # Exclude identifiers and post-origination risk indicators.
    # In particular, do not use days_past_due or outstanding_balance.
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

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore"),
            ),
        ]
    )

    preprocessing = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric_features),
            ("categorical", categorical_pipeline, categorical_features),
        ]
    )

    classifier = RandomForestClassifier(
        n_estimators=300,
        max_depth=10,
        min_samples_split=10,
        min_samples_leaf=4,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    model = Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            ("classifier", classifier),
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

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(y_test, predictions)
    roc_auc = roc_auc_score(y_test, probabilities)
    matrix = confusion_matrix(y_test, predictions)

    output = Path(model_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output)

    print("\nDEFAULT PREDICTION MODEL")
    print(f"Training records: {len(X_train):,}")
    print(f"Testing records: {len(X_test):,}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"ROC-AUC: {roc_auc:.4f}")

    print("\nCLASSIFICATION REPORT")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Non-default", "Default"],
            zero_division=0,
        )
    )

    print("CONFUSION MATRIX")
    print(matrix)

    print(f"\nMODEL SAVED: {output}")

    return {
        "model": model,
        "accuracy": accuracy,
        "roc_auc": roc_auc,
        "confusion_matrix": matrix,
        "training_records": len(X_train),
        "testing_records": len(X_test),
    }
