from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
memo = (REPORTS / "CFO_MEMO.md").read_text(encoding="utf-8")

segment = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_SEGMENT.csv").set_index("segment")
night_hour = (
    pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_HOUR_BAND.csv")
    .set_index("hour_band")
    .loc["00-03"]
)
night_city = (
    pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_NIGHT_CITY.csv")
    .set_index("city")
    .loc["Hyderabad"]
)
store = pd.read_csv(REPORTS / "STORE_NIGHT_RECONCILIATION.csv").iloc[0]
experiment = (
    pd.read_csv(REPORTS / "EXPERIMENT_EXTENDED_RESULTS.csv")
    .set_index("metric")
    .loc["night_orders"]
)
repeat_rate = float(
    pd.read_csv(REPORTS / "12_BUSINESS_ANSWERS_FINAL.csv")
    .loc[lambda data: data["question"] == 8, "answer"]
    .iloc[0]
)

checks = []


def check(name, actual, published, target, tolerance):
    checks.append({
        "finding": name,
        "actual": float(actual),
        "published_text": published,
        "memo_contains": published in memo,
        "within_memo_precision": abs(float(actual) - float(target)) <= tolerance,
    })


check("night_cm_per_order", segment.loc["Night", "contribution_per_order"], "-₹21.52", -21.52, 0.005)
check("day_cm_per_order", segment.loc["Day", "contribution_per_order"], "₹97.17", 97.17, 0.005)
check("night_total_contribution", segment.loc["Night", "contribution"], "-₹631,513", -631513, 0.5)
check("night_repeat_rate_pct", repeat_rate, "85.72%", 85.72, 0.005)
check("hyderabad_night_cm_per_order", night_city["contribution_per_order"], "-₹52.14", -52.14, 0.005)
check("night_gmv", night_hour["gmv"], "₹13,940,154", 13940154, 0.5)
check("night_net_revenue", night_hour["net_revenue"], "₹3,336,582", 3336582, 0.5)
check("night_rider_cost", night_hour["rider_cost"], "₹1,701,894", 1701894, 0.5)
check("night_packaging_cost", night_hour["packaging_cost"], "₹205,401", 205401, 0.5)
check("night_fixed_store_cost", night_hour["allocated_night_store_cost"], "₹2,060,800", 2060800, 0.5)
check("enabled_stores", store["enabled_stores"], "16 enabled stores", 16, 0)
check("calendar_dates", store["calendar_night_dates"], "56 calendar nights", 56, 0)
check("store_nights", store["store_nights"], "896 store-nights", 896, 0)
check("fixed_cost_per_night_order", store["cost_per_night_order"], "₹70.23/order", 70.23, 0.005)
check("zero_order_store_nights", store["zero_order_store_nights"], "zero such nights", 0, 0)
check("night_orders_per_user_control", experiment["control_estimate"], "0.6501", 0.6501, 0.00005)
check("night_orders_per_user_free", experiment["treatment_estimate"], "0.7467", 0.7467, 0.00005)
check("night_orders_absolute_difference", experiment["absolute_difference"], "+0.0966 order/user", 0.0966, 0.00005)
check("night_order_lift_pct", experiment["relative_lift_pct"], "14.855%", 14.855, 0.0005)
check("night_order_ci_low", experiment["ci95_low"], "+0.0647", 0.0647, 0.00005)
check("night_order_ci_high", experiment["ci95_high"], "+0.1258", 0.1258, 0.00005)
check("night_order_raw_p", experiment["p_value"], "1.66e-10", 1.66e-10, 0.005e-10)
check("night_order_holm_p", experiment["holm_adjusted_p_value"], "1.49e-9", 1.49e-9, 0.005e-9)
check("control_assigned_users", experiment["control_n"], "20,902 control", 20902, 0)
check("treatment_assigned_users", experiment["treatment_n"], "21,098 treatment", 21098, 0)

report = pd.DataFrame(checks)
report.to_csv(REPORTS / "CFO_NUMBER_RECONCILIATION.csv", index=False)
print(report.drop(columns="published_text").to_string(index=False))
if not report["memo_contains"].all() or not report["within_memo_precision"].all():
    raise SystemExit("CFO memo number reconciliation failed")
