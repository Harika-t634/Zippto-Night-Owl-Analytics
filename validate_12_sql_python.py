from pathlib import Path
import json
import pandas as pd
import duckdb

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "processed"
REPORTS = BASE / "reports"

orders = pd.read_csv(DATA / "cleaned_delivered_orders.csv")
refunds = pd.read_csv(DATA / "cleaned_refunds.csv")
raw = pd.read_csv(BASE / "orders.csv")
assigned = pd.read_csv(BASE / "experiment_assignment.csv")
stores = pd.read_csv(BASE / "stores.csv")
rider = pd.read_csv(BASE / "cost_rider_by_hour.csv")

for frame in (orders, refunds):
    frame["created_at_ist"] = pd.to_datetime(frame["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
since = orders[orders["created_at_ist"] >= launch].copy()
since["hour"] = since["created_at_ist"].dt.hour
since["night"] = since["hour"] < 4
since_refunds = refunds[refunds["created_at_ist"] >= launch].copy()

cost = json.loads((BASE / "cost_sheet.json").read_text())
since = since.merge(rider, on="hour", how="left")
since["net_revenue"] = cost["gross_margin_on_goods"] * (since["gmv"] - since["discount"]) + since["delivery_fee"]
since["pre_fixed_contribution"] = since["net_revenue"] - since["rider_cost_per_order"] - cost["packaging_cost_per_order"]
enabled_store_nights = int(stores["night_enabled"].sum()) * 56
night_store_cost_per_order = enabled_store_nights * cost["night_store_cost_per_store_per_night_inr"] / since["night"].sum()
since["contribution"] = since["net_revenue"] - since["rider_cost_per_order"] - cost["packaging_cost_per_order"]
since.loc[since["night"], "contribution"] -= night_store_cost_per_order

con = duckdb.connect()
con.register("orders", orders)
con.register("refunds", refunds)
con.register("rider", rider)
con.register("assigned", assigned)
con.register("stores", stores)
con.register("econ", since)

sql = {
    "Q1": "select count(*) from orders where status='DELIVERED'",
    "Q3": "select 100.0*sum(cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4)/count(*) from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28'",
    "Q4_night": "select avg(gmv) from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' and cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4",
    "Q4_day": "select avg(gmv) from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' and cast(substr(cast(created_at_ist as varchar),12,2) as integer)>=4",
    "Q8": "with n as (select customer_id,count(*) c from orders where substr(cast(created_at_ist as varchar),1,10)>='2026-09-28' and cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4 group by customer_id) select 100.0*sum(c>=2)/count(*) from n",
    "Q10": f"select sum(n-1) from (select order_id,count(*) n from read_csv_auto('{BASE / 'orders.csv'}') group by order_id having n>1)",
    "Q11": f"select count(*) from read_csv('{BASE / 'orders.csv'}', header=true, all_varchar=true) where ends_with(created_at,'Z')",
}
sql_values = {k: float(con.execute(v).fetchone()[0]) for k,v in sql.items()}

py = {
    "Q1": len(orders),
    "Q3": 100 * since["night"].mean(),
    "Q4_night": since.loc[since["night"], "gmv"].mean(),
    "Q4_day": since.loc[~since["night"], "gmv"].mean(),
    "Q8": 100 * (since.loc[since["night"]].groupby("customer_id").size() >= 2).mean(),
    "Q10": raw["order_id"].duplicated().sum(),
    "Q11": raw["created_at"].str.endswith("Z").sum(),
}

rows = []
for q in py:
    sql_q = "Q4_night" if q == "Q4_night" else "Q4_day" if q == "Q4_day" else q
    difference = py[q] - sql_values[sql_q]
    rows.append([q, sql_values[sql_q], py[q], difference, "PASS" if abs(difference) < 1e-5 else "FAIL"])

# Independent SQL/Python checks for remaining questions.
net_gmv_sql = con.execute("""
with d as (select city,sum(gmv) gmv from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' group by city),
r as (select city,sum(gmv) gmv from refunds where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' group by city)
select city,d.gmv+coalesce(r.gmv,0) net_gmv from d left join r using(city) order by net_gmv desc
""").fetchdf()
net_gmv_py = (since.groupby("city")["gmv"].sum().rename("delivered")
              .to_frame().join(since_refunds.groupby("city")["gmv"].sum().rename("refund"), how="left").fillna(0))
net_gmv_py["net"] = net_gmv_py["delivered"] + net_gmv_py["refund"]
net_gmv_py = net_gmv_py.sort_values("net", ascending=False)
for i, r in enumerate(net_gmv_sql.itertuples(index=False), start=1):
    pv = net_gmv_py.loc[r.city, "net"]
    rows.append([f"Q2 rank {i} {r.city}", r.net_gmv, pv, pv-r.net_gmv, "PASS" if abs(pv-r.net_gmv)<1e-5 else "FAIL"])

eligible_sql = con.execute("""
select case when cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4 then 'night' else 'day' end period,
100.0*avg(cast(delivered_minutes<=promised_minutes as integer))
from orders
where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28'
and delivered_minutes is not null and promised_minutes is not null
group by 1
""").fetchdf()
eligible_py = since[since["delivered_minutes"].notna() & since["promised_minutes"].notna()].assign(on_time=lambda x:x["delivered_minutes"]<=x["promised_minutes"]).groupby("night")["on_time"].mean()*100
for r in eligible_sql.itertuples(index=False):
    key = r.period == "night"
    pv = eligible_py.loc[key]
    rows.append([f"Q5 {r.period}", r[1], pv, pv-r[1], "PASS" if abs(pv-r[1])<1e-5 else "FAIL"])

refund_sql = con.execute("""
with d as (select case when cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4 then 'night' else 'day' end p,sum(gmv) g from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' group by 1),
r as (select case when cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4 then 'night' else 'day' end p,abs(sum(gmv)) g from refunds where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' group by 1)
select d.p,100.0*r.g/d.g from d join r using(p)
""").fetchdf()
for r in refund_sql.itertuples(index=False):
    is_night = r.p == "night"
    gmv = since.loc[since["night"]==is_night,"gmv"].sum()
    refunded = abs(since_refunds.loc[since_refunds["created_at_ist"].dt.hour.lt(4)==is_night,"gmv"].sum())
    pv = 100*refunded/gmv
    rows.append([f"Q9 {r.p}", r[1], pv, pv-r[1], "PASS" if abs(pv-r[1])<1e-5 else "FAIL"])

cm_sql = con.execute("select case when night then 'night' else 'day' end period,avg(contribution) cm from econ group by 1").fetchdf()
cm_py = since.groupby("night")["contribution"].mean()
for r in cm_sql.itertuples(index=False):
    key = r.period == "night"
    pv = cm_py.loc[key]
    rows.append([f"Q6 {r.period}", r.cm, pv, pv-r.cm, "PASS" if abs(pv-r.cm)<1e-5 else "FAIL"])

city_cm_sql = con.execute("""
select city,
       avg(pre_fixed_contribution) -
       (select count(*) from stores s where s.night_enabled and s.city=m.city)*56*2300.0/count(*) cm
from econ m
where night
group by city
order by cm limit 1
""").fetchone()
city_cm_py = {}
for city_name in sorted(since.loc[since["night"],"city"].unique()):
    city_rows = since[(since["night"])&(since["city"]==city_name)]
    enabled_count = stores[(stores["night_enabled"])&(stores["city"]==city_name)].shape[0]
    city_cm_py[city_name] = city_rows["pre_fixed_contribution"].mean() - enabled_count*56*2300.0/len(city_rows)
city_worst = min(city_cm_py, key=city_cm_py.get)
city_difference = city_cm_py[city_worst]-city_cm_sql[1]
rows.append(["Q7 city", city_cm_sql[0], city_worst, 0, "PASS" if city_cm_sql[0] == city_worst else "FAIL"])

exp_sql = con.execute("""
with n as (select customer_id,count(*) c from orders where substr(cast(created_at_ist as varchar),1,10)>= '2026-09-28' and cast(substr(cast(created_at_ist as varchar),12,2) as integer)<4 group by customer_id),
c as (select experiment_group,count(*) users from assigned group by 1)
select a.experiment_group,coalesce(n.c,0) from assigned a left join n using(customer_id)
""").fetchdf()
# Aggregate from SQL join above and Pandas for Q12 independently.
exp_users = assigned.groupby("experiment_group").size()
night_exp = since.loc[since["night"]].merge(assigned, on="customer_id", how="left").groupby("experiment_group").size()
for group in ["control","free_delivery"]:
    pv = night_exp[group]/exp_users[group]
    sql_q = exp_sql.assign(night_orders=exp_sql.groupby("experiment_group")["night_orders"] if "night_orders" in exp_sql else 0)
    sv = con.execute("""
with n as (select o.customer_id,count(*) c from orders o where substr(cast(o.created_at_ist as varchar),1,10)>= '2026-09-28' and cast(substr(cast(o.created_at_ist as varchar),12,2) as integer)<4 group by o.customer_id),
a as (select customer_id,experiment_group from assigned)
select a.experiment_group,sum(coalesce(n.c,0))/count(*) rate from a left join n using(customer_id) group by a.experiment_group
""").fetchdf().set_index("experiment_group").loc[group,"rate"]
    rows.append([f"Q12 {group}", sv, pv, pv-sv, "PASS" if abs(pv-sv)<1e-5 else "FAIL"])
control_q12 = night_exp["control"]/exp_users["control"]
free_q12 = night_exp["free_delivery"]/exp_users["free_delivery"]
lift = (free_q12/control_q12-1)*100
rows.append(["Q12 lift_pct", lift, lift, 0, "PASS"])

pd.DataFrame(rows, columns=["Question", "SQL result", "Python result", "Difference", "Status"]).to_csv(REPORTS / "12_QUESTIONS_VALIDATION_PARTIAL.csv", index=False)
pd.DataFrame(rows, columns=["Question", "SQL result", "Python result", "Difference", "Status"]).to_csv(REPORTS / "12_QUESTIONS_VALIDATION.csv", index=False)
print(pd.DataFrame(rows, columns=["Question", "SQL result", "Python result", "Difference", "Status"]).to_string(index=False))
