### Wikidata heads of government — all snapshots: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 165 entities, 230,707 observations
- Empirical half-life: **3.3y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.8y**, shape error 0.086
- Fitted with baseline (decay to b): b = 0.20, half-life = **2.3y**, shape error 0.011

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2075 |
| fitted half life | 0.2097 |
| constant base rate | 0.2504 |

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
| 2.5y | 0.586 | 5,627 |
| 2.8y | 0.554 | 5,627 |
| 3.0y | 0.529 | 5,627 |
| 3.2y | 0.502 | 5,627 |
| 3.5y | 0.480 | 5,627 |
| 3.8y | 0.456 | 5,627 |
| 4.0y | 0.434 | 5,627 |
| 4.2y | 0.419 | 5,627 |
| 4.5y | 0.405 | 5,627 |
| 4.8y | 0.390 | 5,627 |
| 5.0y | 0.375 | 5,627 |
| 5.2y | 0.364 | 5,627 |
| 5.5y | 0.355 | 5,627 |
| 5.8y | 0.344 | 5,627 |
| 6.0y | 0.335 | 5,627 |
| 6.2y | 0.326 | 5,627 |
| 6.5y | 0.319 | 5,627 |
| 6.8y | 0.310 | 5,627 |
| 7.0y | 0.303 | 5,627 |
| 7.2y | 0.296 | 5,627 |
| 7.5y | 0.290 | 5,627 |
| 7.8y | 0.282 | 5,627 |
| 8.0y | 0.277 | 5,627 |
| 8.2y | 0.273 | 5,627 |
| 8.5y | 0.269 | 5,627 |
| 8.8y | 0.265 | 5,627 |
| 9.0y | 0.261 | 5,627 |
| 9.2y | 0.257 | 5,627 |
| 9.5y | 0.254 | 5,627 |
| 9.8y | 0.252 | 5,627 |
| 10y | 0.249 | 5,627 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.168 | 0.280 | 21,406 |
| 0.2–0.3 | 0.248 | 0.318 | 27,522 |
| 0.3–0.4 | 0.355 | 0.379 | 18,348 |
| 0.4–0.5 | 0.451 | 0.439 | 12,232 |
| 0.5–0.6 | 0.548 | 0.526 | 12,232 |
| 0.6–0.7 | 0.648 | 0.624 | 9,174 |
| 0.7–0.8 | 0.749 | 0.727 | 9,174 |
| 0.8–0.9 | 0.845 | 0.830 | 6,116 |
| 0.9–1.0 | 0.954 | 0.952 | 9,174 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.2–0.3 | 0.249 | 0.298 | 45,870 |
| 0.3–0.4 | 0.347 | 0.380 | 24,464 |
| 0.4–0.5 | 0.451 | 0.468 | 15,290 |
| 0.5–0.6 | 0.544 | 0.566 | 9,174 |
| 0.6–0.7 | 0.635 | 0.656 | 9,174 |
| 0.7–0.8 | 0.748 | 0.766 | 9,174 |
| 0.8–0.9 | 0.863 | 0.878 | 6,116 |
| 0.9–1.0 | 0.971 | 0.976 | 6,116 |

