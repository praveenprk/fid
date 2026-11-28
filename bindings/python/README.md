# fid for Python

How much a stored fact can still be trusted, from Python. The scoring,
envelopes, registries and calibration all run in fid's Rust library; this
package gives them a Python shape.

```
fidelity = baseline + (source × ∏(1 − noise) − baseline) × 0.5^(age / half_life)
```

See the [fid repository](https://github.com/praveenprk/fid) for the model
and the [results](https://praveenprk.github.io/fid/) it was calibrated on.

## Install

```bash
pip install fidmeter          # then: import fid
```

## Build from source

```bash
pip install maturin
cd bindings/python
maturin develop --release     # into the active virtualenv
python -m unittest discover -s tests
```

## Use

```python
import fid
from datetime import timedelta

# Score and gate
artifact = fid.stamp(
    {"ceo": "Ada"}, source="registry", source_class="database", half_life="5.8y"
)
fid.check(artifact, floor=0.7).status  # Status.SIGNAL (== 0, the CLI exit code)
fid.expires_at(artifact, floor=0.7)  # datetime when it falls below the floor

# Pipelines: stamping a stamped artifact appends a transform step
step = fid.stamp(artifact, source="summarize.py", noise=0.15)
print(fid.chain(step))

# Measured values from registries
half_life, baseline = fid.half_life("half-lives.yaml", "vessel_position", "underway")
noise = fid.noise("noise-model.yaml", "flight_leg", "previous_leg_late")

# The formula on its own
fid.fidelity(0.97, timedelta(hours=1), "2.9h", baseline=0.73)
fid.time_to_floor(0.97, "7d", 0.70, baseline=0.2)  # timedelta, or None if never

# Calibrate from facts you re-checked: (entity, age, still correct?, [state])
cal = fid.calibrate(rows, "policy_claim")
open("half-lives.yaml", "w").write(cal.yaml)
print(cal.report)
```

### Existing records

```python
import sqlite3
from datetime import datetime, timezone

import fid


def as_utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


db = sqlite3.connect("facts.db")
db.row_factory = sqlite3.Row
evaluated_at = as_utc("2026-11-28T12:00:00Z")
for row in db.execute("SELECT entity, value, source, measured_at FROM facts"):
    artifact = fid.stamp(
        {"entity": row["entity"], "value": row["value"]},
        source=row["source"],
        source_class="database",
        half_life="5.8y",
        now=as_utc(row["measured_at"]),
    )
    print(fid.check(artifact, 0.7, now=evaluated_at).status)
```

For a root stamp, `now` is when the fact was measured; for `check`, it is when you evaluate it.
`check` uses the current time when `now` is omitted.

| Function | Returns |
|---|---|
| `stamp(content, *, source, source_class, noise, half_life, baseline, type, state, condition, upstream, now)` | stamped dict `{"fid": …, "content": …}` |
| `check(stamped, floor, *, now)` | `Assessment` with `status` (`Status.SIGNAL / NOISE / UNKNOWN`), `fidelity`, `age`, … |
| `expires_at(stamped, floor)` | `datetime`, or `None` if it never falls below; `IndeterminateError` for an unknown source |
| `chain(stamped, floor, *, now)` | the `fid chain` report |
| `fidelity(source, age, half_life, *, noise, baseline)` | float |
| `time_to_floor(fidelity, half_life, floor, *, baseline)` | `timedelta`, or `None` for never |
| `half_life(path, type, state)` / `noise(path, transform, condition)` | registry lookups |
| `registry(path, type, state)` | `{half_life, baseline, source_fidelity}`, ready for `stamp(**…)` |
| `calibrate(rows, type, max_spread=2.5)` | `Calibration` with `yaml`, `report`, `fits`. `fits` is a list with one dict per state; keys include `state`, `observations`, `entities`, `half_life_seconds` (float, or `None` when infinite), `half_life` (string like `"30.0d"`), `baseline` (0 when `uses_baseline` is false), `uses_baseline`, `correct_when_fresh`, `half_life_range_seconds` (`[lo, hi]`) and `baseline_range` (`[lo, hi]`) |

```python
print(cal.fits[0]["state"])
print(cal.fits[0]["half_life_seconds"])
print(cal.fits[0]["baseline"])
```

Durations are strings (`"30d"`, `"6h"`), seconds, or `timedelta`. Times
must be timezone-aware. Errors raise `ValueError`.
