# 20-minute walkthrough guide

## 1. Data-cleaning decision (2-3 minutes)
Explain that `order_id` is the deduplication key, the first occurrence is retained, and excess occurrences are audited rather than silently discarded. Test rows are excluded using the source `is_test` flag. Refunds remain separate negative `-R` rows.

## 2. Mixed UTC and IST timestamps (2-3 minutes)
Legacy POS records ending in Z are UTC and converted to Asia/Kolkata. App naive timestamps are localized as IST based on source-system evidence. Night/day classification occurs only after normalization.

## 3. Night/day classification (1-2 minutes)
Night is 00:00-03:59 IST inclusive. The launch cutoff is 28 September 2026 00:00 Asia/Kolkata.

## 4. Contribution margin (2-3 minutes)
Net revenue follows the supplied cost sheet: 22% of (GMV-discount) plus delivery fee. Contribution subtracts rider cost, packaging and applicable allocated night-store cost.

## 5. Zero-order store-nights (1-2 minutes)
Enabled store-nights are charged for every calendar night in the operating period, including store-nights with no orders. Fixed cost is allocated transparently and not limited to active order nights.

## 6. Randomisation (2 minutes)
Assignment is customer-level. Assignment uniqueness and balance checks are required before treatment conclusions. Zero-order users remain in assigned-user denominators.

## 7. User-level inference (1-2 minutes)
Orders are observations nested within users, so treatment inference uses assigned users as independent units. Bootstrap/robust methods are preferred for skewed count outcomes.

## 8. Confidence intervals and p-values (1-2 minutes)
The experiment script reports Welch tests or chi-square where appropriate and percentile bootstrap intervals for count outcomes. Multiple outcomes require cautious interpretation.

## 9. Novelty effects (1 minute)
Weekly free/control rates are reported for trend review. The available design does not support strong novelty or persistence claims.

## 10. Dashboard filters (1 minute)
City, hour-band, week, experiment and since-launch filters rebuild KPI/charts from the filtered delivered-order frame.

## 11. AI limitation/error (1 minute)
A downstream timezone issue was found and corrected: parsing timezone-aware IST strings with UTC-only assumptions could misclassify night hours. Downstream scripts now convert explicitly to Asia/Kolkata.

## 12. CFO recommendation (1 minute)
Do not scale the current night service unchanged. Require a measured pilot and intervention because night contribution margin is negative under the stated allocation, while the experiment shows demand lift.
