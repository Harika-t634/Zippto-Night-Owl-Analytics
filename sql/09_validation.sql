SELECT
 (SELECT count(*) FROM read_csv('orders.csv', header=true)) raw_rows,
 (SELECT count(*) FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true)) delivered_rows,
 (SELECT count(*) FROM read_csv('data/processed/cleaned_refunds.csv', header=true)) refund_rows;

SELECT count(*) duplicate_assignments
FROM (
 SELECT customer_id, count(*) n
 FROM read_csv('experiment_assignment.csv', header=true)
 GROUP BY customer_id HAVING n > 1
);
