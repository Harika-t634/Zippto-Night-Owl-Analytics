# 12 business answers

| Q | Metric | Answer | SQL reference |
|---:|---|---|---|
| 1 | Cleaned delivered orders, all 16 weeks | 316981 orders | `sql/12_business_answers.sql` q1 |
| 2 | Net GMV by city since launch | Bengaluru 32,119,888.75; Mumbai 29,161,024.59; Gurugram 17,013,914.02; Hyderabad 16,812,980.89 INR | `sql/12_business_answers.sql` q2 |
| 3 | Night order share since launch | 16.890391% | `sql/12_business_answers.sql` q3 |
| 4 | Night/day average GMV | Night 475.075972 INR; day 575.300771 INR | `sql/12_business_answers.sql` q4 |
| 5 | Night/day on-time percentage | Night 80.312170%; day 66.584016% | `sql/12_business_answers.sql` q5 |
| 6 | Night/day contribution margin per order | Night -21.521775 INR; day 97.174278 INR | `sql/12_business_answers.sql` q6 |
| 7 | City with most negative night contribution margin per order | Hyderabad | `sql/12_business_answers.sql` q7 |
| 8 | Night repeat rate | 85.715879% | `sql/12_business_answers.sql` q8 |
| 9 | Refund rate night/day | Night 3.709518%; day 1.660034% | `sql/12_business_answers.sql` q9 |
| 10 | Duplicate order rows removed | 3702 | `sql/12_business_answers.sql` q10 |
| 11 | Raw rows with UTC timestamps | 102224 | `sql/12_business_answers.sql` q11 |
| 12 | Night orders per assigned user; lift | Free delivery 0.746706; control 0.650129; lift 14.854998% | `sql/12_business_answers.sql` q12 |

Refunds are separate negative `-R` rows and are not counted as delivered orders. Net GMV is delivered GMV plus negative refund GMV.
