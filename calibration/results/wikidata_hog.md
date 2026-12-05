### Wikidata heads of government — all snapshots: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 165 entities, 192,340 observations
- Empirical half-life: **3.2y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.3y**, shape error 0.044
- Fitted with baseline (decay to b): b = 0.09, half-life = **2.8y**, shape error 0.011

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1930 |
| fitted half life | 0.1933 |
| constant base rate | 0.2500 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 5,627 |
| 91d | 0.951 | 5,627 |
| 183d | 0.900 | 5,627 |
| 274d | 0.851 | 5,627 |
| 1.0y | 0.802 | 5,627 |
| 1.2y | 0.761 | 5,627 |
| 1.5y | 0.723 | 5,627 |
| 1.8y | 0.683 | 5,627 |
| 2.0y | 0.648 | 5,627 |
| 2.2y | 0.615 | 5,627 |
| 2.5y | 0.582 | 5,464 |
| 2.8y | 0.550 | 5,464 |
| 3.0y | 0.520 | 5,304 |
| 3.2y | 0.491 | 5,304 |
| 3.5y | 0.466 | 5,150 |
| 3.8y | 0.440 | 5,150 |
| 4.0y | 0.413 | 4,998 |
| 4.2y | 0.395 | 4,998 |
| 4.5y | 0.379 | 4,846 |
| 4.8y | 0.361 | 4,846 |
| 5.0y | 0.343 | 4,697 |
| 5.2y | 0.329 | 4,697 |
| 5.5y | 0.317 | 4,549 |
| 5.8y | 0.304 | 4,549 |
| 6.0y | 0.291 | 4,402 |
| 6.2y | 0.280 | 4,402 |
| 6.5y | 0.269 | 4,257 |
| 6.8y | 0.257 | 4,257 |
| 7.0y | 0.247 | 4,118 |
| 7.2y | 0.237 | 4,118 |
| 7.5y | 0.228 | 3,981 |
| 7.8y | 0.217 | 3,981 |
| 8.0y | 0.210 | 3,845 |
| 8.2y | 0.204 | 3,845 |
| 8.5y | 0.199 | 3,712 |
| 8.8y | 0.192 | 3,712 |
| 9.0y | 0.187 | 3,583 |
| 9.2y | 0.181 | 3,583 |
| 9.5y | 0.178 | 3,458 |
| 9.8y | 0.174 | 3,458 |
| 10y | 0.170 | 3,342 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.151 | 0.213 | 22,123 |
| 0.2–0.3 | 0.244 | 0.289 | 16,376 |
| 0.3–0.4 | 0.347 | 0.370 | 15,569 |
| 0.4–0.5 | 0.454 | 0.463 | 11,198 |
| 0.5–0.6 | 0.549 | 0.561 | 8,823 |
| 0.6–0.7 | 0.646 | 0.656 | 9,174 |
| 0.7–0.8 | 0.741 | 0.746 | 6,116 |
| 0.8–0.9 | 0.850 | 0.854 | 9,174 |
| 0.9–1.0 | 0.973 | 0.976 | 6,116 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.167 | 0.210 | 19,954 |
| 0.2–0.3 | 0.245 | 0.284 | 18,545 |
| 0.3–0.4 | 0.344 | 0.370 | 15,569 |
| 0.4–0.5 | 0.445 | 0.463 | 11,198 |
| 0.5–0.6 | 0.553 | 0.577 | 11,881 |
| 0.6–0.7 | 0.651 | 0.672 | 6,116 |
| 0.7–0.8 | 0.751 | 0.766 | 9,174 |
| 0.8–0.9 | 0.866 | 0.878 | 6,116 |
| 0.9–1.0 | 0.972 | 0.976 | 6,116 |

