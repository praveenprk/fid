### crates.io latest version — all snapshots: the latest version of crate X is Y

- Still correct means: Y is still the highest stable, unyanked version on crates.io
- 970 entities, 891,514 observations
- Empirical half-life: **114d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **133d**, shape error 0.112 — poor fit
- Fitted with baseline (decay to b): b = 0.18, half-life = **77d**, shape error 0.049

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1354 |
| fitted half life | 0.1395 |
| constant base rate | 0.2381 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 68,578 |
| 1.0d | 0.989 | 68,578 |
| 3.0d | 0.967 | 68,578 |
| 7.0d | 0.929 | 68,578 |
| 14d | 0.871 | 68,578 |
| 30d | 0.770 | 68,578 |
| 61d | 0.634 | 68,578 |
| 91d | 0.542 | 68,578 |
| 182d | 0.374 | 68,578 |
| 274d | 0.286 | 68,578 |
| 365d | 0.232 | 68,578 |
| 1.5y | 0.170 | 68,578 |
| 2.0y | 0.132 | 68,578 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.039 | 0.155 | 67,906 |
| 0.1–0.2 | 0.147 | 0.234 | 33,953 |
| 0.2–0.3 | 0.237 | 0.288 | 33,953 |
| 0.3–0.4 | 0.384 | 0.375 | 33,953 |
| 0.6–0.7 | 0.620 | 0.543 | 33,953 |
| 0.7–0.8 | 0.726 | 0.635 | 33,953 |
| 0.8–0.9 | 0.854 | 0.772 | 33,953 |
| 0.9–1.0 | 0.974 | 0.953 | 169,765 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.174 | 0.155 | 67,906 |
| 0.2–0.3 | 0.225 | 0.261 | 67,906 |
| 0.3–0.4 | 0.339 | 0.375 | 33,953 |
| 0.5–0.6 | 0.545 | 0.543 | 33,953 |
| 0.6–0.7 | 0.657 | 0.635 | 33,953 |
| 0.8–0.9 | 0.808 | 0.772 | 33,953 |
| 0.9–1.0 | 0.965 | 0.953 | 169,765 |

### crates.io latest version — latest released in the 30 days before: the latest version of crate X is Y

- Still correct means: Y is still the highest stable, unyanked version on crates.io
- 969 entities, 215,761 observations
- Empirical half-life: **46d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **50d**, shape error 0.086
- Fitted with baseline (decay to b): b = 0.08, half-life = **40d**, shape error 0.055

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1135 |
| fitted half life | 0.1151 |
| constant base rate | 0.2498 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 16,597 |
| 1.0d | 0.976 | 16,597 |
| 3.0d | 0.929 | 16,597 |
| 7.0d | 0.855 | 16,597 |
| 14d | 0.749 | 16,597 |
| 30d | 0.592 | 16,597 |
| 61d | 0.419 | 16,597 |
| 91d | 0.319 | 16,597 |
| 182d | 0.165 | 16,597 |
| 274d | 0.106 | 16,597 |
| 365d | 0.073 | 16,597 |
| 1.5y | 0.045 | 16,597 |
| 2.0y | 0.031 | 16,597 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.021 | 0.084 | 40,800 |
| 0.2–0.3 | 0.276 | 0.319 | 8,160 |
| 0.4–0.5 | 0.422 | 0.421 | 8,160 |
| 0.6–0.7 | 0.654 | 0.599 | 8,160 |
| 0.8–0.9 | 0.820 | 0.756 | 8,160 |
| 0.9–1.0 | 0.963 | 0.944 | 32,640 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.082 | 0.064 | 32,640 |
| 0.1–0.2 | 0.118 | 0.166 | 8,160 |
| 0.2–0.3 | 0.267 | 0.319 | 8,160 |
| 0.3–0.4 | 0.397 | 0.421 | 8,160 |
| 0.6–0.7 | 0.625 | 0.599 | 8,160 |
| 0.8–0.9 | 0.847 | 0.809 | 16,320 |
| 0.9–1.0 | 0.979 | 0.971 | 24,480 |

### crates.io latest version — latest is 30 days to 1 year old: the latest version of crate X is Y

