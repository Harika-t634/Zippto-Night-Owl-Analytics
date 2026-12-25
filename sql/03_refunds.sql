CREATE OR REPLACE TABLE refunds AS
SELECT * FROM read_csv('data/processed/cleaned_refunds.csv', header=true);

SELECT count(*) refund_rows, sum(gmv) refunded_gmv FROM refunds;
