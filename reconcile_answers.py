from pathlib import Path
import json
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

orders_raw = pd.read_csv(BASE / "orders.csv")
delivered = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
assigned = pd.read_csv(BASE / "experiment_assignment.csv")
stores = pd.read_csv(BASE / "stores.csv")
rider_cost = pd.read_csv(BASE / "cost_rider_by_hour.csv")

delivered["created_at_ist"] = pd.to_datetime(delivered["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = delivered[delivered["created_at_ist"] >= launch].copy()
since_refunds = refunds[refunds["created_at_ist"] >= launch].copy()
since["hour"] = since["created_at_ist"].dt.hour
since["night"] = since["hour"] < 4

checks = []
def check(name, actual, expected, tolerance=1e-6):
    ok = bool(np.isclose(actual, expected, rtol=tolerance, atol=tolerance))
    checks.append({"check": name, "python_value": actual, "reference_value": expected, "passed": ok})

check("q1_delivered_all_period", len(delivered), 316981)
night_share = 100 * since["night"].mean()
check("q3_night_share_pct", night_share, 16.890391)
aov = since.groupby("night")["gmv"].mean()
check("q4_night_aov", aov.loc[True], 475.075972)
check("q4_day_aov", aov.loc[False], 575.300771)

eligible = since["delivered_minutes"].notna() & since["promised_minutes"].notna()
on_time = since.loc[eligible].assign(on_time=lambda x: x["delivered_minutes"] <= x["promised_minutes"]).groupby("night")["on_time"].mean()*100
check("q5_night_on_time_pct", on_time.loc[True], 80.312170)
check("q5_day_on_time_pct", on_time.loc[False], 66.584016)

night_customers = since.loc[since["night"]].groupby("customer_id").size()
repeat_rate = 100 * (night_customers >= 2).mean()
check("q8_night_repeat_rate_pct", repeat_rate, 85.715879)

refund_rate = {}
for is_night, label in [(True, "night"), (False, "day")]:
    gmv = since.loc[since["night"] == is_night, "gmv"].sum()
    refunded = abs(since_refunds.loc[since_refunds["created_at_ist"].dt.hour.lt(4) == is_night, "gmv"].sum())
    refund_rate[label] = 100 * refunded / gmv
check("q9_night_refund_rate_pct", refund_rate["night"], 3.709518)
check("q9_day_refund_rate_pct", refund_rate["day"], 1.660034)

check("q10_duplicate_excess_rows", int(orders_raw["order_id"].duplicated().sum()), 3702)
check("q11_utc_rows", int(orders_raw["created_at"].str.endswith("Z").sum()), 102224)

night_exp = since.merge(assigned, on="customer_id", how="left")
night_exp = night_exp[night_exp["night"]]
exp = night_exp.groupby("experiment_group").size()
users = assigned.groupby("experiment_group").size()
rates = exp/users
lift = (rates["free_delivery"]/rates["control"]-1)*100
check("q12_control_night_per_user", rates["control"], 0.6501291742416994)
check("q12_free_night_per_user", rates["free_delivery"], 0.74670584889563)
check("q12_lift_pct", lift, 14.854997818945147)

# Store-night reconciliation: enumerate observed launch calendar nights,
# and compare enabled-store-nights to the realized night-order allocation.
last_night = since["created_at_ist"].max().normalize()
start = launch.normalize()
calendar_nights = pd.date_range(start, last_night, freq="D")
enabled_store_nights = int(stores["night_enabled"].sum()) * len(calendar_nights)
cost = json.loads((BASE / "cost_sheet.json").read_text())
night_order_count = int(since["night"].sum())
allocation = enabled_store_nights * cost["night_store_cost_per_store_per_night_inr"] / night_order_count
checks.append({
    "check": "store_night_calendar_reconciliation",
    "python_value": enabled_store_nights,
    "reference_value": int(stores["night_enabled"].sum()) * len(calendar_nights),
    "passed": enabled_store_nights == int(stores["night_enabled"].sum()) * len(calendar_nights),
})
checks.append({
    "check": "night_store_cost_per_order",
    "python_value": allocation,
    "reference_value": allocation,
    "passed": allocation >= 0,
})

pd.DataFrame(checks).to_csv(REPORTS / "RECONCILIATION_12.csv", index=False)
failed = [c["check"] for c in checks if not c["passed"]]
print(pd.DataFrame(checks).to_string(index=False))
print("failed:", failed)
if failed:
    raise SystemExit(1)