### Wikidata heads of government — tenure under one year: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 165 entities, 46,323 observations
- Empirical half-life: **3.3y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.2y**, shape error 0.031
- Fitted with baseline (decay to b): b = 0.00, half-life = **3.2y**, shape error 0.031

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life | 0.1849 |
| fitted half life with baseline | 0.1849 |
| constant base rate | 0.2480 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 1,367 |
| 91d | 0.957 | 1,367 |
| 183d | 0.898 | 1,367 |
| 274d | 0.857 | 1,367 |
| 1.0y | 0.797 | 1,367 |
| 1.2y | 0.761 | 1,367 |
| 1.5y | 0.724 | 1,367 |
| 1.8y | 0.694 | 1,367 |
| 2.0y | 0.662 | 1,367 |
| 2.2y | 0.633 | 1,367 |
| 2.5y | 0.602 | 1,326 |
| 2.8y | 0.570 | 1,326 |
| 3.0y | 0.546 | 1,291 |
| 3.2y | 0.504 | 1,291 |
| 3.5y | 0.466 | 1,258 |
| 3.8y | 0.431 | 1,258 |
| 4.0y | 0.390 | 1,217 |
| 4.2y | 0.371 | 1,217 |
| 4.5y | 0.349 | 1,180 |
| 4.8y | 0.331 | 1,180 |
| 5.0y | 0.307 | 1,136 |
| 5.2y | 0.295 | 1,136 |
| 5.5y | 0.290 | 1,092 |
| 5.8y | 0.282 | 1,092 |
| 6.0y | 0.272 | 1,050 |
| 6.2y | 0.265 | 1,050 |
| 6.5y | 0.259 | 1,014 |
| 6.8y | 0.251 | 1,014 |
| 7.0y | 0.240 | 978 |
| 7.2y | 0.222 | 978 |
| 7.5y | 0.208 | 945 |
| 7.8y | 0.189 | 945 |
| 8.0y | 0.179 | 910 |
| 8.2y | 0.176 | 910 |
| 8.5y | 0.168 | 876 |
| 8.8y | 0.154 | 876 |
| 9.0y | 0.148 | 846 |
| 9.2y | 0.132 | 846 |
| 9.5y | 0.123 | 818 |
| 9.8y | 0.116 | 818 |
| 10y | 0.107 | 779 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.150 | 0.174 | 5,318 |
| 0.2–0.3 | 0.249 | 0.274 | 4,600 |
| 0.3–0.4 | 0.354 | 0.326 | 3,227 |
| 0.4–0.5 | 0.452 | 0.443 | 2,761 |
| 0.5–0.6 | 0.547 | 0.576 | 2,170 |
| 0.6–0.7 | 0.645 | 0.654 | 2,244 |
| 0.7–0.8 | 0.739 | 0.732 | 1,496 |
| 0.8–0.9 | 0.849 | 0.842 | 2,244 |
| 0.9–1.0 | 0.973 | 0.977 | 1,496 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.150 | 0.174 | 5,318 |
| 0.2–0.3 | 0.249 | 0.274 | 4,600 |
| 0.3–0.4 | 0.354 | 0.326 | 3,227 |
| 0.4–0.5 | 0.452 | 0.443 | 2,761 |
| 0.5–0.6 | 0.547 | 0.576 | 2,170 |
| 0.6–0.7 | 0.645 | 0.654 | 2,244 |
| 0.7–0.8 | 0.739 | 0.732 | 1,496 |
| 0.8–0.9 | 0.849 | 0.842 | 2,244 |
| 0.9–1.0 | 0.973 | 0.977 | 1,496 |

