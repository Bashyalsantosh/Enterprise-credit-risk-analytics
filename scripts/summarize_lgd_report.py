import pandas as pd

df = pd.read_csv("reports/lgd_estimates.csv")

print("\nLGD SUMMARY")
print(df.groupby("loan_type").agg(
    loans=("loan_id", "count"),
    avg_lgd=("lgd_pct", "mean"),
    avg_recovery=("estimated_recovery_rate", "mean"),
    total_ead=("outstanding_balance", "sum"),
    total_loss=("estimated_loss_amount", "sum"),
).round(2))

print("\nTOTAL PORTFOLIO LOSS")
print(df["estimated_loss_amount"].sum().round(2))

print("\nMISSING VALUES")
print(df.isnull().sum())