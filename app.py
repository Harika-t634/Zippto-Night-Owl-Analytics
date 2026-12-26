from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import json

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"


@st.cache_data
def load_orders():
    usecols = [
        "order_id","customer_id","store_id","city","created_at_ist","status","gmv","discount",
        "delivery_fee","promised_minutes","delivered_minutes","is_test"
    ]
    orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv", usecols=lambda c: c in usecols)
    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    orders["week"] = orders["created_at_ist"].dt.to_period("W-SUN").astype(str)
    orders["hour"] = orders["created_at_ist"].dt.hour
    orders["hour_band"] = pd.cut(
        orders["hour"], [-1, 3, 7, 11, 15, 19, 23],
        labels=["00-03", "04-07", "08-11", "12-15", "16-19", "20-23"],
    ).astype(str)
    experiment = pd.read_csv(BASE / "experiment_assignment.csv")
    return orders.merge(experiment, on="customer_id", how="left")


@st.cache_data
def load_refunds():
    usecols = ["order_id","customer_id","store_id","city","created_at_ist","status","gmv","hour","is_night"]
    refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
    refunds = refunds[[c for c in usecols if c in refunds.columns]]
    refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    refunds["week"] = refunds["created_at_ist"].dt.to_period("W-SUN").astype(str)
    refunds["hour"] = refunds["created_at_ist"].dt.hour
    refunds["hour_band"] = pd.cut(
        refunds["hour"], [-1, 3, 7, 11, 15, 19, 23],
        labels=["00-03", "04-07", "08-11", "12-15", "16-19", "20-23"],
    ).astype(str)
    experiment = pd.read_csv(BASE / "experiment_assignment.csv")
    return refunds.merge(experiment, on="customer_id", how="left")


st.set_page_config(page_title="ZIPTTO NIGHT OWL", layout="wide")
st.markdown(
    "<style>.block-container{padding-top:1.5rem}.metric-card{background:#f7f9fc;padding:16px;border-radius:8px}</style>",
    unsafe_allow_html=True,
)

orders = load_orders()
refunds = load_refunds()
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

st.title("ZIPTTO NIGHT OWL")
st.caption("Late-Night Delivery Profitability & Customer Behaviour Intelligence")

with st.sidebar:
    st.header("Filters")
    city = st.multiselect("City", sorted(orders["city"].dropna().unique()))
    hour_band = st.multiselect("Hour band", sorted(orders["hour_band"].dropna().unique()))
    week = st.multiselect("Week", sorted(orders["week"].dropna().unique()))
    experiment_group = st.multiselect(
        "Experiment group", sorted(orders["experiment_group"].dropna().unique())
    )
    since_launch = st.toggle("Since launch", value=True)

filtered = orders.copy()
if city:
    filtered = filtered[filtered["city"].isin(city)]
if hour_band:
    filtered = filtered[filtered["hour_band"].isin(hour_band)]
if week:
    filtered = filtered[filtered["week"].isin(week)]
if experiment_group:
    filtered = filtered[filtered["experiment_group"].isin(experiment_group)]
if since_launch:
    filtered = filtered[filtered["created_at_ist"] >= launch]

if filtered.empty:
    st.warning("No delivered orders match the selected filters.")
    st.stop()

filtered["night"] = filtered["hour"] < 4
gmv = filtered["gmv"].sum()
refund_filtered = refunds.copy()
if since_launch:
    refund_filtered = refund_filtered[refund_filtered["created_at_ist"] >= launch]
if city:
    refund_filtered = refund_filtered[refund_filtered["city"].isin(city)]
if hour_band:
    refund_filtered = refund_filtered[refund_filtered["hour_band"].isin(hour_band)]
if week:
    refund_filtered = refund_filtered[refund_filtered["week"].isin(week)]
if experiment_group:
    refund_filtered = refund_filtered[refund_filtered["experiment_group"].isin(experiment_group)]
net_gmv = gmv + refund_filtered["gmv"].sum()
refund_rate = 100 * abs(refund_filtered["gmv"].sum()) / gmv if gmv else 0
eligible = filtered["delivered_minutes"].notna() & filtered["promised_minutes"].notna()
on_time = 100 * (
    filtered.loc[eligible, "delivered_minutes"] <= filtered.loc[eligible, "promised_minutes"]
).mean() if eligible.any() else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Delivered orders", f"{len(filtered):,}")
k2.metric("GMV", f"₹{gmv:,.0f}")
k3.metric("Net GMV", f"₹{net_gmv:,.0f}")
k4.metric("AOV", f"₹{gmv / len(filtered):,.2f}")

k5, k6, k7, k8 = st.columns(4)
k5.metric("Night order share", f"{100 * filtered['night'].mean():.2f}%")
k6.metric("On-time", f"{on_time:.2f}%")
k7.metric("Refund rate", f"{refund_rate:.2f}%")
night_customers = filtered[filtered["night"]].groupby("customer_id").size()
repeat_rate = 100 * (night_customers >= 2).mean() if len(night_customers) else 0
k8.metric("Night repeat rate", f"{repeat_rate:.2f}%")

