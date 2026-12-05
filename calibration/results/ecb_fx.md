### ECB EUR exchange rate ±0.1% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.1%
- 11 entities, 244,039 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.1y**, shape error 0.076
- Fitted with baseline (decay to b): b = 0.72, half-life = **124d**, shape error 0.013

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1741 |
| fitted half life | 0.1758 |
| constant base rate | 0.1787 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 19,175 |
| 1.0d | 0.999 | 19,170 |
| 2.0d | 0.999 | 19,167 |
| 3.0d | 0.998 | 19,164 |
| 5.0d | 0.996 | 19,156 |
| 7.0d | 0.992 | 19,150 |
| 14d | 0.979 | 19,125 |
| 30d | 0.953 | 19,067 |
| 61d | 0.908 | 18,956 |
| 91d | 0.884 | 18,850 |
| 182d | 0.834 | 18,549 |
| 365d | 0.757 | 17,946 |
| 2.0y | 0.716 | 16,564 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.995 | 0.818 | 90,176 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.992 | 0.818 | 90,176 |

### ECB EUR exchange rate ±0.1% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.1%
- 40 entities, 2,428,347 observations
- Empirical half-life: **21h**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **1.3d**, shape error 0.160 — poor fit
- Fitted with baseline (decay to b): b = 0.08, half-life = **24h**, shape error 0.115 — poor fit

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1119 |
| fitted half life | 0.1167 |
| constant base rate | 0.1746 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 187,315 |
| 1.0d | 0.419 | 187,309 |
| 2.0d | 0.376 | 187,303 |
| 3.0d | 0.219 | 187,299 |
| 5.0d | 0.166 | 187,292 |
| 7.0d | 0.139 | 187,285 |
| 14d | 0.106 | 187,255 |
| 30d | 0.079 | 187,183 |
| 61d | 0.062 | 187,052 |
| 91d | 0.054 | 186,925 |
| 182d | 0.042 | 186,511 |
| 365d | 0.033 | 185,673 |
| 2.0y | 0.026 | 183,945 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.008 | 0.095 | 692,884 |
| 0.1–0.2 | 0.179 | 0.236 | 77,370 |
| 0.3–0.4 | 0.318 | 0.389 | 77,373 |
| 0.5–0.6 | 0.564 | 0.433 | 77,376 |
| 0.9–1.0 | 1.000 | 1.000 | 77,379 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.074 | 0.095 | 692,884 |
| 0.1–0.2 | 0.178 | 0.236 | 77,370 |
| 0.2–0.3 | 0.292 | 0.389 | 77,373 |
| 0.5–0.6 | 0.524 | 0.433 | 77,376 |
| 0.9–1.0 | 1.000 | 1.000 | 77,379 |

### ECB EUR exchange rate ±0.5% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.5%
- 11 entities, 244,039 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **67y**, shape error 0.010
- Fitted with baseline (decay to b): b = 0.98, half-life = **158d**, shape error 0.005

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.0059 |
| fitted half life | 0.0059 |
| constant base rate | 0.0059 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 19,175 |
| 1.0d | 1.000 | 19,170 |
| 2.0d | 1.000 | 19,167 |
| 3.0d | 1.000 | 19,164 |
| 5.0d | 1.000 | 19,156 |
| 7.0d | 1.000 | 19,150 |
| 14d | 0.999 | 19,125 |
| 30d | 0.999 | 19,067 |
| 61d | 0.997 | 18,956 |
| 91d | 0.994 | 18,850 |
| 182d | 0.985 | 18,549 |
| 365d | 0.985 | 17,946 |
| 2.0y | 0.986 | 16,564 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.997 | 0.994 | 90,176 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.997 | 0.994 | 90,176 |

