
import pandas as pd

from credit_risk.analytics.ecl_engine import (
    calculate_ecl,
    save_ecl_report,
)


def main():
    pd_scores = pd.read_csv("reports/pd_scores.csv")
    lgd_estimates = pd.read_csv("reports/lgd_estimates.csv")

    results = calculate_ecl(
        pd_scores,
        lgd_estimates,
    )

    save_ecl_report(results)

    print("\nECL SUMMARY")
    print("Total loans:", len(results))
    print(f"Total EAD: NPR {results['ead'].sum():,.2f}")
    print(f"Total ECL: NPR {results['ecl'].sum():,.2f}")
    print(f"Average ECL: NPR {results['ecl'].mean():,.2f}")

    print("\nECL BY LOAN TYPE")

    summary = results.groupby("loan_type").agg(
        loans=("loan_id", "count"),
        total_ead=("ead", "sum"),
        average_pd=("pd_pct", "mean"),
        average_lgd=("lgd_pct", "mean"),
        total_ecl=("ecl", "sum"),
    ).round(2)

    print(summary.to_string())

    print("\nTOP 10 HIGH ECL LOANS")

    print(
        results[
            [
                "loan_id",
                "loan_type",
                "ead",
                "pd_pct",
                "lgd_pct",
                "ecl",
            ]
        ].head(10).to_string(index=False)
    )


if __name__ == "__main__":
    main()
