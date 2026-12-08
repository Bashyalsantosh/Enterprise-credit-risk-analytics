
import pandas as pd

from credit_risk.analytics.eda import (
    create_eda_summary,
    generate_eda_charts,
    prepare_eda_data,
)


def main():
    customers = pd.read_csv("data/sample/customers.csv")
    loans = pd.read_csv("data/sample/loans.csv")

    data = prepare_eda_data(customers, loans)

    print("\nDATASET OVERVIEW")
    print(f"Customers: {customers['customer_id'].nunique():,}")
    print(f"Loans: {len(data):,}")
    print(f"Missing values: {data.isna().sum().sum():,}")

    summaries = create_eda_summary(data)

    for name, summary in summaries.items():
        print(f"\n{name.upper()} SUMMARY")
        print(summary.to_string(index=False))

        summary.to_csv(
            f"reports/{name}_summary.csv",
            index=False,
        )

    chart_paths = generate_eda_charts(data)

    print("\nCHARTS GENERATED")
    for path in chart_paths:
        print(path)


if __name__ == "__main__":
    main()
