from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

raw = pd.read_csv(BASE / "orders.csv")
customers = pd.read_csv(BASE / "customers.csv")
stores = pd.read_csv(BASE / "stores.csv")
riders = pd.read_csv(BASE / "riders.csv")
experiment = pd.read_csv(BASE / "experiment_assignment.csv")

city_aliases = raw["city"].dropna().astype(str).str.strip().str.lower().value_counts()
utc = raw["created_at"].astype(str).str.endswith("Z")
refunds = raw["status"].eq("REFUNDED")
tests = raw["is_test"].fillna(False).astype(bool)
duplicate_excess = raw["order_id"].duplicated().sum()

checks = [
    ("raw_order_rows", len(raw), "source", "none"),
    ("duplicate_excess_order_ids", int(duplicate_excess), "keep first order_id", "audit and remove excess"),
    ("test_rows", int(tests.sum()), "is_test=true", "exclude"),
    ("UTC_raw_rows", int(utc.sum()), "created_at ends Z", "convert UTC to IST"),
    ("refund_rows", int(refunds.sum()), "status=REFUNDED", "retain separate negative transactions"),
]
rows = []
for issue, affected, rule, treatment in checks:
    rows.append({"issue": issue, "rows_affected": affected, "identification_rule": rule, "treatment": treatment})

orphan_customer = (~raw["customer_id"].isin(customers["customer_id"])).sum()
orphan_store = (~raw["store_id"].isin(stores["store_id"])).sum()
orphan_rider = (~raw["rider_id"].isin(riders["rider_id"])).sum()
rows += [
    {"issue":"orphan_customer_ids","rows_affected":int(orphan_customer),"identification_rule":"customer_id not in customers","treatment":"exclude or investigate"},
    {"issue":"orphan_store_ids","rows_affected":int(orphan_store),"identification_rule":"store_id not in stores","treatment":"exclude or investigate"},
    {"issue":"orphan_rider_ids","rows_affected":int(orphan_rider),"identification_rule":"rider_id not in riders","treatment":"exclude or investigate"},
]
pd.DataFrame(rows).to_csv(REPORTS/"DATA_QUALITY_AUDIT_COUNTS.csv", index=False)
city_aliases.rename_axis("raw_city").reset_index(name="rows").to_csv(REPORTS/"CITY_ALIAS_COUNTS.csv", index=False)

experiment_conflicts = experiment.groupby("customer_id").size()
summary = pd.DataFrame([{
    "raw_rows": len(raw),
    "duplicate_excess": int(duplicate_excess),
    "test_rows": int(tests.sum()),
    "utc_rows": int(utc.sum()),
    "refund_rows": int(refunds.sum()),
    "orphan_customer_rows": int(orphan_customer),
    "orphan_store_rows": int(orphan_store),
    "orphan_rider_rows": int(orphan_rider),
    "duplicate_assignments": int(experiment_conflicts.gt(1).sum()),
}])
invalid_status = (~raw["status"].isin(["DELIVERED","REFUNDED","CANCELLED"])).sum()
missing_required = raw[["order_id","customer_id","store_id","created_at","gmv","status"]].isna().any(axis=1).sum()
negative_delivered = ((raw["status"]=="DELIVERED") & (raw["gmv"]<0)).sum()
zero_delivered = ((raw["status"]=="DELIVERED") & (raw["gmv"]==0)).sum()
missing_delivered_minutes = ((raw["status"]=="DELIVERED") & raw["delivered_minutes"].isna()).sum()
missing_promised_minutes = ((raw["status"]=="DELIVERED") & raw["promised_minutes"].isna()).sum()
summary["invalid_status_rows"] = int(invalid_status)
summary["missing_required_rows"] = int(missing_required)
summary["negative_delivered_gmv_rows"] = int(negative_delivered)
summary["zero_delivered_gmv_rows"] = int(zero_delivered)
summary["delivered_missing_duration_rows"] = int(missing_delivered_minutes)
summary["delivered_missing_promised_rows"] = int(missing_promised_minutes)
summary.to_csv(REPORTS/"DATA_QUALITY_SUMMARY.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
print(summary.to_string(index=False))
