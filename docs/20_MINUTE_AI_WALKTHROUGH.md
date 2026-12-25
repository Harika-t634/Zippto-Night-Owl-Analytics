# 20-minute AI walkthrough

## 0-3 minutes: business problem and architecture
- Zippto night delivery, randomized free-delivery versus control, 16 weeks.
- Raw data, cleaning, analytical outputs, unit economics, experiment, dashboard and reports.

## 3-6 minutes: difficult cleaning decisions
- `order_id` dedupe keeps the first occurrence and audits excess occurrences.
- Test orders are excluded using source `is_test=true`.
- City aliases are standardized to the four canonical cities.
- Refunds remain separate negative `-R` transaction rows and are excluded from delivered order counts.

## 6-8 minutes: UTC/IST
- Legacy POS Z timestamps are UTC and converted to Asia/Kolkata.
- App naive timestamps are localized as IST based on source-system evidence.
- Night/day classification is performed only after normalization.

## 8-11 minutes: unit economics
- Net revenue: 22% × (GMV-discount) + delivery fee.
- Contribution: net revenue - rider cost - packaging - allocated night-store cost.
- Fixed store-night cost is separate from variable order costs.
- Current fixed-cost period/denominator reconciliation remains documented rather than hidden.

## 11-14 minutes: experiment
- Assignment is at customer level.
- Independent units are assigned users; zero-order users remain in relevant denominators.
- Conversion uses a proportion test.
- Skewed frequency/margin outcomes use robust or bootstrap inference.
- Weekly novelty is descriptive unless an interaction method supports stronger claims.

## 14-17 minutes: dashboard
- City, hour-band, week, experiment and since-launch filters.
- Underlying filtered records and CSV download.
- Dashboard public/local results should be reconciled against analytical outputs.

## 17-19 minutes: AI limitation
- A genuine limitation encountered was downstream timezone parsing that could misclassify night hours if aware IST strings were treated only as UTC. Scripts now explicitly convert to Asia/Kolkata.
- Another limitation is incomplete full SQL/Python and public end-to-end coverage; this is reported rather than presented as complete.

## 19-20 minutes: recommendation
- Do not scale the current night service unchanged because night contribution is negative under the documented allocation.
- Recommend a constrained pilot restricted to viable city/hour/store combinations, with fee or cost intervention and a pre-defined contribution threshold.

## Three-line submission description
Zippto Night Owl analyzes 16 weeks of late-night delivery operations and a randomized user experiment to quantify GMV, profitability, customer behavior and treatment impact.

The project combines reproducible Python cleaning, DuckDB/SQL analytics, unit economics, user-level experiment analysis, a Streamlit dashboard and CFO reporting.

Next improvements include complete independent SQL/Python reconciliation, broader dashboard/public end-to-end verification and stronger fixed-cost and forecast validation.
