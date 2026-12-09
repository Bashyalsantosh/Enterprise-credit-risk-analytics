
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

    report_path = save_ecl_report(results)

    print("\nECL ANALYSIS COMPLETED")
    print("Total loans:", len(results))
    print("Total ECL:", round(results["ecl"].sum(), 2))
    print("Average ECL:", round(results["ecl"].mean(), 2))

    print("\nECL BY LOAN TYPE")

    summary = (
        results.groupby("loan_type")
        .agg(
            total_loans=("loan_id", "count"),
            total_ead=("ead", "sum"),
            total_ecl=("ecl", "sum"),
            average_pd=("pd_probability", "mean"),
        )
    )

    summary["ecl_pct_of_ead"] = (
        summary["total_ecl"] / summary["total_ead"] * 100
    ).round(2)

    print(summary.round(2).to_string())

    print("\nTOP 10 ECL LOANS")
    print(
        results[
            ["loan_id", "loan_type", "ead", "pd_pct", "lgd_pct", "ecl"]
        ].head(10).to_string(index=False)
    )

    print("\nREPORT SAVED:", report_path)


if __name__ == "__main__":
    main()
