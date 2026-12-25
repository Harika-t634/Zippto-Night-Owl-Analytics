# AI judgment

AI accelerated dataset profiling, scaffold generation, SQL/Python drafting and report formatting. Final analytical decisions and verification remained with the project analyst/code execution.

SQL and Python outputs were checked by rerunning the pipeline and comparing cleaned counts and key metrics. The project does not publish hardcoded KPI values in the dashboard.

One genuine implementation issue was timezone handling in downstream scripts: timezone-aware IST strings were parsed with `utc=True` without converting back to Asia/Kolkata, which can move night hours to the wrong UTC hour. It was identified through inconsistent night counts and fixed by parsing to UTC and converting explicitly to Asia/Kolkata before hour and launch-cutoff calculations.

Final conclusions are not blindly accepted from AI-generated text. They are constrained to actual executed calculations, and uncertain experiment, fixed-cost and forecast conclusions are documented as limitations.
