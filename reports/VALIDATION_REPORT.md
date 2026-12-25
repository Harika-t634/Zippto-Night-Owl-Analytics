# Validation report

## Automated tests
Executed:

```text
python -m pytest tests -q
........
8 passed
```

## Executed analyses
- Main 12-question pipeline: run successfully.
- Experiment analysis: run successfully.
- Unit economics: run successfully.
- CFO memo PDF: generated.
- Python sources: compiled successfully.
- Dashboard: started on local port 8502 for validation.
- Browser validation: dashboard loaded; city filter changed Bengaluru KPIs to 58,749 delivered orders, ₹32.7689M GMV and ₹32.1199M net GMV.
- Updated browser validation: dashboard rendered contribution-margin KPIs/charts plus weekly GMV, refund, experiment and weekly experiment views.
- Forecast/bonus script: ran successfully with a chronological weekly holdout baseline.
- Repository: local Git repository initialized; public remote not configured.
- Submission/walkthrough package: added with explicit external-link and deployment status.

## Reconciliations
- Independent reconciliation script passed 15 checks, including Q1, Q3-Q5, Q8-Q12 and store-night allocation.
- 896 enabled store-nights (16 enabled stores × 56 observed calendar nights) reconcile to ₹70.231401 per night order.
- Night/day orders, AOV and contribution figures are aligned in the rerun analyses after Asia/Kolkata conversion.
- Experiment night orders per assigned user match the 12-question metric: control 0.650129, free delivery 0.746706, lift 14.854998%.
- Automated tests passed 8/8.

## Known unresolved/limitations
- Full SQL/Python cross-check for every city-level answer and complete contribution waterfall remains incomplete.
- The project should not be described as publicly deployed; no live public URL was tested.
- Full SQL/Python cross-checking for every 12-question query is incomplete.
- Forecast and bonus analyses are not complete.
- Public GitHub preparation requires the user's GitHub authentication and repository choice.
- Public repository and external live deployment remain explicitly uncompleted.
- Fixed-cost calendar duration and store-night denominators should receive independent reconciliation before a formal submission.
- Public deployment remains unverified; no live URL is claimed.
