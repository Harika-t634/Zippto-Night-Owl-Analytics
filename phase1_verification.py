from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
raw = pd.read_csv(base/"orders.csv")
clean = pd.read_csv(base/"data/processed/cleaned_delivered_orders.csv")
refunds = pd.read_csv(base/"data/processed/cleaned_refunds.csv")
customers = pd.read_csv(base/"customers.csv")
stores = pd.read_csv(base/"stores.csv")
riders = pd.read_csv(base/"riders.csv")

refund_source = raw[raw["status"].eq("REFUNDED")]
refund_negatives = refund_source["gmv"].lt(0).sum()
refund_base_ids = raw["order_id"].astype(str).str.replace(r"-R$", "", regex=True)
refund_linkable = refund_source["order_id"].astype(str).str.replace(r"-R$", "", regex=True).isin(set(raw["order_id"].astype(str))).sum()

utc_representative = raw.loc[raw["created_at"].astype(str).str.endswith("Z")].head(3)[["created_at","source_system"]]
ist_representative = raw.loc[~raw["created_at"].astype(str).str.endswith("Z")].head(3)[["created_at","source_system"]]

city_raw = raw["city"].astype(str).str.strip().str.lower()
canonical = {"bengaluru","bangalore","blr","mumbai","bombay","gurugram","gurgaon","hyderabad","hyd"}
mapped_aliases = city_raw.isin(canonical).sum()

rows = [
{"stage":"Raw orders","rows":len(raw),"rule":"source file"},
{"stage":"Duplicate excess removed","rows":int(raw["order_id"].duplicated().sum()),"rule":"keep first order_id occurrence"},
{"stage":"Test rows identified","rows":int(raw["is_test"].fillna(False).astype(bool).sum()),"rule":"is_test=true"},
{"stage":"Refund rows identified","rows":len(refund_source),"rule":"status=REFUNDED"},
{"stage":"Refund rows with negative GMV","rows":int(refund_negatives),"rule":"status=REFUNDED and GMV<0"},
{"stage":"Refund suffix rows linkable to source order ID","rows":int(refund_linkable),"rule":"base order_id exists after removing -R"},
{"stage":"UTC raw rows","rows":int(raw["created_at"].astype(str).str.endswith("Z").sum()),"rule":"created_at ends Z"},
{"stage":"City values in documented alias set","rows":int(mapped_aliases),"rule":"canonical alias mapping"},
{"stage":"Cleaned delivered orders","rows":len(clean),"rule":"deduplicated, non-test, status=DELIVERED"},
]
pd.DataFrame(rows).to_csv(base/"reports"/"PHASE1_BEFORE_AFTER.csv", index=False)

with (base/"reports"/"PHASE1_DQ_DETAILS.md").open("w",encoding="utf8") as f:
    def md_table(frame):
        cols=list(frame.columns)
        out=["| "+" | ".join(map(str,cols))+" |","| "+" | ".join(["---"]*len(cols))+" |"]
        for _,r in frame.iterrows():
            out.append("| "+" | ".join(str(x) for x in r.tolist())+" |")
        return "\n".join(out)
    f.write("# Phase 1 data-quality verification\n\n")
    f.write(md_table(pd.DataFrame(rows)))
    f.write("\n\n## UTC representative records\n\n")
    f.write(md_table(utc_representative))
    f.write("\n\n## IST/naive representative records\n\n")
    f.write(md_table(ist_representative))
    f.write("\n\n## Refund/linkage evidence\n\n")
    f.write(f"- REFUNDED rows: {len(refund_source)}\n")
    f.write(f"- REFUNDED rows with negative GMV: {refund_negatives}\n")
    f.write(f"- REFUNDED rows whose -R base order ID exists in raw order_id: {refund_linkable}\n")
    f.write("- Negative GMV is evidence for refund representation; REFUNDED status plus negative GMV is used, not GMV sign alone.\n")

print(pd.DataFrame(rows).to_string(index=False))
