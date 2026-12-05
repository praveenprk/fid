"""Tests for wikidata_hog.py: tenure cleanup, states and observations. No network.

python3 -m unittest test_wikidata_hog (from calibration/)
"""

import unittest
from datetime import datetime, timedelta, timezone

import fidcal
import wikidata_hog as wh

BASE = datetime(2000, 1, 1, tzinfo=timezone.utc)


def row(country, head, start, end=None):
    result = {
        "country": {"value": country},
        "hog": {"value": head},
        "start": {"value": (BASE + timedelta(days=start)).isoformat()},
    }
    if end is not None:
        result["end"] = {"value": (BASE + timedelta(days=end)).isoformat()}
    return result


class Tenures(unittest.TestCase):
    def test_open_end_uses_successor_and_duplicate_keeps_earliest_end(self):
        spans = wh.tenures(
            [
                row("country", "first", 0),
                row("country", "second", 100, 300),
                row("country", "second", 100, 250),
            ]
        )
        self.assertEqual(spans["country"][0][2], BASE + timedelta(days=100))
        self.assertEqual(spans["country"][1][2], BASE + timedelta(days=250))

    def test_invalid_dates_are_excluded(self):
        invalid = row("country", "head", 0)
        invalid["start"]["value"] = "bad"
        self.assertEqual(wh.tenures([invalid]), {})

    def test_states(self):
        self.assertEqual(wh.state(fidcal.YEAR / 2), "new")
        self.assertEqual(wh.state(fidcal.YEAR), "settled")
        self.assertEqual(wh.state(5 * fidcal.YEAR), "settled")
        self.assertEqual(wh.state(5 * fidcal.YEAR + 1), "long")

    def test_observations_unique_coverage_and_state(self):
        data = wh.tenures([row("country", "first", -600), row("country", "second", 0)])
        dates = [BASE + timedelta(days=30), BASE + timedelta(days=400)]
        result, skipped = wh.observations(
            data, dates, as_of=dates[-1] + timedelta(seconds=wh.LAGS[-1])
        )
        self.assertEqual(len(result["all"]), 2 * len(wh.LAGS))
        self.assertEqual(len(result["new"]), len(wh.LAGS))
        self.assertEqual(len(result["settled"]), len(wh.LAGS))
        self.assertEqual(skipped, set())
        lag_zero = [correct for _, lag, correct, _ in result["all"] if lag == 0]
        self.assertEqual(lag_zero, [True, True])

    def test_no_statement_snapshot_is_skipped(self):
        result, skipped = wh.observations(
            {"country": [("head", BASE, BASE + timedelta(days=1))]},
            [BASE + timedelta(days=2)],
        )
        self.assertEqual(result["all"], [])
        self.assertEqual(skipped, {"country"})

    def test_open_ended_head_is_not_scored_after_as_of(self):
        data = {"country": [("head", BASE, None)]}
        result, skipped = wh.observations(data, [BASE], as_of=BASE + timedelta(days=1))
        self.assertEqual(skipped, set())
        self.assertEqual(len(result["all"]), 1)
        self.assertTrue(result["all"][0][2])


if __name__ == "__main__":
    unittest.main()
