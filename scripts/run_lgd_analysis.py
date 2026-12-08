
import pandas as pd

from credit_risk.analytics.lgd_engine import (
    calculate_lgd,
    save_lgd_report,
)


def main():
    loans = pd.read_csv("data/sample/loans.csv")

    results = calculate_lgd(
        loans,
        seed=42,
    )

    save_lgd_report(results)

    print("\nLGD ANALYSIS COMPLETED")
    print("Total loans:", len(results))

    print("\nAVERAGE LGD BY LOAN TYPE")

    summary = (
        results.groupby("loan_type")
        .agg(
            total_loans=("loan_id", "count"),
            average_lgd=("lgd_pct", "mean"),
            average_recovery=("estimated_recovery_rate", "mean"),
            total_exposure=("outstanding_balance", "sum"),
            estimated_loss=("estimated_loss_amount", "sum"),
        )
        .round(2)
    )

    summary["average_recovery"] *= 100

    print(summary)

    print("\nTOP 10 HIGHEST LGD LOANS")

    print(
        results.nlargest(10, "lgd_pct")[
            [
                "loan_id",
                "loan_type",
                "outstanding_balance",
                "lgd_pct",
                "estimated_loss_amount",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
