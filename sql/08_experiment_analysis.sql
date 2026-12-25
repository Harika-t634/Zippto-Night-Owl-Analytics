WITH assigned AS (
 SELECT * FROM read_csv('experiment_assignment.csv', header=true)
),
night AS (
 SELECT customer_id, count(*) night_orders
 FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
 WHERE substr(created_at_ist,1,10) >= '2026-09-28'
   AND cast(substr(created_at_ist,12,2) AS int) < 4
 GROUP BY customer_id
)
SELECT a.experiment_group,
       count(*) assigned_users,
       sum(coalesce(n.night_orders,0)) night_orders,
       1.0*sum(coalesce(n.night_orders,0))/count(*) night_orders_per_assigned_user
FROM assigned a LEFT JOIN night n USING(customer_id)
GROUP BY a.experiment_group;
