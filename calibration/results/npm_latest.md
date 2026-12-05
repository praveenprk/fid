### npm latest version — all snapshots: the latest version of package X is Y

- Still correct means: Y is still the highest non-prerelease, non-deprecated version on npm
- 966 entities, 1,053,988 observations
- Empirical half-life: **181d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **221d**, shape error 0.145 — poor fit
- Fitted with baseline (decay to b): b = 0.30, half-life = **84d**, shape error 0.055

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1536 |
| fitted half life | 0.1603 |
| constant base rate | 0.2235 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 81,076 |
| 1.0d | 0.987 | 81,076 |
| 3.0d | 0.963 | 81,076 |
| 7.0d | 0.920 | 81,076 |
| 14d | 0.872 | 81,076 |
| 30d | 0.794 | 81,076 |
| 61d | 0.695 | 81,076 |
| 91d | 0.628 | 81,076 |
| 182d | 0.498 | 81,076 |
| 274d | 0.419 | 81,076 |
| 365d | 0.365 | 81,076 |
| 1.5y | 0.292 | 81,076 |
| 2.0y | 0.247 | 81,076 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.147 | 0.266 | 83,022 |
| 0.3–0.4 | 0.327 | 0.362 | 41,511 |
| 0.4–0.5 | 0.432 | 0.414 | 41,511 |
| 0.5–0.6 | 0.573 | 0.491 | 41,511 |
| 0.7–0.8 | 0.757 | 0.618 | 41,511 |
| 0.8–0.9 | 0.830 | 0.685 | 41,511 |
| 0.9–1.0 | 0.973 | 0.919 | 249,066 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.3–0.4 | 0.333 | 0.327 | 166,044 |
| 0.4–0.5 | 0.467 | 0.491 | 41,511 |
| 0.6–0.7 | 0.642 | 0.618 | 41,511 |
| 0.7–0.8 | 0.733 | 0.685 | 41,511 |
| 0.8–0.9 | 0.853 | 0.785 | 41,511 |
| 0.9–1.0 | 0.973 | 0.946 | 207,555 |

### npm latest version — latest released in the 30 days before: the latest version of package X is Y

- Still correct means: Y is still the highest non-prerelease, non-deprecated version on npm
- 964 entities, 224,731 observations
- Empirical half-life: **29d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **35d**, shape error 0.135 — poor fit
- Fitted with baseline (decay to b): b = 0.11, half-life = **25d**, shape error 0.092

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1286 |
| fitted half life | 0.1325 |
| constant base rate | 0.2464 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 17,287 |
| 1.0d | 0.955 | 17,287 |
| 3.0d | 0.879 | 17,287 |
| 7.0d | 0.752 | 17,287 |
| 14d | 0.634 | 17,287 |
| 30d | 0.487 | 17,287 |
| 61d | 0.340 | 17,287 |
| 91d | 0.271 | 17,287 |
| 182d | 0.161 | 17,287 |
| 274d | 0.116 | 17,287 |
| 365d | 0.089 | 17,287 |
| 1.5y | 0.060 | 17,287 |
| 2.0y | 0.043 | 17,287 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.008 | 0.087 | 45,950 |
| 0.1–0.2 | 0.183 | 0.257 | 9,190 |
| 0.3–0.4 | 0.320 | 0.326 | 9,190 |
| 0.5–0.6 | 0.571 | 0.474 | 9,190 |
| 0.7–0.8 | 0.770 | 0.626 | 9,190 |
| 0.8–0.9 | 0.878 | 0.745 | 9,190 |
| 0.9–1.0 | 0.976 | 0.942 | 27,570 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.134 | 0.115 | 55,140 |
| 0.2–0.3 | 0.289 | 0.326 | 9,190 |
| 0.5–0.6 | 0.511 | 0.474 | 9,190 |
| 0.7–0.8 | 0.722 | 0.626 | 9,190 |
| 0.8–0.9 | 0.848 | 0.745 | 9,190 |
| 0.9–1.0 | 0.969 | 0.942 | 27,570 |

### npm latest version — latest is 30 days to 1 year old: the latest version of package X is Y

