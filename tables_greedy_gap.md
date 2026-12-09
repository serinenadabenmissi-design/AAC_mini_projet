# Greedy optimality gap (%) = (OPT - greedy) / OPT x 100

For Hard n = 500 and 1000 OPT is unavailable (exact DP does not fit), so the gap is measured against the LP upper bound: that value is an UPPER bound of the true gap.

| level   |    n | reference            |   mean_greedy |   min_greedy |   max_greedy |   mean_variant |   max_variant | variant_improves_any   |
|:--------|-----:|:---------------------|--------------:|-------------:|-------------:|---------------:|--------------:|:-----------------------|
| Easy    |   10 | exact OPT            |        1.2442 |       0      |       4.3344 |         1.2442 |        4.3344 | False                  |
| Easy    |   15 | exact OPT            |        0.2358 |       0      |       1.1788 |         0.2358 |        1.1788 | False                  |
| Easy    |   20 | exact OPT            |        0.5594 |       0      |       1.3995 |         0.5594 |        1.3995 | False                  |
| Easy    |   25 | exact OPT            |        0.6418 |       0      |       2.2879 |         0.6418 |        2.2879 | False                  |
| Easy    |   30 | exact OPT            |        0.819  |       0      |       2.4465 |         0.819  |        2.4465 | False                  |
| Medium  |   35 | exact OPT            |        1.1639 |       0.1501 |       3.5805 |         1.1639 |        3.5805 | False                  |
| Medium  |   40 | exact OPT            |        0.7672 |       0.2008 |       2.3526 |         0.7672 |        2.3526 | False                  |
| Medium  |   50 | exact OPT            |        0.8124 |       0.2658 |       1.474  |         0.8124 |        1.474  | False                  |
| Medium  |  100 | exact OPT            |        0.1986 |       0.0624 |       0.3295 |         0.1986 |        0.3295 | False                  |
| Medium  |  200 | exact OPT            |        0.1246 |       0.0173 |       0.3657 |         0.1246 |        0.3657 | False                  |
| Medium  |  500 | exact OPT            |        0.0362 |       0      |       0.0506 |         0.0362 |        0.0506 | False                  |
| Hard    |  100 | exact OPT (numpy DP) |        0.8251 |       0.0504 |       1.5379 |         0.8251 |        1.5379 | False                  |
| Hard    |  200 | exact OPT (numpy DP) |        0.5665 |       0.0741 |       1.2153 |         0.5665 |        1.2153 | False                  |
| Hard    |  500 | upper bound (LP)     |        0.2962 |       0.0042 |       0.5239 |         0.2962 |        0.5239 | False                  |
| Hard    | 1000 | upper bound (LP)     |        0.1964 |       0.1471 |       0.2446 |         0.1964 |        0.2446 | False                  |
