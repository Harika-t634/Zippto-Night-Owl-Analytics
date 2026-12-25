# Phase 1 data-quality verification

| stage | rows | rule |
| --- | --- | --- |
| Raw orders | 340249 | source file |
| Duplicate excess removed | 3702 | keep first order_id occurrence |
| Test rows identified | 917 | is_test=true |
| Refund rows identified | 10128 | status=REFUNDED |
| Refund rows with negative GMV | 10128 | status=REFUNDED and GMV<0 |
| Refund suffix rows linkable to source order ID | 10128 | base order_id exists after removing -R |
| UTC raw rows | 102224 | created_at ends Z |
| City values in documented alias set | 340249 | canonical alias mapping |
| Cleaned delivered orders | 316981 | deduplicated, non-test, status=DELIVERED |

## UTC representative records

| created_at | source_system |
| --- | --- |
| 2026-08-24T13:17:47Z | legacy_pos |
| 2026-11-18T16:38:54Z | legacy_pos |
| 2026-10-21T12:39:11Z | legacy_pos |

## IST/naive representative records

| created_at | source_system |
| --- | --- |
| 2026-11-10 18:02:19 | app |
| 2026-09-22 07:25:16 | app |
| 2026-08-04 12:01:43 | app |

## Refund/linkage evidence

- REFUNDED rows: 10128
- REFUNDED rows with negative GMV: 10128
- REFUNDED rows whose -R base order ID exists in raw order_id: 10128
- Negative GMV is evidence for refund representation; REFUNDED status plus negative GMV is used, not GMV sign alone.
