
import pandas as pd

customers = pd.read_csv("data/sample/customers.csv")
loans = pd.read_csv("data/sample/loans.csv")

data = loans.merge(
    customers,
    on="customer_id",
    how="left",
    validate="many_to_one",
)

print("\nTARGET DISTRIBUTION")
print(data["default_status"].value_counts())
print(
    data["default_status"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nDEFAULT RATE BY LOAN TYPE")
print(
    data.groupby("loan_type")["default_status"]
    .mean()
    .mul(100)
    .round(2)
)

print("\nDEFAULT RATE BY EMPLOYMENT")
print(
    data.groupby("employment_type")["default_status"]
    .mean()
    .mul(100)
    .round(2)
)

print("\nDEFAULT RATE BY CITY")
print(
    data.groupby("city")["default_status"]
    .mean()
    .mul(100)
    .round(2)
)

print("\nNUMERIC FEATURE CORRELATION")
numeric_columns = [
    "age",
    "monthly_income",
    "loan_amount",
    "interest_rate",
    "tenure_months",
    "default_status",
]

print(
    data[numeric_columns]
    .corr()["default_status"]
    .sort_values(ascending=False)
)

print("\nDPD AND DEFAULT VALIDATION")
print(
    pd.crosstab(
        data["days_past_due"] >= 90,
        data["default_status"],
        rownames=["DPD >= 90"],
        colnames=["Default Status"],
    )
)
