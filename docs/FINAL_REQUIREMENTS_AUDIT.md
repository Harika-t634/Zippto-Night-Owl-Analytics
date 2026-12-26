# Final requirements audit

Audit basis: existing repository, raw dataset and current executable scripts on 25 December 2026.

| Requirement | Original expectation | Existing implementation | Missing work / verified limitation | Final status |
|---|---|---|---|---|
| M1 data quality | Document and treat duplicates, city aliases, timestamps, refunds, test orders and invalid data | Cleaning script, processed files and initial audit exist | Full issue-by-issue before/after audit, refund linkage and invalid FK/orphan checks need independent completion | FAIL – partial |
| M2 unit economics | Reconcile GMV, discounts, net revenue, rider, packaging and store-night costs | Unit economics script and outputs exist | Fixed calendar is partly hard-coded/ambiguous; reconcile 56 vs 57 nights and city-level costs | FAIL – partial |
| M2 unit economics – store-night priority | Complete store-night calendar with zero-order nights | `store_night_calendar.py`, `sql/10_store_night_calendar.sql` and reconciliation outputs now exist | Calendar period verified: 56 inclusive dates (28 Sep–22 Nov) in cleaned since-launch data; 16 enabled stores; 896 store-nights; 2,060,800 fixed cost reconciles in allocation | PARTIAL – independent SQL/Python report still needs final review |
| M3 12 questions – rerun | Dynamic final table for all 12 | `final_answers.py`, `12_BUSINESS_ANSWERS_FINAL.*` | 12 records generated; independent final SQL/Python reconciliation remains partial | NOT VERIFIED |
| M4 experiment – rerun | Extended assigned-user outcomes | `experiment_extended.py`, `EXPERIMENT_EXTENDED_RESULTS.csv` | Outcomes include conversion, frequency, GMV, net revenue, contribution, AOV and refund rate; full weekly interaction/multiple-comparison report remains incomplete | PARTIAL |
| M3 12 questions | Twelve answers, units, filters, SQL and validation | Answer outputs and partial SQL exist | Complete independently executable SQL/Python reconciliation for all 12 | FAIL – partial |
| M3 12 questions – final table | Complete 12-question dynamic table | `final_answers.py` and `12_BUSINESS_ANSWERS_FINAL.*` now exist | Independent SQL/Python final table still requires final review | NOT VERIFIED |
| M4 experiment | User-level checks, outcomes, inference and novelty | Experiment and randomisation scripts exist | AOV/net revenue/margin/refund outcomes and interaction/multiple-comparison treatment need fuller completion | FAIL – partial |
| M5 dashboard | 16 required visual/KPIs/filter/drill-down behaviors | Streamlit app exists and locally/publicly loaded | Not every listed required chart and drill-down is implemented or end-to-end tested; public filters need verification | FAIL – partial |
| M6 CFO memo | One-page evidence-backed CFO memo | Markdown/PDF memo exists | Local PDF structure verified as 1 page and required sections present; exact number reconciliation/public report count still needs final review | NOT VERIFIED – partially verified |
| M7 AI judgment | Honest specific AI assistance/error/limitations | AI judgment document exists | Specific actual limitation is described | PASS – based on documented actual timezone issue |
| Bonus A | Night versus no-night customer daytime activity | Forecast/bonus script includes customer-level comparison | Appropriate time windows/pre-period and statistical interpretation need fuller treatment | FAIL – partial |
| Bonus B | Chronological 4-week forecast with baseline and metrics | Weekly baseline holdout and metrics exist | Only 2-week holdout and limited-history caveat; 4-week future forecast/prediction interval not complete | FAIL – partial |
| Bonus C | Controlled Ask-the-Data | Rule-based dropdown exists | Only 3 approved questions and no displayed query/filters/supporting logic consistently | FAIL – partial |
| Public GitHub | Public repository, source, README, requirements | Public repository exists | Final source/processed data, repository date and remote status need fresh browser check | NOT VERIFIED |
| Public dashboard | Public app opens and works | Public Streamlit URL exists | Fresh public interaction/runtime verification required | NOT VERIFIED |
| Public report | Public report link opens | GitHub PDF page exists | Public report accessibility and memo numbers require fresh verification | NOT VERIFIED |

## 2026-12-25 continuation status
- M1: PARTIAL; raw data-quality counts and FK/orphan checks are generated in `data_quality_audit.py`, but final cleaning audit reconciliation remains not fully independently executed.
- M2: PARTIAL; store-night calendar and reconciliation implemented, city/overall fixed-cost review present.
- M3: NOT VERIFIED in full; final 12-answer generator exists and covered reconciliation passed, but complete executable SQL/Python parity for all 12 remains pending.
- M4: PARTIAL; extended outcomes and novelty interaction added, with limitations documented.
- M5: NOT VERIFIED for complete public 16-view/filter/drill-down acceptance; public load and default KPIs observed.
- M6: PARTIAL; local PDF is 1 page and required sections are present; exact number reconciliation and dedicated public report remain pending.
- M7: PASS for the documented genuine timezone limitation.
- Bonuses: PARTIAL/NOT VERIFIED as implemented coverage is incomplete.
- Public GitHub/dashboard/report: repository and pages opened; full post-change dashboard interaction and dedicated report hosting remain not verified.
- Latest public dashboard check: Streamlit public URL was observed operational and default/city/hour-band combined values were browser-verified; remaining full browser coverage is incomplete.
- External routing accepted: report link uses the public GitHub CFO_MEMO.pdf page; Streamlit resource-limit limitation is accepted rather than represented as resolved.

## Verified evidence already present
- Raw `orders.csv`: 340,249 rows in current data profile.
- 102,224 raw rows end in Z.
- 3,702 excess duplicate `order_id` occurrences under keep-first rule.
- 917 source rows flagged `is_test=true`.
- 316,981 cleaned delivered rows in current cleaned output.
- 42,000 unique experiment assignments, 0 duplicate assignments in current randomisation script.
- 15 reconciliation checks pass in `reconcile_answers.py`.

## Critical findings
1. `sql/12_business_answers.sql` Q6 uses 57 store-nights in one expression while reconciliation/unit economics use 56/896 in their current outputs. This is inconsistent and must not be presented as reconciled.
2. Cleaning audit should not be treated as complete solely because files exist; exact invalid-field/FK/refund-linkage counts are not fully demonstrated.
3. Dashboard unit economics fixed-cost allocation is separate from a complete store-night calendar and may not respond to filters correctly.
4. Public claims require browser verification after the latest repository push.

## Final requirement status
| Item | Status |
|---|---|
| M1 data quality | FAIL – partial |
| M2 unit economics | FAIL – partial |
| M3 twelve questions | NOT VERIFIED – substantial reconciliation, final answer-table review required |
| M4 experiment | FAIL – partial |
| M5 dashboard | NOT VERIFIED – public app loaded, complete required set not verified |
| M6 CFO memo | NOT VERIFIED – PDF page count/content reconciliation required |
| M7 AI judgment | PASS – documented actual limitation |
| Bonus A | FAIL – partial |
| Bonus B | FAIL – partial |
| Bonus C | FAIL – partial |
| Public GitHub | NOT VERIFIED after latest changes |
| Public dashboard | PASS for fresh public load observed |
| Public report | NOT VERIFIED |
