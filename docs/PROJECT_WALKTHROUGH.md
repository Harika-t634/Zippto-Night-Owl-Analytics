# What I built and how to explain it

## Three-line project description
Built a 16-week end-to-end analytics solution for Zippto's midnight-to-4 AM delivery experiment to evaluate whether late-night orders are profitable.
Combined Pandas/DuckDB cleaning, SQL/Python KPI validation, unit economics, user-level experiment analysis and a Streamlit dashboard.
Delivered one-page CFO and detailed analytical reports, with public GitHub, dashboard and report links.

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