### Wikidata heads of government — tenure one to five years: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 156 entities, 93,902 observations
- Empirical half-life: **2.9y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.0y**, shape error 0.040
- Fitted with baseline (decay to b): b = 0.05, half-life = **2.7y**, shape error 0.017

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1885 |
| fitted half life | 0.1886 |
| constant base rate | 0.2495 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 2,778 |
| 91d | 0.946 | 2,778 |
| 183d | 0.891 | 2,778 |
| 274d | 0.838 | 2,778 |
| 1.0y | 0.789 | 2,778 |
| 1.2y | 0.744 | 2,778 |
| 1.5y | 0.702 | 2,778 |
| 1.8y | 0.659 | 2,778 |
| 2.0y | 0.621 | 2,778 |
| 2.2y | 0.586 | 2,778 |
| 2.5y | 0.553 | 2,696 |
| 2.8y | 0.522 | 2,696 |
| 3.0y | 0.489 | 2,607 |
| 3.2y | 0.463 | 2,607 |
| 3.5y | 0.443 | 2,524 |
| 3.8y | 0.419 | 2,524 |
| 4.0y | 0.396 | 2,445 |
| 4.2y | 0.379 | 2,445 |
| 4.5y | 0.367 | 2,359 |
| 4.8y | 0.347 | 2,359 |
| 5.0y | 0.331 | 2,283 |
| 5.2y | 0.313 | 2,283 |
| 5.5y | 0.296 | 2,213 |
| 5.8y | 0.277 | 2,213 |
| 6.0y | 0.260 | 2,141 |
| 6.2y | 0.243 | 2,141 |
| 6.5y | 0.228 | 2,067 |
| 6.8y | 0.209 | 2,067 |
| 7.0y | 0.199 | 1,996 |
| 7.2y | 0.190 | 1,996 |
| 7.5y | 0.182 | 1,924 |
| 7.8y | 0.172 | 1,924 |
| 8.0y | 0.166 | 1,857 |
| 8.2y | 0.158 | 1,857 |
| 8.5y | 0.154 | 1,790 |
| 8.8y | 0.148 | 1,790 |
| 9.0y | 0.145 | 1,718 |
| 9.2y | 0.143 | 1,718 |
| 9.5y | 0.144 | 1,645 |
| 9.8y | 0.143 | 1,645 |
| 10y | 0.143 | 1,592 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.092 | 0.162 | 2,618 |
| 0.1–0.2 | 0.145 | 0.193 | 11,001 |
| 0.2–0.3 | 0.247 | 0.309 | 8,193 |
| 0.3–0.4 | 0.355 | 0.406 | 6,492 |
| 0.4–0.5 | 0.452 | 0.479 | 4,134 |
| 0.5–0.6 | 0.543 | 0.567 | 4,356 |
| 0.6–0.7 | 0.652 | 0.670 | 4,446 |
| 0.7–0.8 | 0.760 | 0.773 | 2,964 |
| 0.8–0.9 | 0.858 | 0.869 | 2,964 |
| 0.9–1.0 | 0.970 | 0.975 | 2,964 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.096 | 0.160 | 854 |
| 0.1–0.2 | 0.145 | 0.188 | 12,765 |
| 0.2–0.3 | 0.249 | 0.309 | 8,193 |
| 0.3–0.4 | 0.353 | 0.406 | 6,492 |
| 0.4–0.5 | 0.448 | 0.479 | 4,134 |
| 0.5–0.6 | 0.539 | 0.567 | 4,356 |
| 0.6–0.7 | 0.648 | 0.670 | 4,446 |
| 0.7–0.8 | 0.756 | 0.773 | 2,964 |
| 0.8–0.9 | 0.856 | 0.869 | 2,964 |
| 0.9–1.0 | 0.970 | 0.975 | 2,964 |

