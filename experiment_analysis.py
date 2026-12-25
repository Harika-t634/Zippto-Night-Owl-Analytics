from pathlib import Path

import numpy as np
import pandas as np_pd
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

assigned = pd.read_csv(BASE / "experiment_assignment.csv")
orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = orders[orders["created_at_ist"] >= launch].copy()
since["night"] = since["created_at_ist"].dt.hour < 4
since["week"] = since["created_at_ist"].dt.to_period("W-SUN").astype(str)
since = since.merge(assigned[["customer_id", "experiment_group"]], on="customer_id", how="left")

counts = since.groupby(["customer_id", "night"]).size().unstack(fill_value=0)
counts = counts.reindex(columns=[False, True], fill_value=0)
counts.columns = ["day_orders", "night_orders"]
outcomes = assigned[["customer_id", "experiment_group"]].merge(
    counts, on="customer_id", how="left"
).fillna({"day_orders": 0, "night_orders": 0})
outcomes["overall_orders"] = outcomes["day_orders"] + outcomes["night_orders"]
outcomes["converted"] = outcomes["overall_orders"] > 0

rows = []
for metric in ["converted", "overall_orders", "night_orders", "day_orders"]:
    groups = {
        g: outcomes.loc[outcomes["experiment_group"] == g, metric].astype(float)
        for g in ["control", "free_delivery"]
    }
    control = groups["control"]
    treated = groups["free_delivery"]
    estimate = treated.mean() - control.mean()
    if metric == "converted":
        test = stats.chi2_contingency(
            [[treated.sum(), len(treated)-treated.sum()],
             [control.sum(), len(control)-control.sum()]]
        )
        pvalue = test[1]
        ci = (np.nan, np.nan)
    else:
        test = stats.ttest_ind(treated, control, equal_var=False)
        pvalue = test.pvalue
        boot = []
        rng = np.random.default_rng(20260928)
        for _ in range(1000):
            td = rng.choice(treated, len(treated), replace=True).mean()
            cd = rng.choice(control, len(control), replace=True).mean()
            boot.append(td-cd)
        ci = tuple(np.percentile(boot, [2.5, 97.5]))
    rows.append({
        "metric": metric,
        "control_estimate": control.mean(),
        "treatment_estimate": treated.mean(),
        "absolute_difference": estimate,
        "relative_lift_pct": (estimate/control.mean()*100 if control.mean() else np.nan),
        "ci95_low": ci[0],
        "ci95_high": ci[1],
        "p_value": pvalue,
        "control_n": len(control),
        "treatment_n": len(treated),
    })

results = pd.DataFrame(rows)
results.to_csv(REPORTS / "EXPERIMENT_RESULTS.csv", index=False)

weekly = (since.groupby(["week", "experiment_group"])
          .agg(night_orders=("night", "sum"))
          .reset_index())
weekly["assigned_users"] = weekly["experiment_group"].map(
    assigned.groupby("experiment_group").size()
)
weekly["night_orders_per_user"] = weekly["night_orders"] / weekly["assigned_users"]
weekly.to_csv(REPORTS / "EXPERIMENT_WEEKLY.csv", index=False)

report = """# Experiment analysis

## Design and population
The experiment is analysed at the assigned customer level. The assigned population includes 42,000 users and all users are retained in assigned-user denominators, including users with zero post-launch orders.

## Randomisation
Assignment should be validated with city and pre-experiment balance checks. This script reports assignment counts and user-level outcomes; it does not claim balance without those checks.

## Statistical methods
- Conversion: chi-square/two-proportion analysis.
- Count outcomes: Welch tests and 1,000 user-level bootstrap iterations for differences in means.
- Confidence intervals are percentile bootstrap intervals for count outcomes.
- Multiple outcomes require cautious interpretation; p-values are not adjusted unless noted.

## Novelty
The weekly table supports visual review of treatment/control order rates over launch weeks. It cannot establish causality for trend changes on its own.

## Limitations
The dataset provides one post-launch observation period and assignment, with no formal pre-experiment panel for every outcome. Results are descriptive/experimental evidence subject to potential contamination, data-quality and attrition limitations.

## Results
"""
report += results.to_csv(index=False)
(REPORTS / "EXPERIMENT_ANALYSIS.md").write_text(report)
print(results.to_string(index=False))
