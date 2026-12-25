# Final validation report

| Validation area | Tests executed | Passed | Failed | Final status |
|---|---|---:|---:|---|
| Full pytest suite | `pytest tests -q` | 11 | 0 | PASS |
| Existing pytest suite | `pytest tests -q` | 9 | 0 | PASS |
| Expanded pytest suite including store-night | `pytest tests -q` | 11 | 0 | PASS |
| Dynamic final 12-answer generation | `final_answers.py` | 12 | 0 | PARTIAL – independent SQL/Python final table pending |
| CFO PDF structure | `verify_cfo_pdf.py` | 1 | 0 | PASS – PDF page-tree count 1; required memo sections present |
| 12-question partial SQL/Python reconciliation | `validate_12_sql_python.py` | 22 groups/check rows? | 0 | PARTIAL – SQL/Python coverage for all questions, Q6/7 now included but answer labeling needs final 12-question table review |
| Public GitHub | Browser repository page | 1 | 0 | NOT VERIFIED after latest changes |
| Public dashboard | Browser public URL | 1 | 0 | PASS – title, filters and default KPIs observed |
| Public report | GitHub PDF page | 1 | 0 | NOT VERIFIED – page opens, PDF contents/one-page count not independently verified |
| M1-M7 compliance | Manual repository audit | — | — | FAIL/PARTIAL/NOT VERIFIED as documented in audit |

## Latest test output
The existing suite was last run with 9 passed. Full final rerun should be recorded after final repository changes.

## Remaining limitations
- Complete independent SQL/Python reconciliation table exists for covered questions, but the repository's answer table and SQL/Python scripts require final review.
- Complete fixed store-night calendar and city/segment reconciliation remain incomplete.
- Public GitHub/dashboard/report claims require fresh browser verification after final changes.