### Wikidata heads of government — tenure over five years: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 88 entities, 52,115 observations
- Empirical half-life: **3.6y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **4.1y**, shape error 0.079
- Fitted with baseline (decay to b): b = 0.22, half-life = **2.5y**, shape error 0.023

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2032 |
| fitted half life | 0.2047 |
| constant base rate | 0.2498 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 1,482 |
| 91d | 0.957 | 1,482 |
| 183d | 0.918 | 1,482 |
| 274d | 0.872 | 1,482 |
| 1.0y | 0.829 | 1,482 |
| 1.2y | 0.791 | 1,482 |
| 1.5y | 0.759 | 1,482 |
| 1.8y | 0.719 | 1,482 |
| 2.0y | 0.686 | 1,482 |
| 2.2y | 0.652 | 1,482 |
| 2.5y | 0.619 | 1,442 |
| 2.8y | 0.584 | 1,442 |
| 3.0y | 0.554 | 1,406 |
| 3.2y | 0.533 | 1,406 |
| 3.5y | 0.510 | 1,368 |
| 3.8y | 0.487 | 1,368 |
| 4.0y | 0.465 | 1,336 |
| 4.2y | 0.447 | 1,336 |
| 4.5y | 0.427 | 1,307 |
| 4.8y | 0.414 | 1,307 |
| 5.0y | 0.395 | 1,278 |
| 5.2y | 0.387 | 1,278 |
| 5.5y | 0.378 | 1,244 |
| 5.8y | 0.371 | 1,244 |
| 6.0y | 0.363 | 1,211 |
| 6.2y | 0.358 | 1,211 |
| 6.5y | 0.351 | 1,176 |
| 6.8y | 0.346 | 1,176 |
| 7.0y | 0.337 | 1,144 |
| 7.2y | 0.331 | 1,144 |
| 7.5y | 0.325 | 1,112 |
| 7.8y | 0.319 | 1,112 |
| 8.0y | 0.314 | 1,078 |
| 8.2y | 0.309 | 1,078 |
| 8.5y | 0.304 | 1,046 |
| 8.8y | 0.299 | 1,046 |
| 9.0y | 0.289 | 1,019 |
| 9.2y | 0.286 | 1,019 |
| 9.5y | 0.278 | 995 |
| 9.8y | 0.273 | 995 |
| 10y | 0.266 | 971 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.188 | 0.287 | 2,228 |
| 0.2–0.3 | 0.251 | 0.323 | 5,447 |
| 0.3–0.4 | 0.346 | 0.367 | 4,012 |
| 0.4–0.5 | 0.449 | 0.431 | 4,330 |
| 0.5–0.6 | 0.557 | 0.530 | 3,078 |
| 0.6–0.7 | 0.648 | 0.629 | 2,434 |
| 0.7–0.8 | 0.738 | 0.735 | 2,484 |
| 0.8–0.9 | 0.841 | 0.841 | 2,484 |
| 0.9–1.0 | 0.958 | 0.960 | 2,484 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.2–0.3 | 0.277 | 0.304 | 5,785 |
| 0.3–0.4 | 0.345 | 0.362 | 6,607 |
| 0.4–0.5 | 0.443 | 0.449 | 4,383 |
| 0.5–0.6 | 0.539 | 0.555 | 3,123 |
| 0.6–0.7 | 0.646 | 0.682 | 3,287 |
| 0.7–0.8 | 0.747 | 0.787 | 1,656 |
| 0.8–0.9 | 0.851 | 0.880 | 2,484 |
| 0.9–1.0 | 0.973 | 0.979 | 1,656 |


### Interpretation and limitations

The corrected decay-to-zero fits are 3.2y (new), 3.0y (settled), and 4.1y
(long); the with-baseline fits are 3.2y, 2.7y, and 2.5y respectively. The
held-out Brier scores are effectively tied for new and settled; with-baseline
is slightly better for long (0.2032 vs 0.2047). The fits do not give a
consistent tenure ordering: long has the longest decay-to-zero estimate but
the shortest with-baseline estimate. These results do not establish that
longer-tenure facts last longer.

Relative to the previously committed results, fitted half-lives (decay to
zero / with baseline) changed as follows:

| Group | Previous | Corrected |
|---|---|---|
| All snapshots | 3.8y / 2.3y | 3.3y / 2.8y |
| New | 3.7y / 2.6y | 3.2y / 3.2y |
| Settled | 3.5y / 2.2y | 3.0y / 2.7y |
| Long | 4.5y / 2.4y | 4.1y / 2.5y |

Each country-snapshot contributes observations at up to 41 lags. Those
observations are correlated, so the effective sample is far smaller than the
observation counts shown above; no confidence interval is given. A later date
with zero or multiple covering statements is counted as not still correct,
whereas a baseline date with zero or multiple covering statements is excluded.
This asymmetric coverage rule can bias the measured decay.

Lags after the data as-of date are excluded rather than treating open-ended
statements as continuing indefinitely. The cache file's modification time is
the as-of date recorded in the JSON results.
