# Data quality report

The supplied `orders.csv` contains 340,249 raw rows, 3,702 excess `order_id` occurrences under the documented keep-first rule, 917 test rows, 102,224 rows with UTC/legacy POS timestamps, city aliases, separate negative refund rows and refund/delivered status separation.

## Rules
- Exact and conflicting repeats: `order_id` is the deduplication key; the first occurrence is retained and excess occurrences are audited.
- Test records: `is_test=true` records are excluded.
- Cities: whitespace/case aliases map to Bengaluru, Mumbai, Gurugram and Hyderabad.
- Timestamps: legacy POS Z timestamps are UTC and converted to Asia/Kolkata; app naive timestamps are evidence-based IST and localized.
- Refunds: retained as separate negative rows; refund rows are excluded from delivered orders and linked by the base order ID when available.
- Cancelled rows: not included in delivered-order business measures.

See `data/processed/cleaning_audit.csv` for the current counts. This report does not claim that every source anomaly was automatically resolved; unresolved ambiguous source rows are to be reviewed rather than silently deleted.
