# What I built and how to explain it

## Three-line project description
Built a 16-week end-to-end analytics solution for Zippto's midnight-to-4 AM delivery experiment to evaluate whether late-night orders are profitable.
Combined Pandas/DuckDB cleaning, SQL/Python KPI validation, unit economics, user-level experiment analysis and a Streamlit dashboard.
Delivered one-page CFO and detailed analytical reports, with public GitHub, dashboard and report links.

## Interview introduction
“Hello, I’m Harika. I built the Zippto Night Owl Analytics project to answer whether Zippto’s 00:00–03:59 IST delivery service was economically worthwhile. The business problem was whether the randomized free-delivery offer increased night ordering enough to justify the cost of riders, packaging and fixed store-night operations.

My contribution was end to end: profiling and cleaning the source data, standardizing city and timestamp fields, reconciling refunds and duplicates, building unit economics and a store-night allocation, analyzing the 12 business questions, estimating user-level experiment effects and uncertainty, forecasting short-term demand and building a filterable Streamlit dashboard and CFO reports. I found that night orders had negative contribution of about ₹21.52 per order under the supplied cost assumptions, while the free-delivery experiment increased night orders per assigned user but did not show that the service was profitable. I would recommend a constrained pilot with fees or cost changes rather than immediate full expansion.”

## Technology stack
- Python 3.11+: core analysis and automation
- Pandas/NumPy: cleaning and transformations
- DuckDB: reproducible analytical SQL
- SciPy/Statsmodels: experiment and statistical analysis
- Plotly/Streamlit: interactive dashboard
- ReportLab: PDF report generation
- Pytest: automated validation
- Git/GitHub: version control and public repository
- GitHub Pages/Streamlit Community Cloud: report and dashboard hosting

## What was done
- Extracted and profiled all raw source files.
- Standardized city aliases and UTC/IST timestamps.
- Removed 3,702 duplicate excess order-ID rows and 917 test rows.
- Retained 10,128 negative refund rows and prevented them from becoming delivered orders.
- Built a 896-store-night cost calendar and reconciled ₹2,060,800 of fixed night cost.
- Calculated the 12 business answers, night/day contribution and city/hour profitability.
- Performed user-level experiment checks and bootstrap/weekly novelty analysis.
- Built a filterable Streamlit dashboard with KPIs, charts, records and CSV download.
- Generated a one-page CFO memo and a detailed analytical PDF.
- Added tests and public repository/report files.

## Beginner-friendly walkthrough
Night is 00:00–03:59 IST. Z-timestamp records are UTC and are converted to IST. Refunds are separate negative rows, not delivered orders. Net revenue is 22% of (GMV-discount) plus delivery fee. Contribution then subtracts rider cost, ₹7 packaging and allocated night-store cost. Store-nights include enabled stores even when they had no orders. The experiment uses assigned customers as the independent analysis population, not individual orders.

## Walkthrough answers

### 1. Data cleaning
- Main pipeline: [`analysis.py`](../analysis.py).
- City aliases are stripped and lower-cased, then mapped through `city_map` to Bengaluru, Mumbai, Gurugram or Hyderabad.
- Z-suffixed timestamps are parsed as UTC and converted to Asia/Kolkata. Non-Z app timestamps are localized as Asia/Kolkata rather than incorrectly parsed as UTC.
- Duplicate excess rows are found with `orders["order_id"].duplicated(keep="first")` and removed with `drop_duplicates("order_id", keep="first")`.
- Rows with `is_test=true` are excluded before creating the delivered and refund outputs.
- `REFUND` rows are retained separately as negative transactions in `cleaned_refunds.csv`; they are not included in cleaned delivered orders.
- Data-quality counts and foreign-key checks are recorded by [`data_quality_audit.py`](../data_quality_audit.py).

### 2. Unit economics
- [`unit_economics.py`](../unit_economics.py) reads cleaned delivered orders, the supplied cost sheet and the rider-cost table.
- Net revenue per order is: `22% × (GMV - discount) + delivery fee`.
- Rider cost is joined from `cost_rider_by_hour.csv`.
- Packaging cost is ₹7 per order.
- Fixed night-store cost is 16 enabled stores × 56 calendar dates × ₹2,300 = ₹2,060,800.
- The global calculation divides that fixed cost by 29,343 delivered night orders, giving ₹70.2314 per night order. Only night orders receive the fixed-cost allocation.
- [`store_night_calendar.py`](../store_night_calendar.py) creates the 16 × 56 = 896 store-night calendar, including zero-order store-nights, and reconciles the city-specific allocation.
- Contribution is net revenue minus rider cost, packaging and allocated fixed night-store cost. The outputs are in `reports/UNIT_ECONOMICS_WATERFALL.csv` and segment/city/hour summaries.

### 3. Experiment analysis
- [`experiment_extended.py`](../experiment_extended.py) uses every assigned user as the denominator, joining day, night, GMV, net-revenue, contribution, AOV and refund outcomes to the assignment table. Zero-order users remain in the sample.
- Treatment effect is the free-delivery user mean minus the control user mean.
- Conversion uses a two-proportion z-test. For other metrics, Welch's t-test provides the p-value and a 500-resample bootstrap provides a 95% interval for the difference.
- The nine reported p-values are adjusted using Holm-Bonferroni.
- [`novelty_analysis.py`](../novelty_analysis.py) calculates weekly night orders per assigned user, treatment-control weekly lifts and a descriptive treatment × week trend interaction. It is not a confirmatory user-level longitudinal model.
- The main risk is that a statistically detected lift does not prove long-term retention or profitability. Other risks include the short experiment window, customer mix, fixed-cost assumptions and unobserved behavior after the observed period.

### 4. Forecasting
- [`forecast_and_bonus.py`](../forecast_and_bonus.py) aggregates night delivered orders to daily and weekly totals.
- It uses a chronological two-week holdout and compares actuals with a naive last-observation baseline. It then repeats the latest weekly night-order count for the next four weeks.
- Holdout error metrics are MAE 84.5, RMSE 85.735057 and MAPE 2.380312% for the two held-out observations.
- Limitations: this is a naïve trend forecast, not a seasonality or demand model. It assumes the most recent week remains stable and has no prediction interval, promotion, pricing, weather or long-term seasonality inputs. Only limited history is available, so it is not a high-confidence four-week forecast.

### 5. Dashboard and Ask-the-Data
- [`app.py`](../app.py) loads cleaned delivered and refund data with cached pandas reads.
- City, hour-band, week and experiment-group selections are multiselect filters. A record must match every active filter. “Since launch” additionally requires a timestamp of 28 September 2026 or later.
- Refund rows receive the same date and filter selections before net GMV and refund-rate calculations.
- KPI, chart and underlying-record sections are regenerated from the filtered delivered-order DataFrame. The table shows 500 rows and the download button exports the filtered delivered-order records.
- Ask-the-Data is controlled, not free-form AI or a natural-language SQL engine. It exposes three approved questions: lowest-night-contribution city, night order share and free-delivery night-order lift.
- Answers come from the precomputed unit-economics/experiment CSV files or directly from the currently filtered DataFrame, with the displayed logic shown beside the result.