### Wikidata heads of government — tenure under one year: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 165 entities, 56,047 observations
- Empirical half-life: **3.4y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.7y**, shape error 0.065
- Fitted with baseline (decay to b): b = 0.16, half-life = **2.6y**, shape error 0.027

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2011 |
| fitted half life | 0.2024 |
| constant base rate | 0.2482 |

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
| 2.5y | 0.606 | 1,367 |
| 2.8y | 0.576 | 1,367 |
| 3.0y | 0.557 | 1,367 |
| 3.2y | 0.518 | 1,367 |
| 3.5y | 0.486 | 1,367 |
| 3.8y | 0.454 | 1,367 |
| 4.0y | 0.424 | 1,367 |
| 4.2y | 0.407 | 1,367 |
| 4.5y | 0.386 | 1,367 |
| 4.8y | 0.371 | 1,367 |
| 5.0y | 0.350 | 1,367 |
| 5.2y | 0.339 | 1,367 |
| 5.5y | 0.335 | 1,367 |
| 5.8y | 0.328 | 1,367 |
| 6.0y | 0.319 | 1,367 |
| 6.2y | 0.313 | 1,367 |
| 6.5y | 0.309 | 1,367 |
| 6.8y | 0.303 | 1,367 |
| 7.0y | 0.296 | 1,367 |
| 7.2y | 0.283 | 1,367 |
| 7.5y | 0.274 | 1,367 |
| 7.8y | 0.261 | 1,367 |
| 8.0y | 0.255 | 1,367 |
| 8.2y | 0.253 | 1,367 |
| 8.5y | 0.250 | 1,367 |
| 8.8y | 0.241 | 1,367 |
| 9.0y | 0.239 | 1,367 |
| 9.2y | 0.230 | 1,367 |
| 9.5y | 0.226 | 1,367 |
| 9.8y | 0.222 | 1,367 |
| 10y | 0.218 | 1,367 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.173 | 0.248 | 5,236 |
| 0.2–0.3 | 0.247 | 0.292 | 5,984 |
| 0.3–0.4 | 0.344 | 0.336 | 4,488 |
| 0.4–0.5 | 0.446 | 0.397 | 3,740 |
| 0.5–0.6 | 0.552 | 0.536 | 2,992 |
| 0.6–0.7 | 0.652 | 0.628 | 2,244 |
| 0.7–0.8 | 0.752 | 0.716 | 2,244 |
| 0.8–0.9 | 0.847 | 0.818 | 1,496 |
| 0.9–1.0 | 0.954 | 0.948 | 2,244 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.196 | 0.235 | 1,496 |
| 0.2–0.3 | 0.245 | 0.277 | 9,724 |
| 0.3–0.4 | 0.347 | 0.341 | 5,236 |
| 0.4–0.5 | 0.448 | 0.420 | 3,740 |
| 0.5–0.6 | 0.553 | 0.567 | 2,992 |
| 0.6–0.7 | 0.657 | 0.654 | 2,244 |
| 0.7–0.8 | 0.746 | 0.732 | 1,496 |
| 0.8–0.9 | 0.852 | 0.842 | 2,244 |
| 0.9–1.0 | 0.974 | 0.977 | 1,496 |

### Wikidata heads of government — tenure one to five years: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 156 entities, 113,898 observations
- Empirical half-life: **3.0y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.5y**, shape error 0.095
- Fitted with baseline (decay to b): b = 0.19, half-life = **2.2y**, shape error 0.011

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2066 |
| fitted half life | 0.2090 |
| constant base rate | 0.2502 |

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
| 2.5y | 0.555 | 2,778 |
| 2.8y | 0.525 | 2,778 |
| 3.0y | 0.496 | 2,778 |
| 3.2y | 0.471 | 2,778 |
| 3.5y | 0.453 | 2,778 |
| 3.8y | 0.432 | 2,778 |
| 4.0y | 0.412 | 2,778 |
| 4.2y | 0.398 | 2,778 |
| 4.5y | 0.389 | 2,778 |
| 4.8y | 0.372 | 2,778 |
| 5.0y | 0.361 | 2,778 |
| 5.2y | 0.346 | 2,778 |
| 5.5y | 0.337 | 2,778 |
| 5.8y | 0.321 | 2,778 |
| 6.0y | 0.312 | 2,778 |
| 6.2y | 0.299 | 2,778 |
| 6.5y | 0.291 | 2,778 |
| 6.8y | 0.278 | 2,778 |
| 7.0y | 0.272 | 2,778 |
| 7.2y | 0.266 | 2,778 |
| 7.5y | 0.262 | 2,778 |
| 7.8y | 0.256 | 2,778 |
| 8.0y | 0.252 | 2,778 |
| 8.2y | 0.247 | 2,778 |
| 8.5y | 0.245 | 2,778 |
| 8.8y | 0.241 | 2,778 |
| 9.0y | 0.239 | 2,778 |
| 9.2y | 0.237 | 2,778 |
| 9.5y | 0.237 | 2,778 |
| 9.8y | 0.236 | 2,778 |
| 10y | 0.235 | 2,778 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.152 | 0.269 | 14,820 |
| 0.2–0.3 | 0.245 | 0.315 | 11,856 |
| 0.3–0.4 | 0.345 | 0.388 | 7,410 |
| 0.4–0.5 | 0.450 | 0.452 | 7,410 |
| 0.5–0.6 | 0.556 | 0.538 | 4,446 |
| 0.6–0.7 | 0.653 | 0.632 | 4,446 |
| 0.7–0.8 | 0.746 | 0.731 | 2,964 |
| 0.8–0.9 | 0.853 | 0.845 | 4,446 |
| 0.9–1.0 | 0.974 | 0.975 | 2,964 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.193 | 0.262 | 5,928 |
| 0.2–0.3 | 0.241 | 0.297 | 20,748 |
| 0.3–0.4 | 0.347 | 0.399 | 10,374 |
| 0.4–0.5 | 0.450 | 0.478 | 5,928 |
| 0.5–0.6 | 0.542 | 0.568 | 4,446 |
| 0.6–0.7 | 0.645 | 0.670 | 4,446 |
| 0.7–0.8 | 0.750 | 0.773 | 2,964 |
| 0.8–0.9 | 0.851 | 0.869 | 2,964 |
| 0.9–1.0 | 0.968 | 0.975 | 2,964 |

