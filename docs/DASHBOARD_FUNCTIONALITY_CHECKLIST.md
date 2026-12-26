# Dashboard functionality checklist

Status values: PASS (verified), PARTIAL (implemented but not fully exercised), NOT VERIFIED (external/browser evidence unavailable).

| Item | Implementation | Status | Evidence/limitation |
|---|---|---|---|
| City filter | `app.py` sidebar multiselect | PASS (local browser) | Local default 173,726 orders changed to 58,749 for Bengaluru; GMV ₹97,003,805 changed to ₹32,768,929 |
| Hour-band filter | `app.py` sidebar multiselect | PARTIAL | Implemented; public combined testing incomplete |
| Week filter | `app.py` sidebar multiselect | PARTIAL | Implemented; public combined testing incomplete |
| Experiment-group filter | `app.py` sidebar multiselect | PARTIAL | Implemented; public combined testing incomplete |
| Since-launch/all-period switch | `app.py` toggle | PARTIAL | Implemented; public toggle effect not independently recorded |
| Delivered orders KPI | `app.py` | PASS (local/public default render observed) | Public default 173,726 since-launch view observed |
| GMV, net GMV, AOV KPIs | `app.py` | PASS (public default render observed) | Final external filter reconciliation pending |
| Night share, on-time, refund, repeat KPIs | `app.py` | PARTIAL | Rendered/implemented; independent public filter checks incomplete |
| Contribution KPIs/charts | `app.py` | PARTIAL | Implemented; cost-filter behavior needs full validation |
| Required 16 visual catalogue | `app.py` | PARTIAL | Many required views present; store-night, waterfall and all required combinations need final audit |
| Underlying records and CSV download | `app.py` | PARTIAL | Implemented; download/browser test incomplete |
| Controlled Ask the Data | `app.py` | PARTIAL | 3 rule-based questions with logic text; full approved query catalogue incomplete |
| Public deployment | Streamlit URL | PARTIAL | Public URL loaded and title/KPIs observed; post-change runtime/filter test incomplete |
