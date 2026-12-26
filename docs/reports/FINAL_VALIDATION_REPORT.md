# Presentation review validation

Review date: 26 Dec 2026. This is a presentation and evidence consistency check; the full analysis pipeline was not rerun.

| Area | Result | Evidence | Limitation |
|---|---|---|---|
| Local tests | PASS — 17 passed in 2.60 seconds | `pytest tests -q` | Does not certify external hosting or untested dashboard interactions. |
| Twelve answers | PASS — 12 rows, all marked PASS | [Final answers CSV](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/12_BUSINESS_ANSWERS_FINAL.csv) | Q7 uses city-specific store-night allocation. |
| Population counts | PASS — 316,981 all-period rows; 173,726 since-launch rows | [Final cleaned delivered data](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/tree/main/data/processed); app default toggle | Observed full range 3 Aug–22 Nov 2026; launch cutoff 28 Sep 2026 00:00 IST. |
| Unit economics | PASS — 896 store-nights; ₹2,060,800 fixed night cost; ₹70.2314 per night order | [Waterfall](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/UNIT_ECONOMICS_WATERFALL.csv), [calendar reconciliation](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/STORE_NIGHT_RECONCILIATION.csv) | All 896 rows remain in the allocation; observed zero-order count is 0. |
| Experiment | PASS — assigned-user estimates and intervals match final outputs | [Extended results](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/EXPERIMENT_EXTENDED_RESULTS.csv), randomization/novelty outputs | Nine outcomes Holm-adjusted. Weekly interaction is descriptive; no long-term-retention claim. |
| CFO memo | PASS — one-page PDF and memo findings reconcile | [CFO PDF](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/CFO_MEMO.pdf) and Markdown source | One-page structure verified; not a visual print-proof. |
| Detailed report | PASS — three-page PDF includes requested analytical sections | [Detailed PDF](https://github.com/Harika-t634/Zippto-Night-Owl-Analytics/blob/main/reports/DETAILED_ANALYTICAL_REPORT.pdf) | No bundled dashboard screenshots; layout checked structurally. |
| Public report | PASS — Pages landing, CFO PDF, detailed PDF, answers and validation routes loaded after deployment | Pages source: `docs/index.html`, copies: `docs/reports/` | Deployment verifies report assets, not every dashboard interaction. |
| Dashboard M5 | PARTIAL | `app.py`, `DASHBOARD_FUNCTIONALITY_CHECKLIST.md` | All 16 views, every filter combination, empty states, drill-downs and downloads are not all browser-tested. |

## CFO and waterfall reconciliation
- Night contribution: -₹21.521775/order; day contribution: ₹97.174278/order.
- Night contribution: -₹631,513.43 after allocating ₹2,060,800 across 896 store-nights and 29,343 delivered night orders.
- Overall waterfall: ₹23,403,846.33 net revenue − ₹6,728,164 rider cost − ₹1,216,082 packaging − ₹2,060,800 night-store cost = ₹13,398,800.33 contribution. Refunds are reported separately and are not deducted again under the supplied cost-sheet formula.
- Night-order experiment: control 0.650129, free delivery 0.746706 per assigned user; +0.096577 difference; 95% bootstrap CI +0.064658 to +0.125838; raw p=1.66e-10; Holm-adjusted p=1.49e-9; n=20,902 and 21,098.

## Public routes
- Repository: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics
- Dashboard: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/
- GitHub Pages: https://harika-t634.github.io/Zippto-Night-Owl-Analytics/ — current landing page and report assets loaded after deployment.
