### ECB EUR exchange rate ±0.1% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.1%
- 12 entities, 266,253 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **3.7y**, shape error 0.070
- Fitted with baseline (decay to b): b = 0.75, half-life = **116d**, shape error 0.011

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1671 |
| fitted half life | 0.1680 |
| constant base rate | 0.1701 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 20,481 |
| 1.0d | 0.999 | 20,481 |
| 2.0d | 0.999 | 20,481 |
| 3.0d | 0.998 | 20,481 |
| 5.0d | 0.996 | 20,481 |
| 7.0d | 0.992 | 20,481 |
| 14d | 0.980 | 20,481 |
| 30d | 0.956 | 20,481 |
| 61d | 0.914 | 20,481 |
| 91d | 0.891 | 20,481 |
| 182d | 0.845 | 20,481 |
| 365d | 0.779 | 20,481 |
| 2.0y | 0.754 | 20,481 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.995 | 0.827 | 98,696 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.993 | 0.827 | 98,696 |

### ECB EUR exchange rate ±0.1% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.1%
- 41 entities, 2,914,990 observations
- Empirical half-life: **1.4d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **2.2d**, shape error 0.240 — poor fit
- Fitted with baseline (decay to b): b = 0.23, half-life = **24h**, shape error 0.097

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2162 |
| constant base rate | 0.2518 |
| fitted half life | 0.2567 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 224,230 |
| 1.0d | 0.515 | 224,230 |
| 2.0d | 0.479 | 224,230 |
| 3.0d | 0.348 | 224,230 |
| 5.0d | 0.303 | 224,230 |
| 7.0d | 0.281 | 224,230 |
| 14d | 0.253 | 224,230 |
| 30d | 0.231 | 224,230 |
| 61d | 0.216 | 224,230 |
| 91d | 0.211 | 224,230 |
| 182d | 0.200 | 224,230 |
| 365d | 0.193 | 224,230 |
| 2.0y | 0.188 | 224,230 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.009 | 0.291 | 800,896 |
| 0.1–0.2 | 0.141 | 0.369 | 100,112 |
| 0.3–0.4 | 0.309 | 0.409 | 100,112 |
| 0.4–0.5 | 0.457 | 0.528 | 100,112 |
| 0.6–0.7 | 0.676 | 0.562 | 100,112 |
| 0.9–1.0 | 1.000 | 1.000 | 100,112 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.173 | 0.300 | 901,008 |
| 0.2–0.3 | 0.271 | 0.409 | 100,112 |
| 0.3–0.4 | 0.374 | 0.528 | 100,112 |
| 0.5–0.6 | 0.582 | 0.562 | 100,112 |
| 0.9–1.0 | 1.000 | 1.000 | 100,112 |

### ECB EUR exchange rate ±0.5% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.5%
- 12 entities, 266,253 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **50y**, shape error 0.007
- Fitted with baseline (decay to b): b = 0.97, half-life = **289d**, shape error 0.003

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.0086 |
| fitted half life | 0.0086 |
| constant base rate | 0.0086 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 20,481 |
| 1.0d | 1.000 | 20,481 |
| 2.0d | 1.000 | 20,481 |
| 3.0d | 1.000 | 20,481 |
| 5.0d | 1.000 | 20,481 |
| 7.0d | 1.000 | 20,481 |
| 14d | 0.999 | 20,481 |
| 30d | 0.999 | 20,481 |
| 61d | 0.997 | 20,481 |
| 91d | 0.994 | 20,481 |
| 182d | 0.986 | 20,481 |
| 365d | 0.983 | 20,481 |
| 2.0y | 0.977 | 20,481 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.998 | 0.991 | 98,696 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 0.997 | 0.991 | 98,696 |