# Unit economics from the supplied cost sheet and rider table.
with (BASE / "cost_sheet.json").open() as f:
    cost_sheet = json.load(f)
rider_cost = pd.read_csv(BASE / "cost_rider_by_hour.csv")
econ = filtered.merge(rider_cost, on="hour", how="left")
econ["net_revenue"] = cost_sheet["gross_margin_on_goods"] * (econ["gmv"] - econ["discount"]) + econ["delivery_fee"]
econ["packaging_cost"] = cost_sheet["packaging_cost_per_order"]
econ["pre_fixed_contribution"] = econ["net_revenue"] - econ["rider_cost_per_order"] - cost_sheet["packaging_cost_per_order"]
_all_orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
_all_orders["created_at_ist"] = pd.to_datetime(_all_orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
_since_launch_nights = _all_orders[
    (_all_orders["created_at_ist"] >= launch)
    & (_all_orders["created_at_ist"].dt.hour < 4)
].shape[0]
night_store_cost_per_order = (
    int(pd.read_csv(BASE / "stores.csv")["night_enabled"].sum())
    * 56
    * cost_sheet["night_store_cost_per_store_per_night_inr"]
    / _since_launch_nights
)
econ["allocated_night_store_cost"] = econ["night"].map({True: night_store_cost_per_order, False: 0})
econ["contribution"] = econ["pre_fixed_contribution"] - econ["allocated_night_store_cost"]

e1, e2 = st.columns(2)
e1.metric("Contribution margin", f"₹{econ['contribution'].sum():,.0f}")
e2.metric("Contribution margin per order", f"₹{econ['contribution'].mean():,.2f}")

city_cm = econ.groupby("city", as_index=False)["contribution"].sum()
segment_cm = econ.groupby("night", as_index=False)["contribution"].mean()
segment_cm["segment"] = segment_cm["night"].map({True: "Night", False: "Day"})
hour_band_cm = econ.groupby("hour_band", as_index=False)["contribution"].mean()

c1, c2 = st.columns(2)
c1.plotly_chart(px.bar(city_cm, x="city", y="contribution", title="Contribution margin by city"), use_container_width=True)
c2.plotly_chart(px.bar(segment_cm, x="segment", y="contribution", title="Night versus day margin per order"), use_container_width=True)
st.plotly_chart(px.bar(hour_band_cm, x="hour_band", y="contribution", title="Contribution margin by hour band"), use_container_width=True)

left, right = st.columns(2)
night_counts = filtered.groupby("night").size().rename({False: "Day", True: "Night"})
left.plotly_chart(px.bar(x=night_counts.index, y=night_counts.values, labels={"x": "Segment", "y": "Orders"}, title="Night versus day orders"), use_container_width=True)
hour_counts = filtered.groupby("hour").size().reset_index(name="orders")
right.plotly_chart(px.bar(hour_counts, x="hour", y="orders", title="Orders by hour"), use_container_width=True)

left, right = st.columns(2)
city_gmv = filtered.groupby("city", as_index=False)["gmv"].sum()
left.plotly_chart(px.bar(city_gmv, x="city", y="gmv", title="GMV by city"), use_container_width=True)
net_city = city_gmv.merge(
    refund_filtered.groupby("city", as_index=False)["gmv"].sum().rename(columns={"gmv": "refund"}),
    on="city", how="left",
).fillna({"refund": 0})
net_city["net_gmv"] = net_city["gmv"] + net_city["refund"]
right.plotly_chart(px.bar(net_city, x="city", y="net_gmv", title="Net GMV by city"), use_container_width=True)

weekly = filtered.groupby(["week", "night"]).size().reset_index(name="orders")
st.plotly_chart(px.line(weekly, x="week", y="orders", color=weekly["night"].map({False: "Day", True: "Night"}), title="Weekly order trend"), use_container_width=True)

weekly_gmv = filtered.groupby("week", as_index=False)["gmv"].sum()
st.plotly_chart(px.line(weekly_gmv, x="week", y="gmv", title="Weekly GMV trend"), use_container_width=True)

refund_filtered = refund_filtered.copy()
refund_filtered["night"] = refund_filtered["hour"] < 4
refund_chart = refund_filtered.assign(refunded_gmv=lambda x: x["gmv"].abs()).groupby("night", as_index=False)["refunded_gmv"].sum()
refund_chart["segment"] = refund_chart["night"].map({True: "Night", False: "Day"})
st.plotly_chart(px.bar(refund_chart, x="segment", y="refunded_gmv", title="Refunded GMV by night/day"), use_container_width=True)

experiment_results = pd.read_csv(BASE / "reports" / "EXPERIMENT_RESULTS.csv")
experiment_chart = experiment_results[experiment_results["metric"].isin(["night_orders", "day_orders", "overall_orders"])]
experiment_chart = experiment_chart.melt(
    id_vars="metric",
    value_vars=["control_estimate", "treatment_estimate"],
    var_name="group",
    value_name="estimate",
)
experiment_chart["group"] = experiment_chart["group"].map({
    "control_estimate": "Control",
    "treatment_estimate": "Free delivery",
})
st.plotly_chart(px.bar(experiment_chart, x="metric", y="estimate", color="group", barmode="group", title="Experiment treatment versus control"), use_container_width=True)

weekly_exp = pd.read_csv(BASE / "reports" / "EXPERIMENT_WEEKLY.csv")
st.plotly_chart(px.line(weekly_exp, x="week", y="night_orders_per_user", color="experiment_group", title="Weekly experiment night-order rate"), use_container_width=True)

on_time_segment = (
    filtered.assign(
        on_time=lambda x: x["delivered_minutes"].notna()
        & x["promised_minutes"].notna()
        & (x["delivered_minutes"] <= x["promised_minutes"])
    ).groupby("night", as_index=False)
    .agg(on_time_pct=("on_time", "mean"))
)
on_time_segment["segment"] = on_time_segment["night"].map({True: "Night", False: "Day"})
on_time_segment["on_time_pct"] *= 100
st.plotly_chart(px.bar(on_time_segment, x="segment", y="on_time_pct", title="On-time delivery comparison"), use_container_width=True)

repeat_customer = (
    filtered[filtered["night"]]
    .groupby("customer_id")
    .size()
    .rename("night_orders")
    .reset_index()
)
repeat_customer["repeat_segment"] = repeat_customer["night_orders"].ge(2).map({True: "2+ night orders", False: "1 night order"})
repeat_chart = repeat_customer.groupby("repeat_segment", as_index=False).size().rename(columns={"size": "customers"})
st.plotly_chart(px.bar(repeat_chart, x="repeat_segment", y="customers", title="Night repeat customer analysis"), use_container_width=True)

waterfall = go.Figure(go.Waterfall(
    orientation="v",
    x=["GMV", "Discount impact", "Net revenue", "Rider", "Packaging", "Contribution"],
    y=[
        gmv,
        -filtered["discount"].sum(),
        econ["net_revenue"].sum(),
        -econ["rider_cost_per_order"].sum(),
        -econ["packaging_cost"].sum(),
        econ["contribution"].sum(),
    ],
    measure=["relative", "relative", "total", "relative", "relative", "total"],
))
waterfall.update_layout(title="Revenue-to-margin waterfall")
st.plotly_chart(waterfall, use_container_width=True)

store_nights = pd.read_csv(BASE / "reports" / "STORE_NIGHT_CALENDAR.csv")
store_nights["night_date"] = pd.to_datetime(store_nights["night_date"], utc=True)
store_nights_chart = store_nights.groupby("night_order_count", as_index=False).size().rename(columns={"size": "store_nights"})
st.plotly_chart(px.bar(store_nights_chart, x="night_order_count", y="store_nights", title="Store-night cost analysis (including zero-order nights)"), use_container_width=True)

st.subheader("Underlying filtered records")
st.dataframe(filtered.head(500), use_container_width=True)
st.download_button(
    "Download filtered CSV",
    filtered.to_csv(index=False),
    file_name="zippto_filtered_delivered_orders.csv",
    mime="text/csv",
)

st.subheader("Ask the data — controlled questions")
question = st.selectbox(
    "Choose an approved question",
    [
        "Which city loses the most money at night?",
        "What is the night order share?",
        "Did free delivery increase night orders?",
    ],
)
if question == "Which city loses the most money at night?":
    economics = pd.read_csv(BASE / "reports" / "UNIT_ECONOMICS_BY_NIGHT_CITY.csv")
    night_city = economics.sort_values("contribution_per_order").iloc[0]
    st.caption("Logic: join night orders to rider cost, apply net-revenue and packaging rules, allocate store-night cost, then minimum by city.")
    st.code("night_city = unit_economics_night.groupby('city')['contribution_per_order'].mean().idxmin()", language="python")
    st.write(f"{night_city['city']}: contribution per order ₹{night_city['contribution_per_order']:,.2f}")
elif question == "What is the night order share?":
    st.caption("Logic: night 00:00–03:59 IST; divide night delivered orders by all filtered delivered orders.")
    st.code("100 * filtered_orders['hour'].lt(4).mean()", language="python")
    st.write(f"{100 * filtered['night'].mean():.2f}% of filtered delivered orders")
else:
    experiment = pd.read_csv(BASE / "reports" / "EXPERIMENT_RESULTS.csv")
    row = experiment.loc[experiment["metric"] == "night_orders"].iloc[0]
    st.caption("Logic: assigned-user denominator; total eligible night orders divided by all assigned users in group.")
    st.code("free_night_per_user / control_night_per_user - 1", language="python")
    st.write(
        f"Control {row['control_estimate']:.6f}; free delivery {row['treatment_estimate']:.6f}; "
        f"relative lift {row['relative_lift_pct']:.2f}%."
    )
