"""How fast does "1 EUR = R units of currency X" go stale?

Ground truth: the ECB euro foreign exchange reference-rate history, daily
from 1999-01-04. "Still correct" means the rate on the last published day
at or before the snapshot plus lag is within the stated relative tolerance
of the snapshot rate.

States, computed using only the 365 days before each snapshot:
  pegged    daily rate changes were below 0.05% on at least 95% of days
  floating  all other currencies

Caveats: the ECB reference rate is not a transaction price; business-day
snapshots omit weekends and holidays; tolerance thresholds are choices (see
calibration/README.md); and threshold-specific fits are independent.

Usage: python3 ecb_fx.py
"""

import csv
import io
import os
import zipfile
from bisect import bisect_right
from datetime import date, datetime, timedelta, timezone

import fidcal

ECB_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
ECB_PATH = "ecb/eurofxref-hist.zip"
START = date(2000, 1, 3)
LAG_DAYS = (0, 1, 2, 3, 5, 7, 14, 30, 61, 91, 182, 365, 730)
LAGS = [round(days * fidcal.DAY) for days in LAG_DAYS]
TOLERANCES = (0.001, 0.005, 0.02)
MIN_HISTORY_DAYS = 5 * 365
STATE_WINDOW_DAYS = 365
MAX_SKIPPED_FRACTION = 0.05


def fetch(cache_dir):
    """Download the ECB archive into the shared calibration cache."""
    path = os.path.join(cache_dir, ECB_PATH)
    fidcal.download(ECB_URL, path, pause=0)
    return path


def read_rates(path):
    """Return currency histories as sorted (date, rate) lists."""
    rates = {}
    with zipfile.ZipFile(path) as archive:
        with archive.open("eurofxref-hist.csv") as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            for row in csv.DictReader(text):
                day = date.fromisoformat(row["Date"])
                for currency, value in row.items():
                    if currency == "Date" or not value or value == "N/A":
                        continue
                    try:
                        rate = float(value)
                    except ValueError:
                        continue
                    if rate > 0:
                        rates.setdefault(currency, []).append((day, rate))
    return {
        currency: sorted(history)
        for currency, history in rates.items()
        if len(history) >= 2
    }


def is_pegged(history, snapshot):
    """Classify from changes whose later observation is before the snapshot."""
    lower = snapshot - timedelta(days=STATE_WINDOW_DAYS)
    start = bisect_right(history, (lower, float("inf")))
    end = bisect_right(history, (snapshot, float("inf")))
    changes = [
        abs(history[i][1] / history[i - 1][1] - 1)
        for i in range(max(start, 1), end)
        if history[i - 1][0] >= lower
    ]
    return (
        bool(changes)
        and sum(change < 0.0005 for change in changes) / len(changes) >= 0.95
    )


def observations(histories, skipped=0):
    """Build threshold and state observation sets, including snapshot time."""
    last_day = max(day for history in histories.values() for day, _ in history)
    end = last_day - timedelta(days=730)
    snapshots = []
    current = START
    while current <= end:
        if current.weekday() < 5:
            snapshots.append(current)
        current += timedelta(days=1)
    state_by_currency = {}
    for currency, history in histories.items():
        days = [item[0] for item in history]
        state_by_currency[currency] = [
            is_pegged(history, snapshot) if bisect_right(days, snapshot) > 1 else False
            for snapshot in snapshots
        ]

    def group(tolerance, wanted_state):
        for currency, history in histories.items():
            days = [item[0] for item in history]
            for snapshot_index, snapshot in enumerate(snapshots):
                if snapshot > days[-1]:
                    continue
                i = bisect_right(days, snapshot) - 1
                if i < 1:
                    continue
                recorded_rate = history[i][1]
                state = (
                    "pegged"
                    if state_by_currency[currency][snapshot_index]
                    else "floating"
                )
                if state != wanted_state:
                    continue
                at = datetime.combine(snapshot, datetime.min.time(), timezone.utc)
                for lag, lag_days in zip(LAGS, LAG_DAYS):
                    target = snapshot + timedelta(days=lag_days)
                    if target > days[-1]:
                        continue
                    j = bisect_right(days, target) - 1
                    if j < i:
                        continue
                    actual = history[j][1]
                    yield (
                        currency,
                        lag,
                        abs(actual / recorded_rate - 1) <= tolerance,
                        at.timestamp(),
                    )

    out = {
        f"{tolerance:.3f}_{state}": group(tolerance, state)
        for tolerance in TOLERANCES
        for state in ("pegged", "floating")
    }
    out["_metadata"] = {
        "currencies": len(histories),
        "snapshots": len(snapshots),
        "first_snapshot": START.isoformat(),
        "last_snapshot": end.isoformat(),
        "last_rate_date": last_day.isoformat(),
        "skipped": skipped,
        "pegged_currencies": sorted(
            currency for currency, states in state_by_currency.items() if any(states)
        ),
    }
    return out


def main():
    cache_path = fetch(fidcal.default_cache_dir())
    try:
        histories = read_rates(cache_path)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, csv.Error) as exc:
        raise SystemExit(f"ECB entity list/archive is unreadable: {exc}") from exc
    if not histories:
        raise SystemExit(f"ECB entity list/archive has no readable rates: {cache_path}")

    eligible = {
        currency: history
        for currency, history in histories.items()
        if (history[-1][0] - history[0][0]).days >= MIN_HISTORY_DAYS
    }
    skipped = len(histories) - len(eligible)
    if skipped / len(histories) > MAX_SKIPPED_FRACTION:
        raise SystemExit(
            f"Blocked: {skipped}/{len(histories)} currencies lack five years of data"
        )
    obs = observations(eligible, skipped)
    metadata = obs.pop("_metadata")
    fidcal.log(
        f"{metadata['currencies']} eligible currencies; {skipped} skipped; "
        f"{metadata['snapshots']} business-day snapshots "
        f"({metadata['first_snapshot']} to {metadata['last_snapshot']}); "
        f"rates through {metadata['last_rate_date']}"
    )
    results = []
    for tolerance in TOLERANCES:
        for state in ("pegged", "floating"):
            results.append(
                fidcal.analyze(
                    f"ECB EUR exchange rate ±{tolerance:.1%} — {state}",
                    "1 EUR = R units of currency X",
                    obs[f"{tolerance:.3f}_{state}"],
                    LAGS,
                    truth=(
                        "the ECB rate on the last published day at or before "
                        "snapshot + lag differs from the snapshot rate by no "
                        f"more than {tolerance:.1%}"
                    ),
                    time_cutoff=datetime(2013, 1, 1, tzinfo=timezone.utc).timestamp(),
                )
            )
    extra = (
        f"\n## Data and states\n\n"
        f"- {metadata['currencies']} currencies with at least five years of data; "
        f"{metadata['skipped']} excluded for shorter histories.\n"
        f"- Business-day snapshots: {metadata['first_snapshot']} to "
        f"{metadata['last_snapshot']}; ECB rates through {metadata['last_rate_date']}.\n"
        f"- Currencies classified as pegged at one or more snapshots: "
        f"{', '.join(metadata['pegged_currencies']) or 'none'}.\n"
    )
    fidcal.write_results(results, "ecb_fx", extra)
    print(
        f"Data: {metadata['currencies']} eligible currencies, {skipped} skipped; "
        f"snapshots {metadata['first_snapshot']}–{metadata['last_snapshot']}; "
        f"rates through {metadata['last_rate_date']}."
    )


if __name__ == "__main__":
    main()
