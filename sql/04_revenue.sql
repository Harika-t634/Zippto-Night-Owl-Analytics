WITH d AS (
 SELECT city, sum(gmv) delivered_gmv
 FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)
 WHERE substr(created_at_ist,1,10) >= '2026-09-28' GROUP BY city
),
r AS (
 SELECT city, sum(gmv) refund_gmv
 FROM read_csv('data/processed/cleaned_refunds.csv', header=true)
 WHERE substr(created_at_ist,1,10) >= '2026-09-28' GROUP BY city
)
SELECT d.city, d.delivered_gmv + coalesce(r.refund_gmv,0) net_gmv
FROM d LEFT JOIN r USING(city) ORDER BY net_gmv DESC;
