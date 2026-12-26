# Experiment analysis

## Design and population
The experiment is analysed at the assigned customer level. The assigned population includes 42,000 users and all users are retained in assigned-user denominators, including users with zero post-launch orders.

## Randomisation
Assignment should be validated with city and pre-experiment balance checks. This script reports assignment counts and user-level outcomes; it does not claim balance without those checks.

## Statistical methods
- Conversion: chi-square/two-proportion analysis.
- Count outcomes: Welch tests and 1,000 user-level bootstrap iterations for differences in means.
- Confidence intervals are percentile bootstrap intervals for count outcomes.
- Multiple outcomes require cautious interpretation; p-values are not adjusted unless noted.

## Novelty
The weekly table supports visual review of treatment/control order rates over launch weeks. It cannot establish causality for trend changes on its own.

## Limitations
The dataset provides one post-launch observation period and assignment, with no formal pre-experiment panel for every outcome. Results are descriptive/experimental evidence subject to potential contamination, data-quality and attrition limitations.

## Results
metric,control_estimate,treatment_estimate,absolute_difference,relative_lift_pct,ci95_low,ci95_high,p_value,control_n,treatment_n
converted,0.8945555449239307,0.894966347521092,0.0004108025971613083,0.04592253655934146,,,0.9034724836065542,20902,21098
overall_orders,4.071428571428571,4.200635131292065,0.12920655986349416,3.1734944527875757,0.06155933586363212,0.1911093968586112,0.00011548372926808859,20902,21098
night_orders,0.6501291742416994,0.74670584889563,0.0965766746539306,14.85499781894516,0.06743226296928242,0.1249275698512037,1.6609750493178342e-10,20902,21098
day_orders,3.421299397186872,3.4539292823964356,0.03262988520956345,0.9537278507807013,-0.02378493068134748,0.0906729389408286,0.2751700305902763,20902,21098

## Extended assigned-user outcomes
The extended outcome file `EXPERIMENT_EXTENDED_RESULTS.csv` includes AOV, GMV, net revenue, contribution margin and refund rate per assigned user, as well as conversion and night/day frequency. Users with no post-launch orders remain in the denominator.

## Multiple comparisons
Nine exploratory outcomes are evaluated together. Holm-Bonferroni adjusted p-values are provided in `EXPERIMENT_EXTENDED_RESULTS.csv`. Confirmatory conclusions should rely only on the predeclared primary outcome set; the available dataset did not predeclare a confirmatory outcome set.

## Novelty
Weekly absolute lift peaks in week 1 (0.029 night orders per user, 36.57% relative lift) and falls to -0.000024 absolute lift in week 8 (-0.03%). The treatment-by-week coefficient is -0.003375 per week (p=0.000201798), but aggregate weekly observations are not independent users, so this interaction is descriptive rather than confirmatory.
