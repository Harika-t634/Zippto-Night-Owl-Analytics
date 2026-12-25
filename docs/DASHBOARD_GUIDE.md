# Dashboard guide

Run:

```bat
.venv\Scripts\python.exe -m streamlit run app.py
```

The dashboard reads processed cleaned data and supports city, hour-band, week, experiment-group and since-launch filters. All period KPIs/charts are recalculated from the filtered delivered-order frame. Net GMV adds separate negative refund rows subject to the available city/hour/week filters.

Underlying filtered records are shown and downloadable as CSV. No dashboard KPI is hardcoded.
