# Dataset inventory

| File | Rows | Purpose |
|---|---:|---|
| orders.csv | 340249 | Orders, refunds and order lifecycle |
| customers.csv | 42000 | Customer dimension |
| experiment_assignment.csv | 42000 | Customer experiment assignments |
| riders.csv | 240 | Rider dimension |
| stores.csv | 28 | Store dimension |
| cost_rider_by_hour.csv | 24 | Rider cost by hour |
| cost_sheet.json | 1 | Margin and fixed-cost parameters |
| questions.md | 12 | Assessment questions and definitions |

Relationships: `orders.customer_id -> customers.customer_id`, `orders.store_id -> stores.store_id`, `orders.rider_id -> riders.rider_id`, and `experiment_assignment.customer_id -> customers.customer_id`.
