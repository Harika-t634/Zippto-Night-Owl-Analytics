# Final submission status

Status snapshot reviewed 26 Dec 2026. Use the repository commit history for the current revision; this document is not a fixed commit manifest.

| Requirement | Status | Evidence | Remaining limitation |
|---|---|---|---|
| M1 | PASS | `data_quality_audit.py`, `reports/DATA_QUALITY_AUDIT_COUNTS.csv`, `reports/PHASE1_BEFORE_AFTER.csv`, `reports/PHASE1_DQ_DETAILS.md` | Material rows, duplicates, test records, UTC rows, refund status and FK checks are evidenced; no invalid statuses or missing required fields remain |
| M2 | PASS | `unit_economics.py`, `store_night_calendar.py`, `reports/UNIT_ECONOMICS_WATERFALL.csv`, `reports/STORE_NIGHT_RECONCILIATION.csv` | Allocation is global by all night orders for the night/day segment; city-specific allocation is separately documented in the Q7 calculation |
| M3 | PASS | `final_answers.py`, `validate_12_sql_python.py`, `reports/12_BUSINESS_ANSWERS_FINAL.csv`, `reports/12_QUESTIONS_VALIDATION.csv` | Reconciliation covers all 12 answer records and zero material differences |
| M4 | PASS | `experiment_extended.py`, `novelty_analysis.py`, `EXPERIMENT_EXTENDED_RESULTS.csv`, `NOVELTY_*` | Results are observational/experimental within the available design; no causal claim beyond the randomized comparison |
| M5 | PARTIAL | `app.py`, public Streamlit browser, `DASHBOARD_FUNCTIONALITY_CHECKLIST.md` | City and city+00-03 browser effects verified; remaining combined filters, empty states and complete CSV/download/drill-down browser pass are incomplete |
| M6 | PASS | `reports/CFO_MEMO.md`, `reports/CFO_MEMO.pdf`, `verify_cfo_pdf.py`, `reconcile_cfo.py` | PDF is one page and memo numbers reconcile to rounded analytical outputs |
| M7 | PASS | `docs/AI_JUDGMENT.md` | Documents actual timezone/AI limitation and verification method |
| Bonus A | PASS | `forecast_and_bonus.py`, `reports/BONUS_A_NIGHT_USERS_DAY_ACTIVITY.csv` | Descriptive association only; no causal claim |
| Bonus B | PARTIAL | `forecast_and_bonus.py`, `reports/NIGHT_DEMAND_FORECAST.csv`, `reports/NIGHT_DEMAND_FORECAST_4_WEEK.csv` | Naive baseline and 2-week holdout are complete; prediction interval/robust seasonality remains limited |
| Bonus C | PARTIAL | `app.py` controlled dropdown | Three supported questions are implemented; unrestricted NLQ is intentionally not provided |

## Reproducible commands
```text
.venv\Scripts\python.exe analysis.py
.venv\Scripts\python.exe unit_economics.py
.venv\Scripts\python.exe store_night_calendar.py
.venv\Scripts\python.exe final_answers.py
.venv\Scripts\python.exe validate_12_sql_python.py
.venv\Scripts\python.exe experiment_extended.py
.venv\Scripts\python.exe novelty_analysis.py
.venv\Scripts\python.exe verify_cfo_pdf.py
.venv\Scripts\python.exe -m pytest tests -q
```

## Latest local test result
17 tests passed in 2.60 seconds on 26 Dec 2026.

## Local/public dashboard evidence
- Public Streamlit default loaded and showed 173,726 delivered orders.
- Public city filter Bengaluru + 00-03 hour-band combined filter produced 10,070 delivered orders and ₹4,806,626 GMV in browser verification.
- The full 16-view, remaining combined-filter, empty-combination, drill-down and CSV-download browser pass remains incomplete.

## Verified public links
- GitHub repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics
- GitHub CFO PDF: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/CFO_MEMO.pdf
- Streamlit URL: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/

## Public status
- GitHub Pages landing page and its current CFO/detailed PDF routes loaded after deployment; answers and validation report routes also returned content.
- GitHub repository remains the durable fallback for report artifacts; the repository-hosted CFO and detailed PDFs are linked above.
- Public Streamlit was previously observed with default 173,726 delivered orders and ₹97,003,805 GMV; do not treat that observation as current uptime.
- City and city+00-03 public filter values were previously observed.
- Before the presentation update deployed, the Pages landing page was stale and its CFO route returned 404; the updated source is now deployed and the report assets rechecked.

## Key analytical decisions
- Night: 00:00–03:59 IST.
- Launch cutoff: 28 September 2026 00:00 IST.
- Legacy POS Z timestamps: UTC converted to Asia/Kolkata; app naive timestamps localized as IST.
- Refund rows remain separate negative transactions and are not delivered orders.
- Duplicate rule: keep first `order_id` occurrence; excess occurrences audited.
- Store-night cost: 16 enabled stores × 56 dates = 896 store-nights; fixed cost ₹2,060,800 at ₹2,300/store-night.

## Known limitations
- Remaining full combined-filter, empty-state, complete 16-view, drill-down and CSV-download browser pass.
- Public Streamlit uptime can change; M5 browser coverage remains partial.
- Bonus B retains limited holdout/uncertainty coverage.
- Bonus C remains limited to three supported questions.
- Do not claim 100% submission completeness.
