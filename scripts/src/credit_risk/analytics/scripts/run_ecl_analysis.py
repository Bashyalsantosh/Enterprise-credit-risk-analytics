
import pandas as pd

from credit_risk.analytics.ecl_engine import (
    calculate_ecl,
    save_ecl_report,
)


def main() -> None:
    pd_scores = pd.read_csv("reports/pd_scores.csv")
    lgd_estimates = pd.read_csv("reports/lgd_estimates.csv")

    ecl_results = calculate_ecl(
        pd_scores=pd_scores,
        lgd_estimates=lgd_estimates,
    )

    save_ecl_report(ecl_results)

    print("\nECL SUMMARY")
    print(f"Total loans: {len(ecl_results)}")
    print(
        "Total EAD: NPR "
        f"{ecl_results['ead'].sum():,.2f}"
    )
    print(
        "Total ECL: NPR "
        f"{ecl_results['ecl'].sum():,.2f}"
    )
    print(
        "Average ECL: NPR "
        f"{ecl_results['ecl'].mean():,.2f}"
    )

    print("\nECL BY LOAN TYPE")
    summary = ecl_results.groupby("loan_type").agg(
        loans=("loan_id", "count"),
        total_ead=("ead", "sum"),
        average_pd=("pd_pct", "mean"),
        average_lgd=("lgd_pct", "mean"),
        total_ecl=("ecl", "sum"),
    ).round(2)

    print(summary.to_string())

    print("\nTOP 10 HIGH ECL LOANS")
    print(
        ecl_results[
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