### ECB EUR exchange rate ±0.5% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.5%
- 40 entities, 2,428,347 observations
- Empirical half-life: **5.5d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **6.2d**, shape error 0.224 — poor fit
- Fitted with baseline (decay to b): b = 0.16, half-life = **4.1d**, shape error 0.106 — poor fit

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1678 |
| fitted half life | 0.1806 |
| constant base rate | 0.2444 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 187,315 |
| 1.0d | 0.791 | 187,309 |
| 2.0d | 0.708 | 187,303 |
| 3.0d | 0.622 | 187,299 |
| 5.0d | 0.522 | 187,292 |
| 7.0d | 0.442 | 187,285 |
| 14d | 0.344 | 187,255 |
| 30d | 0.259 | 187,183 |
| 61d | 0.196 | 187,052 |
| 91d | 0.166 | 186,925 |
| 182d | 0.123 | 186,511 |
| 365d | 0.092 | 185,673 |
| 2.0y | 0.070 | 183,945 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.005 | 0.165 | 460,804 |
| 0.1–0.2 | 0.195 | 0.361 | 77,349 |
| 0.4–0.5 | 0.441 | 0.457 | 77,364 |
| 0.5–0.6 | 0.557 | 0.536 | 77,367 |
| 0.7–0.8 | 0.748 | 0.675 | 154,743 |
| 0.8–0.9 | 0.890 | 0.795 | 77,376 |
| 0.9–1.0 | 1.000 | 1.000 | 77,379 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.151 | 0.165 | 460,804 |
| 0.2–0.3 | 0.226 | 0.361 | 77,349 |
| 0.4–0.5 | 0.404 | 0.457 | 77,364 |
| 0.5–0.6 | 0.509 | 0.536 | 77,367 |
| 0.6–0.7 | 0.657 | 0.633 | 77,370 |
| 0.7–0.8 | 0.752 | 0.716 | 77,373 |
| 0.8–0.9 | 0.865 | 0.795 | 77,376 |
| 0.9–1.0 | 1.000 | 1.000 | 77,379 |

### ECB EUR exchange rate ±2.0% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 2.0%
- 11 entities, 244,039 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **infinite**, shape error 0.000
- Fitted with baseline (decay to b): b = 0.99, half-life = **156y**, shape error 0.000

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life | 0.0001 |
| fitted half life with baseline | 0.0001 |
| constant base rate | 0.0001 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 19,175 |
| 1.0d | 1.000 | 19,170 |
| 2.0d | 1.000 | 19,167 |
| 3.0d | 1.000 | 19,164 |
| 5.0d | 1.000 | 19,156 |
| 7.0d | 1.000 | 19,150 |
| 14d | 1.000 | 19,125 |
| 30d | 1.000 | 19,067 |
| 61d | 1.000 | 18,956 |
| 91d | 1.000 | 18,850 |
| 182d | 1.000 | 18,549 |
| 365d | 1.000 | 17,946 |
| 2.0y | 1.000 | 16,564 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 1.000 | 1.000 | 90,176 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 1.000 | 1.000 | 90,176 |

### ECB EUR exchange rate ±2.0% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 2.0%
- 40 entities, 2,428,347 observations
- Empirical half-life: **81d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **95d**, shape error 0.201 — poor fit
- Fitted with baseline (decay to b): b = 0.27, half-life = **43d**, shape error 0.064

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1313 |
| fitted half life | 0.1400 |
| constant base rate | 0.2081 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 187,315 |
| 1.0d | 0.992 | 187,309 |
| 2.0d | 0.979 | 187,303 |
| 3.0d | 0.966 | 187,299 |
| 5.0d | 0.942 | 187,292 |
| 7.0d | 0.901 | 187,285 |
| 14d | 0.806 | 187,255 |
| 30d | 0.673 | 187,183 |
| 61d | 0.542 | 187,052 |
| 91d | 0.478 | 186,925 |
| 182d | 0.366 | 186,511 |
| 365d | 0.268 | 185,673 |
| 2.0y | 0.206 | 183,945 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.034 | 0.239 | 152,095 |
| 0.2–0.3 | 0.253 | 0.382 | 76,965 |
| 0.5–0.6 | 0.503 | 0.488 | 77,184 |
| 0.6–0.7 | 0.631 | 0.552 | 77,247 |
| 0.7–0.8 | 0.797 | 0.679 | 77,313 |
| 0.8–0.9 | 0.900 | 0.804 | 77,349 |
| 0.9–1.0 | 0.978 | 0.960 | 464,229 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.2–0.3 | 0.274 | 0.287 | 229,060 |
| 0.4–0.5 | 0.429 | 0.488 | 77,184 |
| 0.5–0.6 | 0.535 | 0.552 | 77,247 |
| 0.7–0.8 | 0.715 | 0.679 | 77,313 |
| 0.8–0.9 | 0.850 | 0.804 | 77,349 |
| 0.9–1.0 | 0.965 | 0.960 | 464,229 |

## Data and states

- 41 currencies with at least five years of data; 0 excluded for shorter histories.
- Business-day snapshots: 2000-01-03 to 2024-12-03; ECB rates through 2026-12-03.
- Currencies classified as pegged at one or more snapshots: BGN, CYP, DKK, EEK, HRK, ILS, ISK, LTL, LVL, MTL, ROL, SIT.
