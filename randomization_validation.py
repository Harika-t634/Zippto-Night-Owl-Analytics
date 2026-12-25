from pathlib import Path
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
assigned = pd.read_csv(BASE / "experiment_assignment.csv")
customers = pd.read_csv(BASE / "customers.csv")
orders = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
pre = orders[(orders["created_at_ist"] < launch)].copy()

balance = assigned.merge(customers, on="customer_id", how="left")
city_counts = pd.crosstab(balance["city"], balance["experiment_group"])
city_chi = stats.chi2_contingency(city_counts)

pre_counts = pre.groupby("customer_id").size()
balance["pre_orders"] = balance["customer_id"].map(pre_counts).fillna(0)
control = balance.loc[balance["experiment_group"] == "control", "pre_orders"]
treatment = balance.loc[balance["experiment_group"] == "free_delivery", "pre_orders"]
welch = stats.ttest_ind(control, treatment, equal_var=False)

summary = pd.DataFrame([{
    "assigned_users": len(assigned),
    "control_users": (assigned["experiment_group"] == "control").sum(),
    "free_delivery_users": (assigned["experiment_group"] == "free_delivery").sum(),
    "duplicate_assignments": int(assigned["customer_id"].duplicated().sum()),
    "missing_assignments": int(balance["experiment_group"].isna().sum()),
    "city_chi2_p_value": city_chi[1],
    "pre_period_orders_control_mean": control.mean(),
    "pre_period_orders_free_delivery_mean": treatment.mean(),
    "pre_period_orders_welch_p_value": welch.pvalue,
}])
city_counts.reset_index().to_csv(REPORTS / "EXPERIMENT_CITY_BALANCE.csv", index=False)
summary.to_csv(REPORTS / "RANDOMIZATION_VALIDATION.csv", index=False)

report = """# Randomisation validation

## Assigned population
"""
report += summary.to_csv(index=False)
report += """

## City balance
City distributions were compared with a chi-square test. Pre-experiment order counts were compared at the assigned-user level with Welch's t-test.

## Interpretation
These checks assess observed balance only. They do not prove that assignment was generated correctly or eliminate unobserved confounding. Reported p-values should be interpreted cautiously and not as proof of balance/non-balance.
"""
(REPORTS / "RANDOMIZATION_VALIDATION.md").write_text(report)
print(summary.to_string(index=False))
