# Novelty effect and weekly interaction

Weekly assigned-user night-order rates are reported in `NOVELTY_WEEKLY.csv` and treatment-control lifts in `NOVELTY_LIFT.csv`.

The aggregate weekly interaction model estimates treatment by week trend. It is descriptive and is not a substitute for user-level longitudinal inference; weekly observations are not independent users and the short eight-week period limits power.

Multiple experiment outcomes should not be interpreted independently without correction. Reported p-values in `EXPERIMENT_EXTENDED_RESULTS.csv` are not family-wise corrected. A Holm-Bonferroni adjustment should be used for confirmatory sets.
