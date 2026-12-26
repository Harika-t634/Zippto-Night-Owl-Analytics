from pathlib import Path
import json
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest
from scipy.stats import ttest_ind

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"

assigned = pd.read_csv(BASE / "experiment_assignment.csv")
orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
rider = pd.read_csv(BASE / "cost_rider_by_hour.csv")
cost = json.loads((BASE / "cost_sheet.json").read_text())
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = orders[orders["created_at_ist"] >= launch].copy()
since["hour"] = since["created_at_ist"].dt.hour
since["night"] = since["hour"] < 4
since = since.merge(rider, on="hour", how="left")
since["net_revenue"] = cost["gross_margin_on_goods"] * (since["gmv"] - since["discount"]) + since["delivery_fee"]
since["pre_fixed_contribution"] = since["net_revenue"] - since["rider_cost_per_order"] - cost["packaging_cost_per_order"]
night_store_cost_per_order = int(pd.read_csv(BASE/"stores.csv")["night_enabled"].sum()) * 56 * cost["night_store_cost_per_store_per_night_inr"] / since["night"].sum()
since["contribution"] = since["pre_fixed_contribution"]
since.loc[since["night"], "contribution"] -= night_store_cost_per_order

counts = since.groupby(["customer_id", "night"]).size().unstack(fill_value=0).reindex(columns=[False, True], fill_value=0)
counts.columns = ["day_orders", "night_orders"]
revenue = since.groupby("customer_id").agg(
    net_revenue=("net_revenue", "sum"),
    pre_fixed_contribution=("pre_fixed_contribution", "sum"),
    contribution=("contribution", "sum"),
)
gmv = since.groupby("customer_id")["gmv"].sum()
out = assigned.set_index("customer_id").join(counts).join(revenue).join(gmv.rename("gmv"))
out = out.fillna({"day_orders":0, "night_orders":0, "net_revenue":0, "pre_fixed_contribution":0, "contribution":0, "gmv":0})
out["overall_orders"] = out["day_orders"] + out["night_orders"]
out["converted"] = out["overall_orders"] > 0

refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
refund_gmv = refunds[refunds["created_at_ist"] >= launch].groupby("customer_id")["gmv"].sum().abs()
out = out.join(refund_gmv.rename("refund_gmv")).fillna({"refund_gmv":0})
out["refund_rate_pct"] = out["refund_gmv"].where(out["gmv"]>0, 0) / out["gmv"].where(out["gmv"]>0, 1) * 100
out["aov"] = out["gmv"] / out["overall_orders"].where(out["overall_orders"]>0, 1)

rows = []
for metric in ["converted", "overall_orders", "night_orders", "day_orders", "gmv", "net_revenue", "contribution", "aov", "refund_rate_pct"]:
    control = out.loc[out["experiment_group"]=="control", metric].astype(float)
    treatment = out.loc[out["experiment_group"]=="free_delivery", metric].astype(float)
    estimate = treatment.mean() - control.mean()
    if metric == "converted":
        stat, p = proportions_ztest([treatment.sum(), control.sum()], [len(treatment), len(control)])
        ci = (np.nan, np.nan)
    else:
        rng = np.random.default_rng(20261225)
        boot = [rng.choice(treatment,len(treatment),replace=True).mean()-rng.choice(control,len(control),replace=True).mean() for _ in range(500)]
        ci = tuple(np.percentile(boot,[2.5,97.5]))
        p = float(ttest_ind(control, treatment, equal_var=False).pvalue)
    rows.append({
        "metric": metric,
        "control_estimate": control.mean(),
        "treatment_estimate": treatment.mean(),
        "absolute_difference": estimate,
        "relative_lift_pct": (estimate/control.mean()*100 if control.mean()!=0 else np.nan),
        "ci95_low": ci[0],
        "ci95_high": ci[1],
        "p_value": p,
        "control_n": len(control),
        "treatment_n": len(treatment),
    })
results = pd.DataFrame(rows)
valid_p = results["p_value"].dropna()
adjusted = pd.Series(index=results.index, dtype=float)
m = len(valid_p)
holm_values = []
previous = 0.0
for rank, idx in enumerate(valid_p.sort_values().index, start=1):
    candidate = min(1.0, (m-rank+1)*valid_p.loc[idx])
    candidate = max(previous, candidate)
    previous = candidate
    holm_values.append((idx, candidate))
for idx, value in holm_values:
    adjusted.loc[idx] = value
results["holm_adjusted_p_value"] = adjusted
results["multiple_comparison_method"] = "Holm-Bonferroni"
results.to_csv(REPORTS / "EXPERIMENT_EXTENDED_RESULTS.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
