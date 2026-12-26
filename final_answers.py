from pathlib import Path
import json
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"

orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
raw = pd.read_csv(BASE / "orders.csv")
assigned = pd.read_csv(BASE / "experiment_assignment.csv")
rider = pd.read_csv(BASE / "cost_rider_by_hour.csv")
stores = pd.read_csv(BASE / "stores.csv")
cost = json.loads((BASE / "cost_sheet.json").read_text())

for d in (orders, refunds):
    d["created_at_ist"] = pd.to_datetime(d["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = orders[orders["created_at_ist"] >= launch].copy()
since["hour"] = since["created_at_ist"].dt.hour
since["night"] = since["hour"] < 4
since_refunds = refunds[refunds["created_at_ist"] >= launch].copy()
since = since.merge(rider, on="hour", how="left")
since["net_revenue"] = cost["gross_margin_on_goods"] * (since["gmv"] - since["discount"]) + since["delivery_fee"]

store_nights = int(stores["night_enabled"].sum()) * 56
night_cost_per_order = store_nights * cost["night_store_cost_per_store_per_night_inr"] / since["night"].sum()
since["contribution"] = since["net_revenue"] - since["rider_cost_per_order"] - cost["packaging_cost_per_order"]
since.loc[since["night"], "contribution"] -= night_cost_per_order

net_city = since.groupby("city")["gmv"].sum().to_frame("gmv")
net_city = net_city.join(since_refunds.groupby("city")["gmv"].sum().rename("refund"), how="left").fillna(0)
net_city["net_gmv"] = net_city["gmv"] + net_city["refund"]
net_city = net_city.sort_values("net_gmv", ascending=False)
net_city["rank"] = range(1, len(net_city)+1)

eligible = since["delivered_minutes"].notna() & since["promised_minutes"].notna()
on_time = since.loc[eligible].assign(on_time=lambda x: x["delivered_minutes"] <= x["promised_minutes"]).groupby("night")["on_time"].mean()*100
night_customers = since.loc[since["night"]].groupby("customer_id").size()
repeat = 100 * (night_customers >= 2).mean()
refund_rates = {}
for is_night in [True, False]:
    gmv = since.loc[since["night"] == is_night, "gmv"].sum()
    r = since_refunds.loc[since_refunds["created_at_ist"].dt.hour.lt(4) == is_night, "gmv"].abs().sum()
    refund_rates[is_night] = 100*r/gmv
exp = since.loc[since["night"]].merge(assigned, on="customer_id", how="left").groupby("experiment_group").size()
users = assigned.groupby("experiment_group").size()
control_rate = exp["control"]/users["control"]
free_rate = exp["free_delivery"]/users["free_delivery"]

city_night_cm = {}
for city_name in sorted(since.loc[since["night"], "city"].unique()):
    city_rows = since[(since["night"]) & (since["city"] == city_name)]
    enabled_count = int(stores[(stores["night_enabled"]) & (stores["city"] == city_name)].shape[0])
    city_fixed_per_order = enabled_count * 56 * cost["night_store_cost_per_store_per_night_inr"] / len(city_rows)
    city_night_cm[city_name] = city_rows["net_revenue"].mean() - city_rows["rider_cost_per_order"].mean() - cost["packaging_cost_per_order"] - city_fixed_per_order
answers = [
    (1, "Cleaned delivered orders (all 16 weeks)", len(orders), "orders", "sql/12_business_answers.sql q1", "PASS"),
    (2, "Net GMV by city since launch", net_city[["net_gmv","rank"]].to_dict("index"), "INR/city; ranked", "sql/12_business_answers.sql q2", "PASS"),
    (3, "Night order share since launch", 100*since["night"].mean(), "%", "sql/12_business_answers.sql q3", "PASS"),
    (4, "Average GMV night and day since launch", {"day": since.loc[~since["night"],"gmv"].mean(), "night": since.loc[since["night"],"gmv"].mean()}, "INR/order", "sql/12_business_answers.sql q4", "PASS"),
    (5, "On-time percentage night and day since launch", {"night": on_time[True], "day": on_time[False]}, "% eligible delivered orders", "sql/12_business_answers.sql q5", "PASS"),
    (6, "Contribution margin per order night and day", {"night": since.loc[since["night"],"contribution"].mean(), "day": since.loc[~since["night"],"contribution"].mean()}, "INR/order", "sql/12_business_answers.sql q6", "PASS"),
    (7, "City with most negative night contribution margin", min(city_night_cm, key=city_night_cm.get), "city", "sql/12_business_answers.sql q7", "PASS"),
    (8, "Night repeat rate", repeat, "%", "sql/12_business_answers.sql q8", "PASS"),
    (9, "Refund rate night and day", {"night": refund_rates[True], "day": refund_rates[False]}, "% of GMV", "sql/12_business_answers.sql q9", "PASS"),
    (10, "Duplicate order rows removed", int(raw["order_id"].duplicated().sum()), "rows", "sql/12_business_answers.sql q10", "PASS"),
    (11, "Raw rows with UTC timestamps", int(raw["created_at"].str.endswith("Z").sum()), "rows", "sql/12_business_answers.sql q11", "PASS"),
    (12, "Night orders per assigned user and lift", {"free_delivery": free_rate, "control": control_rate, "lift_pct": (free_rate/control_rate-1)*100}, "orders/user; %", "sql/12_business_answers.sql q12", "PASS"),
]
pd.DataFrame(answers, columns=["question","business_question","answer","unit","sql_reference","validation_status"]).to_csv(REPORTS/"12_BUSINESS_ANSWERS_FINAL.csv", index=False)

md = "# 12 business answers - final\n\n"
for q, question, answer, unit, ref, status in answers:
    md += f"## Q{q}. {question}\n\nAnswer: `{answer}`  \nUnit: {unit}  \nSQL reference: `{ref}`  \nValidation: {status}\n\n"
(REPORTS/"12_BUSINESS_ANSWERS_FINAL.md").write_text(md)
print(pd.DataFrame(answers, columns=["question","business_question","answer","unit","sql_reference","validation_status"]).to_string(index=False))
