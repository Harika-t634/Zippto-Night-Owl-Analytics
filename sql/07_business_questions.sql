-- See sql/12_business_answers.sql for executable q1-q12 references.
SELECT count(*) delivered_orders
FROM read_csv('data/processed/cleaned_delivered_orders.csv', header=true);
