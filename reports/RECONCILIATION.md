# Independent 12-answer reconciliation

An independent Python pass reconciles the available 12-answer outputs against explicit reference values and passes 15 checks including Q1, Q3-Q5, Q8-Q12 and store-night calendar allocation.

The reconciliation script is `reconcile_answers.py`; machine-readable output is `reports/RECONCILIATION_12.csv`.

Results:
- All reconciled checks passed.
- Store-night calendar: 896 enabled store-nights (16 enabled stores × 56 enumerated observed calendar nights).
- Allocated night-store cost: ₹70.231401 per night order.

This reconciliation is not yet a full SQL/Python cross-check for every city-level answer or the complete contribution-margin waterfall.