### ECB EUR exchange rate ±0.5% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 0.5%
- 41 entities, 2,914,990 observations
- Empirical half-life: **9.9d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **11d**, shape error 0.304 — poor fit
- Fitted with baseline (decay to b): b = 0.30, half-life = **4.1d**, shape error 0.088

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.2096 |
| constant base rate | 0.2538 |
| fitted half life | 0.2568 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 224,230 |
| 1.0d | 0.826 | 224,230 |
| 2.0d | 0.756 | 224,230 |
| 3.0d | 0.684 | 224,230 |
| 5.0d | 0.601 | 224,230 |
| 7.0d | 0.534 | 224,230 |
| 14d | 0.452 | 224,230 |
| 30d | 0.381 | 224,230 |
| 61d | 0.329 | 224,230 |
| 91d | 0.304 | 224,230 |
| 182d | 0.268 | 224,230 |
| 365d | 0.244 | 224,230 |
| 2.0y | 0.227 | 224,230 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.016 | 0.355 | 600,672 |
| 0.3–0.4 | 0.318 | 0.506 | 100,112 |
| 0.5–0.6 | 0.564 | 0.580 | 100,112 |
| 0.6–0.7 | 0.664 | 0.641 | 100,112 |
| 0.7–0.8 | 0.782 | 0.716 | 100,112 |
| 0.8–0.9 | 0.849 | 0.780 | 100,112 |
| 0.9–1.0 | 0.961 | 0.921 | 200,224 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.2–0.3 | 0.251 | 0.355 | 600,672 |
| 0.3–0.4 | 0.316 | 0.506 | 100,112 |
| 0.4–0.5 | 0.472 | 0.580 | 100,112 |
| 0.5–0.6 | 0.564 | 0.641 | 100,112 |
| 0.6–0.7 | 0.695 | 0.716 | 100,112 |
| 0.7–0.8 | 0.780 | 0.780 | 100,112 |
| 0.8–0.9 | 0.880 | 0.841 | 100,112 |
| 0.9–1.0 | 1.000 | 1.000 | 100,112 |

### ECB EUR exchange rate ±2.0% — pegged: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 2.0%
- 12 entities, 266,253 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **infinite**, shape error 0.000
- Fitted with baseline (decay to b): b = 0.99, half-life = **188y**, shape error 0.000

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life | 0.0001 |
| fitted half life with baseline | 0.0001 |
| constant base rate | 0.0001 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 20,481 |
| 1.0d | 1.000 | 20,481 |
| 2.0d | 1.000 | 20,481 |
| 3.0d | 1.000 | 20,481 |
| 5.0d | 1.000 | 20,481 |
| 7.0d | 1.000 | 20,481 |
| 14d | 1.000 | 20,481 |
| 30d | 1.000 | 20,481 |
| 61d | 1.000 | 20,481 |
| 91d | 1.000 | 20,481 |
| 182d | 1.000 | 20,481 |
| 365d | 1.000 | 20,481 |
| 2.0y | 1.000 | 20,481 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 1.000 | 1.000 | 98,696 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.9–1.0 | 1.000 | 1.000 | 98,696 |

### ECB EUR exchange rate ±2.0% — floating: 1 EUR = R units of currency X

- Still correct means: the ECB rate on the last published day at or before snapshot + lag differs from the snapshot rate by no more than 2.0%
- 41 entities, 2,914,990 observations
- Empirical half-life: **154d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **178d**, shape error 0.282 — poor fit
- Fitted with baseline (decay to b): b = 0.39, half-life = **43d**, shape error 0.050

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1334 |
| fitted half life | 0.1492 |
| constant base rate | 0.1777 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 224,230 |
| 1.0d | 0.993 | 224,230 |
| 2.0d | 0.982 | 224,230 |
| 3.0d | 0.972 | 224,230 |
| 5.0d | 0.952 | 224,230 |
| 7.0d | 0.917 | 224,230 |
| 14d | 0.838 | 224,230 |
| 30d | 0.727 | 224,230 |
| 61d | 0.618 | 224,230 |
| 91d | 0.565 | 224,230 |
| 182d | 0.472 | 224,230 |
| 365d | 0.391 | 224,230 |
| 2.0y | 0.341 | 224,230 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.025 | 0.378 | 100,112 |
| 0.1–0.2 | 0.159 | 0.448 | 100,112 |
| 0.4–0.5 | 0.400 | 0.524 | 100,112 |
| 0.6–0.7 | 0.633 | 0.605 | 100,112 |
| 0.7–0.8 | 0.736 | 0.654 | 100,112 |
| 0.8–0.9 | 0.860 | 0.752 | 100,112 |
| 0.9–1.0 | 0.978 | 0.952 | 700,784 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.3–0.4 | 0.361 | 0.450 | 300,336 |
| 0.4–0.5 | 0.495 | 0.605 | 100,112 |
| 0.5–0.6 | 0.588 | 0.654 | 100,112 |
| 0.7–0.8 | 0.746 | 0.752 | 100,112 |
| 0.8–0.9 | 0.866 | 0.848 | 100,112 |
| 0.9–1.0 | 0.969 | 0.969 | 600,672 |

## Data and states

- 41 currencies with at least five years of data; 0 excluded for shorter histories.
- Business-day snapshots: 2000-01-03 to 2024-12-03; ECB rates through 2026-12-03.
- Currencies classified as pegged at one or more snapshots: BGN, CYP, DKK, EEK, HRK, ILS, ISK, LTL, LVL, MTL, ROL, SIT.
