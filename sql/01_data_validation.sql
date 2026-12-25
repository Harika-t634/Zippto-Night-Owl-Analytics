SELECT count(*) raw_rows, count(DISTINCT order_id) distinct_order_ids
FROM read_csv('orders.csv', header=true);

SELECT count(*) utc_raw_rows
FROM read_csv('orders.csv', header=true)
WHERE ends_with(created_at, 'Z');
