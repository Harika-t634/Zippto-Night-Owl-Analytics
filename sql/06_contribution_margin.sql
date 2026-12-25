WITH o AS (
 SELECT *, cast(substr(created_at_ist,12,2) AS int) hour,
        0.22*(gmv-discount)+delivery_fee net_revenue
 FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
 WHERE substr(created_at_ist,1,10) >= '2026-09-28'
),
m AS (
 SELECT o.*, r.rider_cost_per_order
 FROM o JOIN read_csv('cost_rider_by_hour.csv', header=true) r USING(hour)
)
SELECT CASE WHEN hour < 4 THEN 'night' ELSE 'day' END segment,
       avg(net_revenue-rider_cost_per_order-7) pre_night_store_contribution
FROM m GROUP BY 1;
