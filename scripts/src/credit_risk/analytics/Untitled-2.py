
import pandas as pd

from credit_risk.analytics.default_model import train_default_model


def main():
    customers = pd.read_csv("data/sample/customers.csv")
    loans = pd.read_csv("data/sample/loans.csv")

    results = train_default_model(customers, loans)

    print("\nTRAINING COMPLETED")
    print(f"Accuracy: {results['accuracy']:.4f}")
    print(f"ROC-AUC: {results['roc_auc']:.4f}")


if __name__ == "__main__":
    main()
