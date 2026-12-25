# Zippto Night Owl Analytics

Production-oriented analysis of Zippto's late-night delivery experiment.

## Business problem
Zippto launched 00:00-04:00 IST delivery in four cities and randomized delivery-fee waivers between free-delivery and control users. This project assesses GMV, profitability, customer behaviour and the experiment.

## Dataset
The supplied archive includes order, customer, store, rider, experiment and cost files for 16 weeks. Raw source files are retained and not modified.

## Technologies
Python, Pandas, NumPy, DuckDB, SciPy, Statsmodels, Plotly, Streamlit, Pytest and ReportLab.

## Architecture
- `analysis.py`: cleaning, 12-question and DuckDB preparation
- `unit_economics.py`: margin waterfall and cost allocation
- `experiment_analysis.py`: user-level experimental outcomes
- `forecast_and_bonus.py`: chronological demand baseline and Bonus A
- `app.py`: interactive dashboard and controlled Ask the Data
- `sql/`: analytical SQL
- `data/processed/`: cleaned analytical outputs
- `reports/`: answer, experiment, CFO and validation outputs
- `docs/`: assumptions and implementation guides

## Cleaning
City aliases are standardized, Z/UTC legacy POS timestamps are converted to Asia/Kolkata, app naive timestamps are localized as IST, test rows are excluded and separate negative refunds are retained. Deduplication keeps the first `order_id` occurrence and records excess occurrences for audit.

## Metrics
Night is 00:00-03:59 IST. Net GMV is delivered GMV plus negative refund GMV. Net revenue follows the cost sheet: 22% of (GMV-discount) plus delivery fee. Contribution is net revenue less rider cost, packaging and allocated applicable night-store cost.

## Run
```bat
.venv\Scripts\python.exe analysis.py
.venv\Scripts\python.exe unit_economics.py
.venv\Scripts\python.exe experiment_analysis.py
.venv\Scripts\python.exe forecast_and_bonus.py
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe -m streamlit run app.py
```

## Key findings
Actual rerun findings include night contribution margin of -₹21.52 per order versus ₹97.17 day, 14.855% free-delivery night-order lift, and 85.72% night repeat rate. Fixed-cost allocation assumptions and experiment limitations remain important.

## Limitations
Public GitHub/deployment links require GitHub authentication and an external host. No live public dashboard or report URL is claimed. Forecasting uses limited post-launch history and should not be interpreted as high-confidence.

## Public GitHub
After assessment unlock, create a public repository, add source/processed/licensed data as appropriate, commit and push, and then add the Streamlit Community Cloud URL and public report URL. Do not commit secrets or unnecessarily sensitive personal data.
