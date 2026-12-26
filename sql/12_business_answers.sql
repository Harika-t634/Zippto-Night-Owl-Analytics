-- Executable DuckDB reference queries. Paths are relative to the project root.

-- q1
SELECT count(*) AS delivered_orders
FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true);

-- q2
WITH delivered AS (
  SELECT city, sum(gmv) gmv
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
  GROUP BY city
),
refunds AS (
  SELECT city, sum(gmv) gmv
  FROM read_csv('data/processed/cleaned_refunds.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
  GROUP BY city
)
SELECT d.city, d.gmv + coalesce(r.gmv, 0) net_gmv
FROM delivered d LEFT JOIN refunds r USING (city)
ORDER BY net_gmv DESC;

-- q3
SELECT 100.0 * count(*) FILTER (WHERE cast(substr(created_at_ist, 12, 2) as int) < 4) / count(*) AS night_share_pct
FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
WHERE substr(created_at_ist, 1, 10) >= '2026-09-28';

-- q4
SELECT CASE WHEN cast(substr(created_at_ist, 12, 2) as int) < 4 THEN 'night' ELSE 'day' END period,
       avg(gmv) avg_gmv
FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
GROUP BY 1;

-- q5
SELECT CASE WHEN cast(substr(created_at_ist, 12, 2) as int) < 4 THEN 'night' ELSE 'day' END period,
       100.0 * avg(cast(delivered_minutes <= promised_minutes as integer)) on_time_pct
FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
GROUP BY 1;

-- q6
WITH o AS (
  SELECT *, 0.22 * (gmv - discount) + delivery_fee AS net_revenue,
         cast(substr(created_at_ist, 12, 2) as int) hour
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
),
r AS (SELECT * FROM read_csv('cost_rider_by_hour.csv', header=true)),
m AS (
  SELECT o.*, r.rider_cost_per_order,
         net_revenue - r.rider_cost_per_order - 7 AS pre_store_contribution
  FROM o JOIN r USING (hour)
)
SELECT CASE WHEN hour < 4 THEN 'night' ELSE 'day' END period,
       avg(pre_store_contribution - CASE WHEN hour < 4 THEN
         (SELECT count(*) FROM read_csv('stores.csv', header=true) WHERE night_enabled)
         * 56 * 2300.0 / (SELECT count(*) FROM m WHERE hour < 4) ELSE 0 END) contribution_per_order
FROM m GROUP BY 1;

-- q7
WITH o AS (
  SELECT *, 0.22 * (gmv - discount) + delivery_fee AS net_revenue,
         cast(substr(created_at_ist, 12, 2) as int) hour
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28' AND cast(substr(created_at_ist, 12, 2) as int) < 4
),
r AS (SELECT * FROM read_csv('cost_rider_by_hour.csv', header=true)),
m AS (
  SELECT o.*, r.rider_cost_per_order, net_revenue-r.rider_cost_per_order-7 pre_store_cm
  FROM o JOIN r USING (hour)
)
SELECT city, avg(pre_store_cm) - (
  (SELECT count(*) FROM read_csv('stores.csv', header=true) s
   WHERE s.night_enabled AND s.city = m.city) * 56 * 2300.0
  / count(*)
) contribution_margin
FROM m GROUP BY city ORDER BY contribution_margin LIMIT 1;

-- q8
WITH night_customers AS (
  SELECT customer_id, count(*) orders
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28'
    AND cast(substr(created_at_ist, 12, 2) as int) < 4
  GROUP BY customer_id
)
SELECT 100.0 * count(*) FILTER (WHERE orders >= 2) / count(*) night_repeat_rate_pct FROM night_customers;

-- q9
WITH delivered AS (
  SELECT CASE WHEN cast(substr(created_at_ist, 12, 2) as int) < 4 THEN 'night' ELSE 'day' END period, sum(gmv) gmv
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28' GROUP BY 1
),
refunds AS (
  SELECT CASE WHEN cast(substr(created_at_ist, 12, 2) as int) < 4 THEN 'night' ELSE 'day' END period, abs(sum(gmv)) refunded_gmv
  FROM read_csv('data/processed/cleaned_refunds.csv', header=true)
  WHERE substr(created_at_ist, 1, 10) >= '2026-09-28' GROUP BY 1
)
SELECT d.period, 100.0*r.refunded_gmv/d.gmv refund_rate_pct
FROM delivered d JOIN refunds r USING(period);

-- q10
SELECT sum(n - 1) duplicate_rows_removed
FROM (SELECT order_id, count(*) n FROM read_csv('orders.csv', header=true) GROUP BY order_id HAVING n > 1);

-- q11
SELECT count(*) utc_rows FROM read_csv('orders.csv', header=true)
WHERE ends_with(created_at, 'Z');

-- q12
WITH assigned AS (
  SELECT customer_id, experiment_group FROM read_csv('experiment_assignment.csv', header=true)
),
night AS (
  SELECT o.customer_id
  FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true) o
  WHERE substr(created_at_ist,1,10) >= '2026-09-28'
    AND cast(substr(created_at_ist,12,2) as int) < 4
),
counts AS (
  SELECT a.experiment_group,
         count(DISTINCT a.customer_id) assigned_users,
         count(n.customer_id) night_orders
  FROM assigned a LEFT JOIN night n ON n.customer_id=a.customer_id
  GROUP BY a.experiment_group
)
SELECT *, 1.0*night_orders/assigned_users night_orders_per_user FROM counts;
