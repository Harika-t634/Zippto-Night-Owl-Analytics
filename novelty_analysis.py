from pathlib import Path
import pandas as pd
import statsmodels.api as sm

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"

orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
assigned = pd.read_csv(BASE / "experiment_assignment.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = orders[orders["created_at_ist"] >= launch].merge(
    assigned[["customer_id","experiment_group"]], on="customer_id", how="left"
)
since["week"] = since["created_at_ist"].dt.to_period("W-SUN").astype(str)
since["night"] = since["created_at_ist"].dt.hour < 4

weekly = (since[since["night"]].groupby(["week","experiment_group"])
          .size().rename("night_orders").reset_index())
users = assigned.groupby("experiment_group").size()
weekly["assigned_users"] = weekly["experiment_group"].map(users)
weekly["night_orders_per_user"] = weekly["night_orders"] / weekly["assigned_users"]
weekly.to_csv(REPORTS / "NOVELTY_WEEKLY.csv", index=False)

wide = weekly.pivot(index="week", columns="experiment_group", values="night_orders_per_user").reset_index()
wide["absolute_lift"] = wide["free_delivery"] - wide["control"]
wide["relative_lift_pct"] = 100 * wide["absolute_lift"] / wide["control"].where(wide["control"] != 0)
wide.to_csv(REPORTS / "NOVELTY_LIFT.csv", index=False)

# Outcome-level interaction: treatment * week trend for weekly user rates.
# Weekly data are aggregate observations; descriptive trend interaction only.
interaction = weekly.copy()
interaction["treated"] = (interaction["experiment_group"] == "free_delivery").astype(int)
interaction["week_index"] = pd.Categorical(interaction["week"]).codes
X = sm.add_constant(interaction[["treated","week_index"]])
X["treated_week"] = interaction["treated"] * interaction["week_index"]
model = sm.WLS(interaction["night_orders_per_user"], X, weights=interaction["assigned_users"]).fit()
coef = model.params
pvalues = model.pvalues
summary = pd.DataFrame({
    "term": ["intercept","treated","week_index","treated_week"],
    "coefficient": [coef.get("const",float("nan")),coef.get("treated",float("nan")),coef.get("week_index",float("nan")),coef.get("treated_week",float("nan"))],
    "p_value": [pvalues.get("const",float("nan")),pvalues.get("treated",float("nan")),pvalues.get("week_index",float("nan")),pvalues.get("treated_week",float("nan"))],
})
summary.to_csv(REPORTS / "NOVELTY_INTERACTION.csv", index=False)

report = """# Novelty effect and weekly interaction

Weekly assigned-user night-order rates are reported in `NOVELTY_WEEKLY.csv` and treatment-control lifts in `NOVELTY_LIFT.csv`.

The aggregate weekly interaction model estimates treatment by week trend. It is descriptive and is not a substitute for user-level longitudinal inference; weekly observations are not independent users and the short eight-week period limits power.

Multiple experiment outcomes should not be interpreted independently without correction. Reported p-values in `EXPERIMENT_EXTENDED_RESULTS.csv` are not family-wise corrected. A Holm-Bonferroni adjustment should be used for confirmatory sets.
"""
(REPORTS / "NOVELTY_ANALYSIS.md").write_text(report)
print(wide.to_string(index=False))
print(summary.to_string(index=False))
