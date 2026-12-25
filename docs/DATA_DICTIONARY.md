# Data dictionary

## orders.csv
| Field | Meaning |
|---|---|
| order_id | Order identifier; refund rows use `-R` suffix |
| customer_id | Customer identifier |
| store_id | Fulfillment store |
| rider_id | Rider identifier |
| city | Order city, with source spelling variants |
| created_at | Timestamp; legacy POS values are UTC and app values are IST-naive |
| source_system | `legacy_pos` or `app` |
| status | DELIVERED, REFUNDED, or CANCELLED |
| gmv | Order GMV; refunds are negative |
| discount | Discount amount |
| delivery_fee | Collected delivery fee |
| promo_code | Optional promotion |
| promised_minutes | Promised delivery minutes |
| delivered_minutes | Actual delivery minutes |
| is_test | Test/internal order flag |

## Dimensions and costs
- `customers.csv`: customer city and signup date.
- `stores.csv`: store city and whether the store is night-enabled.
- `riders.csv`: rider city.
- `experiment_assignment.csv`: customer-level control/free-delivery assignment.
- `cost_sheet.json`: gross margin, packaging, and night-store cost definitions.
- `cost_rider_by_hour.csv`: rider cost by order hour.
