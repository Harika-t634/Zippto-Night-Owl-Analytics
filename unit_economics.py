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

night_city_rows = []
for city_name in sorted(orders.loc[orders["segment"] == "Night","city"].unique()):
    city_orders = orders[(orders["segment"] == "Night") & (orders["city"] == city_name)]
    enabled_count = int(stores[(stores["night_enabled"]) & (stores["city"] == city_name)].shape[0])
    city_fixed_per_order = enabled_count * n_dates * night_store_cost / len(city_orders)
    contribution = city_orders["pre_fixed_contribution"].sum() - city_fixed_per_order * len(city_orders)
    night_city_rows.append({
        "city": city_name,
        "orders": len(city_orders),
        "gmv": city_orders["gmv"].sum(),
        "net_revenue": city_orders["net_revenue"].sum(),
        "contribution": contribution,
        "contribution_per_order": contribution / len(city_orders),
    })
night_city = pd.DataFrame(night_city_rows)

orders["hour_band"] = pd.cut(
    orders["hour"], [-1,3,7,11,15,19,23],
    labels=["00-03","04-07","08-11","12-15","16-19","20-23"],
).astype(str)
hour_band = orders.groupby("hour_band").agg(
    orders=("order_id","count"), gmv=("gmv","sum"),
    net_revenue=("net_revenue","sum"),
    rider_cost=("rider_cost_per_order","sum"),
    packaging_cost=("packaging_cost","sum"),
    allocated_night_store_cost=("allocated_night_store_cost","sum"),
    contribution=("contribution","sum"),
).reset_index()
hour_band["contribution_per_order"] = hour_band["contribution"] / hour_band["orders"]

refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
refund_gmv = refunds.loc[refunds["created_at_ist"] >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata"), "gmv"].abs().sum()
waterfall = pd.DataFrame([
    {"component":"GMV","amount":orders["gmv"].sum(),"calculation":"sum(cleaned delivered GMV)"},
    {"component":"Discounts","amount":-orders["discount"].sum(),"calculation":"negative sum of discounts"},
    {"component":"Refunds","amount":-refund_gmv,"calculation":"negative positive refunded GMV"},
    {"component":"Net revenue","amount":orders["net_revenue"].sum(),"calculation":"22% x (GMV-discount) + delivery fees; refunds excluded by cost-sheet definition"},
    {"component":"Rider cost","amount":-orders["rider_cost_per_order"].sum(),"calculation":"hour lookup x delivered orders"},
    {"component":"Packaging cost","amount":-orders["packaging_cost"].sum(),"calculation":"₹7 x delivered orders"},
    {"component":"Night store cost","amount":-orders["allocated_night_store_cost"].sum(),"calculation":"16 enabled stores x 56 dates x ₹2300, allocated across night orders"},
    {"component":"Contribution","amount":orders["contribution"].sum(),"calculation":"net revenue - rider - packaging - night store cost"},
])
waterfall.to_csv(REPORTS / "UNIT_ECONOMICS_WATERFALL.csv", index=False)
hour_band.to_csv(REPORTS / "UNIT_ECONOMICS_BY_HOUR_BAND.csv", index=False)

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
