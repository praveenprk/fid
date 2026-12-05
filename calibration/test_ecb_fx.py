"""Tests for ecb_fx.py: rates, state classification and observations. No network.

python3 -m unittest test_ecb_fx (from calibration/)
"""

import tempfile
import unittest
import zipfile
from datetime import date, datetime, timedelta, timezone

import ecb_fx
import fidcal


class ECBData(unittest.TestCase):
    def test_read_rates_from_zip(self):
        with tempfile.NamedTemporaryFile(suffix=".zip") as file:
            with zipfile.ZipFile(file, "w") as archive:
                archive.writestr(
                    "eurofxref-hist.csv",
                    "Date,USD,JPY\n2024-01-03,1.1,N/A\n2024-01-02,1.0,160\n",
                )
            rates = ecb_fx.read_rates(file.name)
        self.assertEqual(
            rates["USD"], [(date(2024, 1, 2), 1.0), (date(2024, 1, 3), 1.1)]
        )
        self.assertNotIn("JPY", rates)

    def test_state_uses_only_preceding_year(self):
        history = [
            (date(2023, 1, 1) + timedelta(days=i), 1.0 + i * 0.000001)
            for i in range(400)
        ]
        self.assertTrue(ecb_fx.is_pegged(history, date(2024, 2, 4)))
        moved = history + [
            (date(2024, 2, 5) + timedelta(days=i), 2.0 + i * 0.01) for i in range(30)
        ]
        self.assertTrue(ecb_fx.is_pegged(moved, date(2024, 2, 4)))
        self.assertFalse(ecb_fx.is_pegged(moved, date(2024, 3, 10)))

    def test_lag_uses_last_published_rate(self):
        history = {
            "X": [(date(2000, 1, 3) + timedelta(days=i), 1.0) for i in range(802)]
        }
        old_start, old_lags = ecb_fx.START, ecb_fx.LAGS
        try:
            ecb_fx.START = date(2000, 1, 3)
            ecb_fx.LAGS = [0, fidcal.DAY]
            result = ecb_fx.observations(history)
        finally:
            ecb_fx.START, ecb_fx.LAGS = old_start, old_lags
        observations = list(result["0.005_pegged"])
        self.assertTrue(observations)
        self.assertTrue(observations[0][2])

    def test_ended_series_has_no_late_observations(self):
        start = date(2000, 1, 3)
        ended = [(start + timedelta(days=i), 1.0 + i * 0.001) for i in range(20)]
        continuing = [(start + timedelta(days=i), 2.0 + i * 0.001) for i in range(900)]
        old_start, old_lags = ecb_fx.START, ecb_fx.LAGS
        try:
            ecb_fx.START = start
            ecb_fx.LAGS = [0]
            result = ecb_fx.observations({"ENDED": ended, "CONTINUING": continuing})
        finally:
            ecb_fx.START, ecb_fx.LAGS = old_start, old_lags

        recorded_at = [
            observation[3]
            for group in result.values()
            if group != result["_metadata"]
            for observation in group
            if observation[0] == "ENDED"
        ]
        self.assertTrue(recorded_at)
        self.assertLessEqual(
            max(recorded_at),
            datetime.combine(
                ended[-1][0], datetime.min.time(), timezone.utc
            ).timestamp(),
        )


if __name__ == "__main__":
    unittest.main()