- Still correct means: Y is still the highest non-prerelease, non-deprecated version on npm
- 941 entities, 502,723 observations
- Empirical half-life: **158d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **180d**, shape error 0.101 — poor fit
- Fitted with baseline (decay to b): b = 0.19, half-life = **107d**, shape error 0.036

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1343 |
| fitted half life | 0.1372 |
| constant base rate | 0.2282 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 38,671 |
| 1.0d | 0.993 | 38,671 |
| 3.0d | 0.979 | 38,671 |
| 7.0d | 0.949 | 38,671 |
| 14d | 0.908 | 38,671 |
| 30d | 0.824 | 38,671 |
| 61d | 0.708 | 38,671 |
| 91d | 0.622 | 38,671 |
| 182d | 0.457 | 38,671 |
| 274d | 0.358 | 38,671 |
| 365d | 0.293 | 38,671 |
| 1.5y | 0.209 | 38,671 |
| 2.0y | 0.161 | 38,671 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.063 | 0.158 | 19,479 |
| 0.1–0.2 | 0.126 | 0.206 | 19,479 |
| 0.2–0.3 | 0.252 | 0.291 | 19,479 |
| 0.3–0.4 | 0.355 | 0.355 | 19,479 |
| 0.5–0.6 | 0.503 | 0.453 | 19,479 |
| 0.7–0.8 | 0.752 | 0.657 | 38,958 |
| 0.8–0.9 | 0.893 | 0.819 | 19,479 |
| 0.9–1.0 | 0.981 | 0.965 | 97,395 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.198 | 0.158 | 19,479 |
| 0.2–0.3 | 0.242 | 0.248 | 38,958 |
| 0.3–0.4 | 0.332 | 0.355 | 19,479 |
| 0.4–0.5 | 0.445 | 0.453 | 19,479 |
| 0.6–0.7 | 0.645 | 0.614 | 19,479 |
| 0.7–0.8 | 0.740 | 0.700 | 19,479 |
| 0.8–0.9 | 0.860 | 0.819 | 19,479 |
| 0.9–1.0 | 0.975 | 0.965 | 97,395 |

### npm latest version — no new latest version for over a year: the latest version of package X is Y

- Still correct means: Y is still the highest non-prerelease, non-deprecated version on npm
- 687 entities, 326,534 observations
- Empirical half-life: **—** (never fell to 50% in the observed range)
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **1.8y**, shape error 0.049
- Fitted with baseline (decay to b): b = 0.42, half-life = **289d**, shape error 0.004

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1022 |
| fitted half life | 0.1027 |
| constant base rate | 0.1294 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 25,118 |
| 1.0d | 0.999 | 25,118 |
| 3.0d | 0.996 | 25,118 |
| 7.0d | 0.990 | 25,118 |
| 14d | 0.981 | 25,118 |
| 30d | 0.957 | 25,118 |
| 61d | 0.919 | 25,118 |
| 91d | 0.883 | 25,118 |
| 182d | 0.792 | 25,118 |
| 274d | 0.721 | 25,118 |
| 365d | 0.665 | 25,118 |
| 1.5y | 0.579 | 25,118 |
| 2.0y | 0.519 | 25,118 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.4–0.5 | 0.467 | 0.519 | 12,842 |
| 0.5–0.6 | 0.565 | 0.582 | 12,842 |
| 0.6–0.7 | 0.683 | 0.668 | 12,842 |
| 0.7–0.8 | 0.751 | 0.725 | 12,842 |
| 0.8–0.9 | 0.827 | 0.795 | 12,842 |
| 0.9–1.0 | 0.974 | 0.966 | 102,736 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.5–0.6 | 0.548 | 0.550 | 25,684 |
| 0.6–0.7 | 0.659 | 0.668 | 12,842 |
| 0.7–0.8 | 0.755 | 0.760 | 25,684 |
| 0.8–0.9 | 0.884 | 0.884 | 12,842 |
| 0.9–1.0 | 0.978 | 0.978 | 89,894 |

Skipped 0 package entities during fetch. 34 of 1,000 names had no stable
release (966 used). Deprecation status is today's status, applied to
historical releases. Ground truth is the highest stable version, not
necessarily the latest dist-tag npm installs; that definition difference
may partly explain the gap from PyPI. Registry metadata is a current view
and may omit unpublished versions.
