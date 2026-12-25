from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
orders = orders[orders["created_at_ist"] >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata")].copy()
orders["night"] = orders["created_at_ist"].dt.hour < 4
orders["date"] = orders["created_at_ist"].dt.normalize()

night_daily = (orders[orders["night"]].groupby("date").size()
               .reindex(pd.date_range(pd.Timestamp("2026-09-28", tz="Asia/Kolkata"), orders["date"].max(), freq="D"), fill_value=0))

# Weekly reaggregation gives a small, transparent time-series; last 2 weekly
# observations are held out for a chronological test.
night_weekly = night_daily.resample("W-SUN").sum()
train, test = night_weekly.iloc[:-2], night_weekly.iloc[-2:]
baseline = pd.Series([train.iloc[-1]] * len(test), index=test.index)
mae = np.mean(np.abs(test.to_numpy() - baseline.to_numpy()))
rmse = np.sqrt(np.mean((test.to_numpy() - baseline.to_numpy()) ** 2))
mape = np.mean(np.abs((test.to_numpy() - baseline.to_numpy()) / np.where(test.to_numpy() == 0, 1, test.to_numpy()))) * 100

forecast = pd.DataFrame({
    "week": test.index.astype(str),
    "actual": test.to_numpy(),
    "baseline_last_observation": baseline.to_numpy(),
    "mae": mae,
    "rmse": rmse,
    "mape_pct": mape,
})
forecast.to_csv(REPORTS / "NIGHT_DEMAND_FORECAST.csv", index=False)

# Simple 4-week future forecast using the most recent weekly observation.
last_week = night_weekly.iloc[-1]
future_index = pd.date_range(night_weekly.index[-1] + pd.offsets.Week(weekday=6), periods=4, freq="W-SUN")
future = pd.DataFrame({
    "forecast_week": future_index.astype(str),
    "forecast_night_orders": [float(last_week)] * 4,
    "method": "naive-last-observation",
})
future.to_csv(REPORTS / "NIGHT_DEMAND_FORECAST_4_WEEK.csv", index=False)

# Bonus A: descriptive customer-level day activity for night versus no-night customers.
customer_night = orders.groupby(["customer_id", "night"]).size().unstack(fill_value=0).reindex(columns=[False, True], fill_value=0)
customer_night.columns = ["day_orders", "night_orders"]
customer_night["night_customer"] = customer_night["night_orders"] > 0
day_gmv = orders[~orders["night"]].groupby("customer_id")["gmv"].sum()
customer_night["day_gmv"] = day_gmv
bonus_a = (customer_night.groupby("night_customer")
           .agg(customers=("day_orders", "size"),
                day_orders_per_customer=("day_orders", "mean"),
                day_gmv_per_customer=("day_gmv", "mean"))
           .reset_index())
bonus_a.to_csv(REPORTS / "BONUS_A_NIGHT_USERS_DAY_ACTIVITY.csv", index=False)

print(forecast.to_string(index=False))
print(bonus_a.to_string(index=False))
