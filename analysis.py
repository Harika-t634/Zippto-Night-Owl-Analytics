from pathlib import Path
import json
import pandas as pd
import duckdb

BASE = Path(__file__).resolve().parent
RAW = BASE
OUT = BASE / "data" / "processed"
REPORTS = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_csv(RAW / "customers.csv")
stores = pd.read_csv(RAW / "stores.csv")
riders = pd.read_csv(RAW / "riders.csv")
experiment = pd.read_csv(RAW / "experiment_assignment.csv")
rider_cost = pd.read_csv(RAW / "cost_rider_by_hour.csv")
cost = json.loads((RAW / "cost_sheet.json").read_text())

city_map = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}

raw_rows = len(orders)
duplicate_order_rows = int(orders["order_id"].duplicated(keep="first").sum())
utc_rows = int(orders["created_at"].str.endswith("Z").sum())

# Z timestamps are UTC; app timestamps are IST and have no suffix.
utc_mask = orders["created_at"].str.endswith("Z")
created_ist = pd.Series(pd.NaT, index=orders.index, dtype="datetime64[ns, Asia/Kolkata]")
created_ist.loc[utc_mask] = pd.to_datetime(orders.loc[utc_mask, "created_at"], utc=True).dt.tz_convert("Asia/Kolkata")
created_ist.loc[~utc_mask] = pd.to_datetime(orders.loc[~utc_mask, "created_at"]).dt.tz_localize("Asia/Kolkata")
orders["created_at_ist"] = created_ist
orders["city"] = orders["city"].str.strip().str.lower().map(city_map)

# Order IDs should be unique; refunds have a distinct -R suffix.
deduped = orders.drop_duplicates("order_id", keep="first").copy()
deduped = deduped[~deduped["is_test"]].copy()

delivered = deduped[deduped["status"] == "DELIVERED"].copy()
delivered["hour"] = delivered["created_at_ist"].dt.hour
delivered["is_night"] = delivered["hour"].lt(4)
delivered["date"] = delivered["created_at_ist"].dt.date

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since_launch = delivered[delivered["created_at_ist"] >= launch].copy()
since_launch = since_launch.merge(rider_cost, left_on="hour", right_on="hour", how="left")
since_launch["net_revenue"] = cost["gross_margin_on_goods"] * (since_launch["gmv"] - since_launch["discount"]) + since_launch["delivery_fee"]
since_launch["packaging_cost"] = cost["packaging_cost_per_order"]

# Night-store-cost allocation: all enabled store nights in the launch-through-observation window,
# including store-nights with no orders, are charged and allocated to night orders.
last_observed = pd.Timestamp(since_launch["created_at_ist"].max()).tz_convert("Asia/Kolkata").normalize()
night_dates = pd.date_range(launch.normalize(), last_observed.normalize(), freq="D")
enabled_stores = stores[stores["night_enabled"]].copy()
enabled_store_nights = len(enabled_stores) * len(night_dates)
night_store_cost = cost["night_store_cost_per_store_per_night_inr"]
night_orders = since_launch[since_launch["is_night"]]
global_night_store_cost_per_order = enabled_store_nights * night_store_cost / len(night_orders)

since_launch["contribution"] = (
    since_launch["net_revenue"]
    - since_launch["rider_cost_per_order"]
    - since_launch["packaging_cost"]
)
since_launch.loc[since_launch["is_night"], "contribution"] -= (
    enabled_store_nights * night_store_cost / len(night_orders)
)

delivered_out = delivered.copy()
refunds = deduped[deduped["status"] == "REFUNDED"].copy()
refunds["hour"] = refunds["created_at_ist"].dt.hour
refunds["is_night"] = refunds["hour"].lt(4)
refunds_since_launch = refunds[refunds["created_at_ist"] >= launch].copy()
refunds_since_launch["city"] = refunds_since_launch["city"]

net_gmv = (
    since_launch.groupby("city", as_index=False)["gmv"].sum()
    .rename(columns={"gmv": "delivered_gmv"})
)
refund_gmv = refunds_since_launch.groupby("city", as_index=False)["gmv"].sum().rename(columns={"gmv": "refund_gmv"})
net_gmv = net_gmv.merge(refund_gmv, on="city", how="left").fillna({"refund_gmv": 0})
net_gmv["net_gmv"] = net_gmv["delivered_gmv"] + net_gmv["refund_gmv"]
net_gmv = net_gmv.sort_values("net_gmv", ascending=False).reset_index(drop=True)
net_gmv["rank"] = net_gmv.index + 1

night_share = 100 * night_orders.shape[0] / since_launch.shape[0]
aov = since_launch.groupby("is_night")["gmv"].mean()
on_time = since_launch.assign(on_time=since_launch["delivered_minutes"] <= since_launch["promised_minutes"]).groupby("is_night")["on_time"].mean() * 100
cm = since_launch.groupby("is_night")["contribution"].mean()

