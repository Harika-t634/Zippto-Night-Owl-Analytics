# Zippto Night Owl Analytics

Analysis of Zippto's late-night delivery economics, customer behaviour and randomized free-delivery experiment.

## Public project links
- **Dashboard:** [Streamlit app](https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/) — deployment may sleep or hit resource limits; the full dashboard acceptance remains **PARTIAL**.
- **Public report:** [GitHub Pages report](https://harika-t634.github.io/Zippto-Night-Owl-Analytics/)
- **One-page CFO memo:** [PDF on GitHub Pages](https://harika-t634.github.io/Zippto-Night-Owl-Analytics/reports/CFO_MEMO.pdf) · [PDF in this repository](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/CFO_MEMO.pdf) · [Markdown source](reports/CFO_MEMO.md)
- **Detailed analytical report:** [PDF on GitHub Pages](https://harika-t634.github.io/Zippto-Night-Owl-Analytics/reports/DETAILED_ANALYTICAL_REPORT.pdf) · [PDF in this repository](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/DETAILED_ANALYTICAL_REPORT.pdf)
- **All 12 business answers:** [Markdown](reports/12_BUSINESS_ANSWERS_FINAL.md) · [reconciled results CSV](reports/12_BUSINESS_ANSWERS_FINAL.csv)
- **Acceptance status:** [M1–M7 and bonus status](FINAL_SUBMISSION_STATUS.md)

The Pages report and PDF routes were rechecked after the latest deployment and loaded. M5 remains partial: the filters and views are implemented, but the complete 16-view, combined-filter, empty-state, drill-down and download browser pass has not been completed.

## Findings at a glance
- Night contribution is **-₹21.52 per delivered order**, versus **₹97.17 by day**, under the documented cost allocation.
- Night contribution totals **-₹631,513** after allocating ₹2,060,800 of fixed cost across 896 store-nights and 29,343 delivered night orders.
- Free delivery increased night orders per assigned user by **0.0966** (14.855%; 95% user-level bootstrap CI 0.0647–0.1258), but treatment contribution per assigned user was lower. This does not establish durable retention or justify expansion without a profitability intervention.

## Why 316,981 and 173,726 are both correct
The final cleaned delivered-order file contains **316,981** delivered orders across its full observed timestamp range, **3 Aug 2026 06:00 IST–22 Nov 2026 23:59 IST**. The dashboard defaults to its **Since launch** toggle, which filters at **28 Sep 2026 00:00 IST** and ends at the same final available timestamp. That post-cutoff population contains **173,726** orders; the remaining **143,255** orders precede launch. The two counts use different time populations, not different cleaning rules.

## Metric and data definitions
- Night is 00:00–03:59 in Asia/Kolkata. The launch cutoff is 28 Sep 2026 00:00 IST.
- Raw Z-suffixed POS timestamps are UTC and converted to IST; app timestamps without a timezone are treated as IST-local.
- Deduplication keeps the first row for each `order_id`; test orders are excluded from delivered-order analysis.
- Refunds are separate negative `REFUNDED` transactions linked using their `-R` suffix; negative GMV alone is not treated as sufficient refund evidence.
- Net revenue follows the supplied cost sheet: 22% × (GMV − discount) + delivery fee. Refunds are shown in net-GMV/refund analyses and are not deducted again from this cost-sheet contribution formula.
- Night store fixed cost is ₹2,300 per enabled store per calendar night. The global night/day model uses 16 enabled stores × 56 dates = 896 store-nights, including any zero-order nights, and spreads the total across all 29,343 delivered night orders. City comparison uses that city's enabled store-nights and night orders.

## Reproduce the analysis
Use the supplied source-data archive locally; raw customer/order inputs are not included in this public Git repository. From the repository root, with the project environment and source files in place:

```bat
.venv\Scripts\python.exe analysis.py
.venv\Scripts\python.exe unit_economics.py
.venv\Scripts\python.exe store_night_calendar.py
.venv\Scripts\python.exe final_answers.py
.venv\Scripts\python.exe validate_12_sql_python.py
.venv\Scripts\python.exe experiment_extended.py
.venv\Scripts\python.exe novelty_analysis.py
.venv\Scripts\python.exe generate_cfo_memo_pdf.py
.venv\Scripts\python.exe generate_detailed_report.py
.venv\Scripts\python.exe verify_cfo_pdf.py
.venv\Scripts\python.exe -m pytest tests -q
```

`requirements.txt` describes the lightweight dashboard runtime only. The local analysis/report environment also uses the packages required by the analysis and PDF scripts; do not treat the dashboard-only requirements file as a complete clean-room analysis lockfile.

## Project structure
- `analysis.py`, `data_quality_audit.py`: cleaning and data-quality checks.
- `unit_economics.py`, `store_night_calendar.py`: margin waterfall and fixed-cost allocation.
- `final_answers.py`, `validate_12_sql_python.py`, `sql/`: 12 business questions and SQL/Python reconciliation.
- `experiment_extended.py`, `novelty_analysis.py`: assigned-user experiment outcomes, uncertainty and weekly trend.
- `app.py`: Streamlit dashboard, filters, charts, record table and controlled Ask-the-Data questions.
- `reports/`: final analytical outputs, reconciliations, CFO memo and detailed report.
- `docs/`: dashboard guidance, AI judgment and public-report source files.

See [the detailed report](reports/DETAILED_ANALYTICAL_REPORT.pdf), [AI judgment](docs/AI_JUDGMENT.md), [dashboard checklist](docs/DASHBOARD_FUNCTIONALITY_CHECKLIST.md) and [final status](FINAL_SUBMISSION_STATUS.md) for methods, evidence and limitations.

## Interview walkthrough
For the complete beginner-friendly explanation of data cleaning, margin, experiment, forecasting and dashboard behavior, see [the project walkthrough](docs/PROJECT_WALKTHROUGH.md).
