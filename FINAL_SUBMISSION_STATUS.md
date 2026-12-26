# Final submission status

Actual local HEAD verified: `d41b4079d741f393aca9828bd633bcbb63cadb56`.

| Requirement | Status | Evidence | Remaining issue |
|---|---|---|---|
| M1 Data quality | PARTIAL | `data_quality_audit.py`, `reports/DATA_QUALITY_AUDIT_COUNTS.csv`, `reports/PHASE1_BEFORE_AFTER.csv`, `reports/PHASE1_DQ_DETAILS.md` | 917 orphan customer rows were confirmed to overlap all 917 `is_test=true` rows; full cleaning pipeline/refund-link/invalid-field reconciliation should be reviewed |
| M2 Unit economics | PARTIAL | `unit_economics.py`, `store_night_calendar.py`, `reports/STORE_NIGHT_RECONCILIATION.csv` | Independent SQL/Python full waterfall and zero-order-store-night reconciliation not fully automated |
| M3 Twelve questions | PARTIAL | `final_answers.py`, `validate_12_sql_python.py`, `reports/12_QUESTIONS_VALIDATION.csv` | Covered rows pass; final executable SQL/Python completeness for all required answer fields needs final review |
| M4 Experiment | PARTIAL | `experiment_analysis.py`, `experiment_extended.py`, `novelty_analysis.py` | Full confirmatory correction, longitudinal interaction and causal limitations need final sign-off |
| M5 Dashboard | PARTIAL | `app.py`, dashboard checklist | Public app was previously observed; latest public status is resource-limit/over-capacity and full filter/drill-down verification is incomplete |
| M6 CFO memo | PARTIAL | `reports/CFO_MEMO.md`, `reports/CFO_MEMO.pdf`, `verify_cfo_pdf.py`, `reconcile_cfo.py` | Local PDF page-count structure and memo sections verified; exact public report number reconciliation and public PDF reader verification remain incomplete |
| M7 AI judgment | PASS | `docs/AI_JUDGMENT.md` | No fabricated failure; documented actual timezone limitation |
| Bonus A | PARTIAL | `forecast_and_bonus.py` | Descriptive day activity output exists; pre-period/causal limitations need final review |
| Bonus B | PARTIAL | `forecast_and_bonus.py`, forecast outputs | Limited baseline/holdout exists; complete 4-week uncertainty/seasonality not fully verified |
| Bonus C | PARTIAL | `app.py` controlled dropdown | Limited approved questions; not a fully general controlled interface |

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
11 tests passed.

## Local/public dashboard evidence
- Public Streamlit default loaded and showed 173,726 delivered orders.
- Public city filter Bengaluru + 00-03 hour-band combined filter produced 10,070 delivered orders and ₹4,806,626 GMV in browser verification.
- The full 16-view, remaining combined-filter, empty-combination, drill-down and CSV-download browser pass remains incomplete.

## Verified public links
- GitHub repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics
- GitHub CFO PDF: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/CFO_MEMO.pdf
- Streamlit URL: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/

## Public status
- GitHub repository public.
- CFO PDF GitHub page was previously opened.
- Streamlit was previously observed and later/currently reported over resource capacity; not fully verified operational.
- GitHub Pages expected URL returned 404 at verification time.

## Key analytical decisions
- Night: 00:00–03:59 IST.
- Launch cutoff: 28 September 2026 00:00 IST.
- Legacy POS Z timestamps: UTC converted to Asia/Kolkata; app naive timestamps localized as IST.
- Refund rows remain separate negative transactions and are not delivered orders.
- Duplicate rule: keep first `order_id` occurrence; excess occurrences audited.
- Store-night cost: 16 enabled stores × 56 dates = 896 store-nights; fixed cost ₹2,060,800 at ₹2,300/store-night.

## Known limitations
- Public dashboard and public report acceptance remain externally limited.
- Latest public Streamlit check: app was asleep and wake requested; operational result was not yet confirmed.
- Full M1-M6 and bonuses are not fully verified in this status.
- Do not claim 100% submission completeness.
