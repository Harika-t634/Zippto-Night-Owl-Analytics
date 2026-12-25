from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
memo = (REPORTS / "CFO_MEMO.md").read_text()

answers = pd.read_csv(REPORTS / "12_BUSINESS_ANSWERS.csv")
night_cm = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_SEGMENT.csv").set_index("segment")
experiment = pd.read_csv(REPORTS / "EXPERIMENT_RESULTS.csv").set_index("metric")

night_actual = float(night_cm.loc["Night","contribution_per_order"])
day_actual = float(night_cm.loc["Day","contribution_per_order"])
checks = [
    ("night_cm_per_order", night_actual, "21.52" in memo),
    ("day_cm_per_order", day_actual, "97.17" in memo),
    ("experiment_lift", float(experiment.loc["night_orders","relative_lift_pct"]), "14.855%" in memo),
]

report = pd.DataFrame(checks, columns=["finding","actual","memo_contains"])
report["within_memo_precision"] = [
    abs(night_actual - (-21.52)) < 0.01,
    abs(day_actual - 97.17) < 0.01,
    abs(float(experiment.loc["night_orders","relative_lift_pct"]) - 14.855) < 0.001,
]
report.to_csv(REPORTS / "CFO_NUMBER_RECONCILIATION.csv", index=False)
print(report.to_string(index=False))