- Still correct means: Y is still the highest stable, unyanked version on crates.io
- 966 entities, 513,318 observations
- Empirical half-life: **112d**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **125d**, shape error 0.085
- Fitted with baseline (decay to b): b = 0.13, half-life = **87d**, shape error 0.035

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1240 |
| fitted half life | 0.1262 |
| constant base rate | 0.2397 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 39,486 |
| 1.0d | 0.992 | 39,486 |
| 3.0d | 0.975 | 39,486 |
| 7.0d | 0.942 | 39,486 |
| 14d | 0.891 | 39,486 |
| 30d | 0.792 | 39,486 |
| 61d | 0.646 | 39,486 |
| 91d | 0.544 | 39,486 |
| 182d | 0.355 | 39,486 |
| 274d | 0.256 | 39,486 |
| 365d | 0.198 | 39,486 |
| 1.5y | 0.133 | 39,486 |
| 2.0y | 0.098 | 39,486 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.0–0.1 | 0.033 | 0.119 | 39,268 |
| 0.1–0.2 | 0.134 | 0.196 | 19,634 |
| 0.2–0.3 | 0.221 | 0.253 | 19,634 |
| 0.3–0.4 | 0.367 | 0.352 | 19,634 |
| 0.6–0.7 | 0.606 | 0.543 | 19,634 |
| 0.7–0.8 | 0.714 | 0.646 | 19,634 |
| 0.8–0.9 | 0.848 | 0.792 | 19,634 |
| 0.9–1.0 | 0.973 | 0.960 | 98,170 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.1–0.2 | 0.151 | 0.144 | 58,902 |
| 0.2–0.3 | 0.231 | 0.253 | 19,634 |
| 0.3–0.4 | 0.338 | 0.352 | 19,634 |
| 0.5–0.6 | 0.555 | 0.543 | 19,634 |
| 0.6–0.7 | 0.668 | 0.646 | 19,634 |
| 0.8–0.9 | 0.817 | 0.792 | 19,634 |
| 0.9–1.0 | 0.967 | 0.960 | 98,170 |

### crates.io latest version — no new latest version for over a year: the latest version of crate X is Y

- Still correct means: Y is still the highest stable, unyanked version on crates.io
- 591 entities, 162,435 observations
- Empirical half-life: **1.2y**
- Fitted fid model (decay to 0): s0 = 1.000, half-life = **1.2y**, shape error 0.058
- Fitted with baseline (decay to b): b = 0.30, half-life = **240d**, shape error 0.008

| Predictor (held-out half) | Brier score (lower is better) |
|---|---|
| fitted half life with baseline | 0.1162 |
| fitted half life | 0.1167 |
| constant base rate | 0.1599 |

| Lag | Still correct | n |
|---|---|---|
| 0s | 1.000 | 12,495 |
| 1.0d | 0.998 | 12,495 |
| 3.0d | 0.994 | 12,495 |
| 7.0d | 0.985 | 12,495 |
| 14d | 0.971 | 12,495 |
| 30d | 0.938 | 12,495 |
| 61d | 0.882 | 12,495 |
| 91d | 0.834 | 12,495 |
| 182d | 0.711 | 12,495 |
| 274d | 0.620 | 12,495 |
| 365d | 0.550 | 12,495 |
| 1.5y | 0.450 | 12,495 |
| 2.0y | 0.377 | 12,495 |

Reliability on the held-out half, decay to 0:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.3–0.4 | 0.300 | 0.390 | 6,159 |
| 0.4–0.5 | 0.405 | 0.467 | 6,159 |
| 0.5–0.6 | 0.548 | 0.571 | 6,159 |
| 0.6–0.7 | 0.637 | 0.640 | 6,159 |
| 0.7–0.8 | 0.741 | 0.725 | 6,159 |
| 0.8–0.9 | 0.861 | 0.840 | 6,159 |
| 0.9–1.0 | 0.974 | 0.968 | 43,113 |

Reliability on the held-out half, decay to baseline:

| Predicted bin | Mean predicted | Actual | n |
|---|---|---|---|
| 0.3–0.4 | 0.369 | 0.390 | 6,159 |
| 0.4–0.5 | 0.426 | 0.467 | 6,159 |
| 0.5–0.6 | 0.527 | 0.571 | 6,159 |
| 0.6–0.7 | 0.601 | 0.640 | 6,159 |
| 0.7–0.8 | 0.701 | 0.725 | 6,159 |
| 0.8–0.9 | 0.855 | 0.862 | 12,318 |
| 0.9–1.0 | 0.981 | 0.982 | 36,954 |

Data: 1,000 crates listed; 30 had no stable release in the snapshot period and were left out; 970 used; 891,514 observations; 2015-01-01–2024-10-01. 0 of 1,000 crate histories skipped.

Caveats: the sample is today's 1,000 most-downloaded crates, so crates that were popular earlier and later died are missing. This survivorship bias likely pushes estimated dormant half-lives up: the sample omits crates that stopped being maintained and may have had shorter half-lives. Versions are observed as they are now; deleted versions cannot be recovered. Today's yank status is applied to every snapshot. If a later release was yanked after an old snapshot, that snapshot can report an older "latest" version than was latest at the time. Crates.io histories may also be affected by crate transfers or other registry corrections.

Fetch date: crate data files fetched 2026-12-03–2026-12-04. Data end: latest release creation timestamp in the cache is 2026-12-03. The last snapshot is 2024-10-01, about two years before that data end.
