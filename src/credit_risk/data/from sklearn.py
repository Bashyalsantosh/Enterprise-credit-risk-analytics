from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
)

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