night_city_orders = since_launch[since_launch["is_night"]].copy()
night_city_orders["pre_store_night_cm"] = (
    night_city_orders["net_revenue"]
    - night_city_orders["rider_cost_per_order"]
    - night_city_orders["packaging_cost"]
)
city_night_cm = night_city_orders.groupby("city").agg(
    base_cm=("pre_store_night_cm", "mean"),
).reset_index()
city_night_cm["city_night_store_cost_per_order"] = 0.0
for city in city_night_cm["city"]:
    city_enabled = enabled_stores["city"].eq(city).sum()
    city_nights = city_enabled * len(night_dates)
    city_night_count = len(since_launch[(since_launch["is_night"]) & (since_launch["city"] == city)])
    city_night_cm.loc[city_night_cm["city"] == city, "city_night_store_cost_per_order"] = city_nights * night_store_cost / city_night_count
city_night_cm["contribution_margin"] = city_night_cm["base_cm"] - city_night_cm["city_night_store_cost_per_order"]

night_customers = since_launch[since_launch["is_night"]].groupby("customer_id").size()
night_repeat_rate = 100 * (night_customers >= 2).mean()

refund_rate = {}
for is_night, label in [(True, "night"), (False, "day")]:
    gmv = since_launch.loc[since_launch["is_night"] == is_night, "gmv"].sum()
    refunded = refunds_since_launch.loc[refunds_since_launch["is_night"] == is_night, "gmv"].sum()
    refund_rate[label] = 100 * abs(refunded) / gmv if gmv else None

experiment_users = experiment[experiment["customer_id"].isin(since_launch["customer_id"].unique())]
night_exp = since_launch[(since_launch["is_night"])].merge(experiment[["customer_id", "experiment_group"]], on="customer_id", how="left")
exp_counts = night_exp.groupby("experiment_group").size()
exp_users = experiment["experiment_group"].value_counts()
exp_orders_per_user = exp_counts / exp_users
lift = (exp_orders_per_user["free_delivery"] / exp_orders_per_user["control"] - 1) * 100

rows = [
    ("1", "Delivered orders after cleaning (all 16 weeks)", len(delivered), "sql/12_business_answers.sql#q1"),
    ("2", "Net GMV by city since launch", net_gmv.to_dict("records"), "sql/12_business_answers.sql#q2"),
    ("3", "Night-order share since launch (%)", round(night_share, 6), "sql/12_business_answers.sql#q3"),
    ("4", "Average GMV night/day since launch", {("night" if k else "day"): round(v, 6) for k, v in aov.items()}, "sql/12_business_answers.sql#q4"),
    ("5", "On-time % night/day since launch", {("night" if k else "day"): round(v, 6) for k, v in on_time.items()}, "sql/12_business_answers.sql#q5"),
    ("6", "Contribution margin per order night/day since launch", {("night" if k else "day"): round(v, 6) for k, v in cm.items()}, "sql/12_business_answers.sql#q6"),
    ("7", "City with most negative night contribution margin", city_night_cm.sort_values("contribution_margin").iloc[0]["city"], "sql/12_business_answers.sql#q7"),
    ("8", "Night repeat rate since launch (%)", round(night_repeat_rate, 6), "sql/12_business_answers.sql#q8"),
    ("9", "Refund rate night/day since launch (%)", refund_rate, "sql/12_business_answers.sql#q9"),
    ("10", "Duplicate order rows removed", duplicate_order_rows, "sql/12_business_answers.sql#q10"),
    ("11", "Raw rows with UTC timestamps", utc_rows, "sql/12_business_answers.sql#q11"),
    ("12", "Night orders per assigned user and lift", {"free_delivery": exp_orders_per_user["free_delivery"], "control": exp_orders_per_user["control"], "lift_pct": lift}, "sql/12_business_answers.sql#q12"),
]
answer_df = pd.DataFrame(rows, columns=["question", "metric", "answer", "query_reference"])
answer_df.to_csv(REPORTS / "12_BUSINESS_ANSWERS.csv", index=False)
net_gmv.to_csv(REPORTS / "NET_GMV_BY_CITY.csv", index=False)

OUT.mkdir(parents=True, exist_ok=True)
deduped.to_csv(OUT / "cleaned_orders.csv", index=False)
delivered_out.to_csv(OUT / "cleaned_delivered_orders.csv", index=False)
refunds.to_csv(OUT / "cleaned_refunds.csv", index=False)
customers.to_csv(OUT / "cleaned_customers.csv", index=False)
pd.DataFrame([{
    "raw_rows": raw_rows,
    "duplicate_order_rows_removed": duplicate_order_rows,
    "test_rows_removed": int(orders["is_test"].sum()),
    "utc_rows": utc_rows,
    "cleaned_delivered_rows": len(delivered),
}]).to_csv(OUT / "cleaning_audit.csv", index=False)

con = duckdb.connect(str(BASE / "zippto_night_owl.duckdb"))
con.register("orders_clean", delivered)
con.register("refunds_clean", refunds)
con.register("experiment_assignment", experiment)
con.execute("CREATE OR REPLACE TABLE delivered_orders AS SELECT * FROM orders_clean")
con.execute("CREATE OR REPLACE TABLE refunds AS SELECT * FROM refunds_clean")
con.execute("CREATE OR REPLACE TABLE experiment AS SELECT * FROM experiment_assignment")
con.close()

print(answer_df.to_string(index=False))