### Wikidata heads of government — tenure over five years: the head of government of country X is Y

- Still correct means: the same Y is the unique head of government at the later date
- 88 entities, 60,762 observations
- Empirical half-life: **3.8y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **4.5y**, shape error 0.085
- Fitted with baseline (decay to b): b = 0.27, half-life = **2.4y**, shape error 0.019

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2122 |
| fitted half life | 0.2147 |
| constant base rate | 0.2502 |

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
| 2.5y | 0.624 | 1,482 |
| 2.8y | 0.590 | 1,482 |
| 3.0y | 0.564 | 1,482 |
| 3.2y | 0.544 | 1,482 |
| 3.5y | 0.525 | 1,482 |
| 3.8y | 0.504 | 1,482 |
| 4.0y | 0.485 | 1,482 |
| 4.2y | 0.469 | 1,482 |
| 4.5y | 0.453 | 1,482 |
| 4.8y | 0.441 | 1,482 |
| 5.0y | 0.425 | 1,482 |
| 5.2y | 0.418 | 1,482 |
| 5.5y | 0.408 | 1,482 |
| 5.8y | 0.403 | 1,482 |
| 6.0y | 0.393 | 1,482 |
| 6.2y | 0.389 | 1,482 |
| 6.5y | 0.381 | 1,482 |
| 6.8y | 0.377 | 1,482 |
| 7.0y | 0.366 | 1,482 |
| 7.2y | 0.362 | 1,482 |
| 7.5y | 0.355 | 1,482 |
| 7.8y | 0.351 | 1,482 |
| 8.0y | 0.343 | 1,482 |
| 8.2y | 0.340 | 1,482 |
| 8.5y | 0.333 | 1,482 |
| 8.8y | 0.330 | 1,482 |
| 9.0y | 0.321 | 1,482 |
| 9.2y | 0.318 | 1,482 |
| 9.5y | 0.312 | 1,482 |
| 9.8y | 0.309 | 1,482 |
| 10y | 0.302 | 1,482 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.200 | 0.324 | 828 |
| 0.2–0.3 | 0.251 | 0.348 | 8,280 |
| 0.3–0.4 | 0.352 | 0.394 | 5,796 |
| 0.4–0.5 | 0.448 | 0.440 | 4,140 |
| 0.5–0.6 | 0.548 | 0.515 | 4,140 |
| 0.6–0.7 | 0.656 | 0.617 | 3,312 |
| 0.7–0.8 | 0.755 | 0.735 | 2,484 |
| 0.8–0.9 | 0.852 | 0.841 | 2,484 |
| 0.9–1.0 | 0.961 | 0.960 | 2,484 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.2–0.3 | 0.294 | 0.329 | 3,312 |
| 0.3–0.4 | 0.342 | 0.377 | 12,420 |
| 0.4–0.5 | 0.450 | 0.467 | 5,796 |
| 0.5–0.6 | 0.549 | 0.564 | 3,312 |
| 0.6–0.7 | 0.652 | 0.683 | 3,312 |
| 0.7–0.8 | 0.750 | 0.787 | 1,656 |
| 0.8–0.9 | 0.852 | 0.880 | 2,484 |
| 0.9–1.0 | 0.973 | 0.979 | 1,656 |

### Interpretation and limitations

The decay-to-zero fits are 3.7y (new), 3.5y (settled), and 4.5y (long);
the with-baseline fits are 2.6y, 2.2y, and 2.4y respectively. The decay-to-zero
fit has a worse held-out Brier score in every group (0.2024 vs 0.2011,
0.2090 vs 0.2066, and 0.2147 vs 0.2122). The apparent ordering from the
decay-to-zero fit reverses under the with-baseline fit, so these results do
not establish that longer-tenure facts last longer.

Each country-snapshot contributes observations at up to 41 lags. Those
observations are correlated, so the effective sample is far smaller than the
observation counts shown above; no confidence interval is given. A later date
with zero or multiple covering statements is counted as not still correct,
whereas a baseline date with zero or multiple covering statements is excluded.
This asymmetric coverage rule can bias the measured decay.

The committed aggregate contains 165 usable countries (the `all snapshots`
entity count). The original run did not persist the raw statement count or
the number of excluded countries, so those two counts cannot be recovered
from these aggregates.
