
import pandas as pd

from credit_risk.analytics.pd_engine import (
    calculate_pd,
    save_pd_report,
)


def main():
    customers = pd.read_csv("data/sample/customers.csv")
    loans = pd.read_csv("data/sample/loans.csv")

    results = calculate_pd(customers, loans)

    save_pd_report(results)

    print("\nPD ANALYSIS COMPLETED")
    print("Total loans:", len(results))

    print("\nRISK CATEGORY DISTRIBUTION")
    print(
        results["risk_category"]
        .value_counts()
        .sort_index()
    )

    print("\nAVERAGE PD BY LOAN TYPE")
    print(
        results.groupby("loan_type", observed=True)["pd_pct"]
        .mean()
        .round(2)
    )

    print("\nTOP 10 HIGHEST PD LOANS")
    print(
        results.nlargest(10, "pd_pct")[
            ["loan_id", "loan_type", "loan_amount", "pd_pct", "risk_category"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
