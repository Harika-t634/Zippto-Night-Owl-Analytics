from pathlib import Path
import json
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
orders = orders[orders["created_at_ist"] >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata")].copy()
orders["hour"] = orders["created_at_ist"].dt.hour
orders["segment"] = orders["hour"].apply(lambda h: "Night" if h < 4 else "Day")
cost = json.loads((BASE / "cost_sheet.json").read_text())
rider = pd.read_csv(BASE / "cost_rider_by_hour.csv")
stores = pd.read_csv(BASE / "stores.csv")
orders = orders.merge(rider, on="hour", how="left")

orders["net_revenue"] = cost["gross_margin_on_goods"] * (orders["gmv"] - orders["discount"]) + orders["delivery_fee"]
orders["packaging_cost"] = cost["packaging_cost_per_order"]
orders["pre_fixed_contribution"] = orders["net_revenue"] - orders["rider_cost_per_order"] - orders["packaging_cost"]

last_date = orders["created_at_ist"].max().normalize()
n_dates = (last_date - pd.Timestamp("2026-09-28", tz="Asia/Kolkata").normalize()).days + 1
enabled_store_nights = int(stores["night_enabled"].sum()) * n_dates
night_orders = int((orders["segment"] == "Night").sum())
night_store_cost = cost["night_store_cost_per_store_per_night_inr"]
global_night_cost_per_order = enabled_store_nights * night_store_cost / night_orders
orders["allocated_night_store_cost"] = 0.0
orders.loc[orders["segment"] == "Night", "allocated_night_store_cost"] = global_night_cost_per_order
orders["contribution"] = orders["pre_fixed_contribution"] - orders["allocated_night_store_cost"]

hour_summary = orders.groupby("hour").agg(
    orders=("order_id", "count"), gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    allocated_night_store_cost=("allocated_night_store_cost", "sum"),
    contribution=("contribution", "sum"),
).reset_index()
hour_summary["contribution_per_order"] = hour_summary["contribution"] / hour_summary["orders"]

segment = orders.groupby("segment").agg(
    orders=("order_id", "count"), gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"), contribution=("contribution", "sum")
).reset_index()
segment["contribution_per_order"] = segment["contribution"] / segment["orders"]

city = orders.groupby("city").agg(
    orders=("order_id", "count"), gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"), contribution=("contribution", "sum")
).reset_index()
city["contribution_per_order"] = city["contribution"] / city["orders"]

night_city = orders[orders["segment"] == "Night"].groupby("city").agg(
    orders=("order_id", "count"), gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"), contribution=("contribution", "sum")
).reset_index()
night_city["contribution_per_order"] = night_city["contribution"] / night_city["orders"]

hour_summary.to_csv(REPORTS / "UNIT_ECONOMICS_BY_HOUR.csv", index=False)
segment.to_csv(REPORTS / "UNIT_ECONOMICS_BY_SEGMENT.csv", index=False)
city.to_csv(REPORTS / "UNIT_ECONOMICS_BY_CITY.csv", index=False)
night_city.to_csv(REPORTS / "UNIT_ECONOMICS_BY_NIGHT_CITY.csv", index=False)
pd.DataFrame([{
    "enabled_store_nights": enabled_store_nights,
    "calendar_nights": n_dates,
    "enabled_stores": int(stores["night_enabled"].sum()),
    "night_orders": night_orders,
    "total_night_store_cost": enabled_store_nights * night_store_cost,
    "night_store_cost_per_night_order": global_night_cost_per_order,
}]).to_csv(REPORTS / "STORE_NIGHT_COSTS.csv", index=False)
print(segment.to_string(index=False))
print(pd.DataFrame([{"enabled_store_nights": enabled_store_nights, "night_store_cost_per_order": global_night_cost_per_order}]).to_string(index=False))
