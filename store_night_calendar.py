from pathlib import Path
import json
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

stores = pd.read_csv(BASE / "stores.csv")
orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
cost = json.loads((BASE / "cost_sheet.json").read_text())

since = orders[orders["created_at_ist"] >= launch].copy()
since["date"] = since["created_at_ist"].dt.normalize()
since["night"] = since["created_at_ist"].dt.hour < 4
night_orders = since[since["night"]].copy()

# Cost period is launch date through the latest normalized observed delivery date.
end = since["created_at_ist"].max().normalize()
dates = pd.date_range(launch.normalize(), end, freq="D")
enabled = stores[stores["night_enabled"]].copy()

calendar = (
    enabled.assign(key=1)[["store_id", "city", "night_enabled", "key"]]
    .merge(pd.DataFrame({"night_date": dates, "key": 1}), on="key")
    .drop(columns="key")
)
calendar["night_date"] = pd.to_datetime(calendar["night_date"], utc=True).dt.tz_convert("Asia/Kolkata")
calendar["applicable_operating_cost"] = cost["night_store_cost_per_store_per_night_inr"]

counts = night_orders.groupby(["store_id", "date"]).size().rename("night_order_count").reset_index()
counts["date"] = pd.to_datetime(counts["date"])
calendar["night_order_count"] = (
    calendar.merge(
        counts,
        left_on=["store_id", "night_date"],
        right_on=["store_id", "date"],
        how="left",
    )["night_order_count"].fillna(0).astype(int).values
)

# Global allocation: total enabled-store-night cost divided among all night orders.
# Preserve the fixed cost in the store-night rows; allocation is transparent.
total_night_store_cost = calendar["applicable_operating_cost"].sum()
night_order_count = len(night_orders)
cost_per_night_order = total_night_store_cost / night_order_count
calendar["allocated_cost"] = calendar["night_order_count"] / night_order_count * total_night_store_cost
calendar["allocated_cost_per_store_night"] = cost_per_night_order * calendar["night_order_count"]

calendar.to_csv(REPORTS / "STORE_NIGHT_CALENDAR.csv", index=False)

reconciliation = pd.DataFrame([{
    "enabled_stores": len(enabled),
    "calendar_night_dates": len(dates),
    "store_nights": len(calendar),
    "zero_order_store_nights": int((calendar["night_order_count"] == 0).sum()),
    "night_orders": night_order_count,
    "total_night_store_cost": total_night_store_cost,
    "sum_allocated_cost": calendar["allocated_cost_per_store_night"].sum(),
    "cost_per_night_order": cost_per_night_order,
}])
reconciliation.to_csv(REPORTS / "STORE_NIGHT_RECONCILIATION.csv", index=False)

city = calendar.groupby("city").agg(
    store_nights=("store_id", "size"),
    night_order_count=("night_order_count", "sum"),
    total_fixed_cost=("applicable_operating_cost", "sum"),
    allocated_cost=("allocated_cost_per_store_night", "sum"),
).reset_index()
city.to_csv(REPORTS / "STORE_NIGHT_RECONCILIATION_BY_CITY.csv", index=False)

print(reconciliation.to_string(index=False))
print(city.to_string(index=False))
