CREATE OR REPLACE TABLE cleaned_orders AS
SELECT * FROM read_csv('data/processed/cleaned_orders.csv', header=true);

CREATE OR REPLACE TABLE delivered_orders AS
SELECT * FROM cleaned_orders WHERE status='DELIVERED';
