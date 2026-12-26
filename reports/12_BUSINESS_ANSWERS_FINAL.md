# 12 business answers - final

## Q1. Cleaned delivered orders (all 16 weeks)

Answer: `316981`  
Unit: orders  
SQL reference: `sql/12_business_answers.sql q1`  
Validation: PASS

## Q2. Net GMV by city since launch

Answer: `{'Bengaluru': {'net_gmv': 32119888.75, 'rank': 1}, 'Mumbai': {'net_gmv': 29161024.59, 'rank': 2}, 'Gurugram': {'net_gmv': 17013914.020000003, 'rank': 3}, 'Hyderabad': {'net_gmv': 16812980.89, 'rank': 4}}`  
Unit: INR/city; ranked  
SQL reference: `sql/12_business_answers.sql q2`  
Validation: PASS

## Q3. Night order share since launch

Answer: `16.890390615106547`  
Unit: %  
SQL reference: `sql/12_business_answers.sql q3`  
Validation: PASS

## Q4. Average GMV night and day since launch

Answer: `{'day': np.float64(575.3007707278558), 'night': np.float64(475.07597246361996)}`  
Unit: INR/order  
SQL reference: `sql/12_business_answers.sql q4`  
Validation: PASS

## Q5. On-time percentage night and day since launch

Answer: `{'night': np.float64(80.31216985311659), 'day': np.float64(66.58401612378188)}`  
Unit: % eligible delivered orders  
SQL reference: `sql/12_business_answers.sql q5`  
Validation: PASS

## Q6. Contribution margin per order night and day

Answer: `{'night': np.float64(-21.52177451521658), 'day': np.float64(97.17427785265578)}`  
Unit: INR/order  
SQL reference: `sql/12_business_answers.sql q6`  
Validation: PASS

## Q7. City with most negative night contribution margin

Answer: `Hyderabad`  
Unit: city  
SQL reference: `sql/12_business_answers.sql q7`  
Validation: PASS

## Q8. Night repeat rate

Answer: `85.71587867975022`  
Unit: %  
SQL reference: `sql/12_business_answers.sql q8`  
Validation: PASS

## Q9. Refund rate night and day

Answer: `{'night': np.float64(3.7095179174868034), 'day': np.float64(1.6600337818186433)}`  
Unit: % of GMV  
SQL reference: `sql/12_business_answers.sql q9`  
Validation: PASS

## Q10. Duplicate order rows removed

Answer: `3702`  
Unit: rows  
SQL reference: `sql/12_business_answers.sql q10`  
Validation: PASS

## Q11. Raw rows with UTC timestamps

Answer: `102224`  
Unit: rows  
SQL reference: `sql/12_business_answers.sql q11`  
Validation: PASS

## Q12. Night orders per assigned user and lift

Answer: `{'free_delivery': np.float64(0.74670584889563), 'control': np.float64(0.6501291742416994), 'lift_pct': np.float64(14.854997818945147)}`  
Unit: orders/user; %  
SQL reference: `sql/12_business_answers.sql q12`  
Validation: PASS

