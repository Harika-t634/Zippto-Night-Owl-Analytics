# Presentation review validation

Review date: 26 Dec 2026. This is a presentation and evidence consistency check; the full analysis pipeline was not rerun.

| Area | Result | Evidence | Limitation |
|---|---|---|---|
| Local tests | PASS — 17 passed in 2.60 seconds | `pytest tests -q` | Does not certify untested external hosting or dashboard interactions. |
| Twelve answers | PASS — 12 rows, all marked PASS | `12_BUSINESS_ANSWERS_FINAL.csv`, `12_QUESTIONS_VALIDATION.csv`, `RECONCILIATION_12.csv` | Q7 uses city-specific store-night allocation; this differs from global night allocation. |
| Data-quality population | PASS — 340,249 raw rows; 3,702 excess duplicate IDs; 917 test rows; 10,128 linked negative REFUNDED rows; 316,981 cleaned delivered rows | `PHASE1_BEFORE_AFTER.csv`, `PHASE1_DQ_DETAILS.md`, `DATA_QUALITY_SUMMARY.csv` | Audit stages overlap and are not additive. |
| Population counts | PASS — 316,981 all-period rows versus 173,726 since-launch rows | `data/processed/cleaned_delivered_orders.csv`; `app.py` default `Since launch` toggle | Observed timestamps: 3 Aug 2026 06:00 IST–22 Nov 2026 23:59 IST; since-launch cutoff 28 Sep 2026 00:00 IST. |
| Unit economics | PASS — 896 store-nights; ₹2,060,800 fixed night cost; ₹70.2314 per 29,343 night orders | `STORE_NIGHT_RECONCILIATION.csv`, `UNIT_ECONOMICS_WATERFALL.csv`, `UNIT_ECONOMICS_BY_SEGMENT.csv` | Zero-order store-night count is 0 for this observed calendar; the cost base still includes all 896 rows. |
| Experiment | PASS — assigned-user estimates and intervals match extended results | `EXPERIMENT_EXTENDED_RESULTS.csv`, `RANDOMIZATION_VALIDATION.csv`, `NOVELTY_LIFT.csv` | Nine outcomes Holm-adjusted. Weekly interaction is descriptive; no durable-retention claim. |
| CFO memo | PASS — one-page PDF; three evidence-backed findings, recommendation, risk and action; key memo numbers reconcile | `CFO_MEMO.md`, `CFO_MEMO.pdf`, `verify_cfo_pdf.py`, `CFO_NUMBER_RECONCILIATION.csv` | Page-tree and content checks are structural/text-source checks, not a visual print-proof. |
| Detailed report | PASS — generated three-page PDF includes population split, data reconciliation, all 12 answers, complete waterfall, experiment, AI judgment, limitations and reproduction steps | `DETAILED_ANALYTICAL_REPORT.pdf`, `generate_detailed_report.py` | No bundled dashboard screenshots; PDF layout has structural, not human print-proof, review. |
| Public report content | PASS — Pages landing, CFO PDF, detailed PDF, answers and validation routes loaded after deployment | `docs/index.html`, `docs/reports/`, Pages browser/fetch check | Deployment verifies report assets; it does not verify every dashboard interaction. Use repository-hosted artifacts as fallback. |
| Dashboard M5 | PARTIAL | `app.py`, `DASHBOARD_FUNCTIONALITY_CHECKLIST.md` | Selected city and combined city/hour behavior has evidence; all 16 views, all filter combinations, empty states, drill-downs and CSV downloads are not fully browser-tested. |

## CFO and waterfall reconciliation
- Night contribution: -₹21.521775/order; day contribution: ₹97.174278/order.
- Night contribution total: -₹631,513.43; allocation: 16 stores × 56 dates × ₹2,300 = ₹2,060,800, divided by 29,343 night orders.
- Overall waterfall: ₹23,403,846.33 net revenue − ₹6,728,164 rider cost − ₹1,216,082 packaging − ₹2,060,800 night-store cost = ₹13,398,800.33 contribution. The separately displayed ₹1,895,997.19 refund amount is not subtracted again under the supplied cost-sheet net-revenue formula.
- Night-order experiment estimate: control 0.650129, free delivery 0.746706 per assigned user; +0.096577 difference, 95% bootstrap CI +0.064658 to +0.125838, raw p=1.66e-10, Holm-adjusted p=1.49e-9; n=20,902 and 21,098.

## Public routes
- Repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics
- CFO PDF in repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/CFO_MEMO.pdf
- Detailed report PDF in repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/DETAILED_ANALYTICAL_REPORT.pdf
- Dashboard: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/
- GitHub Pages: https://harika-t634.github.io/Zippto-Night-Owl-Analytics/ — current landing page and report assets loaded after deployment.
