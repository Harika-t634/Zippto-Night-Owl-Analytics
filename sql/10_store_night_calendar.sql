WITH enabled AS (
  SELECT store_id, city
  FROM read_csv('stores.csv', header=true)
  WHERE night_enabled
),
dates AS (
  SELECT (DATE '2026-09-28' + cast(i as integer) * INTERVAL 1 DAY) night_date
  FROM range(0,56) t(i)
),
calendar AS (
  SELECT e.*, d.night_date
  FROM enabled e CROSS JOIN dates d
),
night_orders AS (
  SELECT store_id, cast(substr(cast(created_at_ist as varchar),1,10) as date) night_date, count(*) order_count
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(cast(created_at_ist as varchar),1,10) >= '2026-09-28'
    AND cast(substr(cast(created_at_ist as varchar),12,2) as integer) < 4
  GROUP BY 1,2
),
costed AS (
  SELECT c.*, coalesce(n.order_count,0) night_order_count,
         2300.0 applicable_operating_cost
  FROM calendar c LEFT JOIN night_orders n USING(store_id,night_date)
)
SELECT count(*) store_nights,
       count(*) FILTER (WHERE night_order_count=0) zero_order_store_nights,
       sum(applicable_operating_cost) total_fixed_cost,
       sum(applicable_operating_cost) FILTER (WHERE night_order_count=0) zero_order_fixed_cost
FROM costed;
