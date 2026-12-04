"""Tests for crates_latest.py: SemVer rules and latest-version timeline. No network.

python3 -m unittest test_crates_latest (from calibration/)
"""

import unittest
from datetime import datetime, timedelta, timezone

import crates_latest as cl
import fidcal


def version(day, yanked=False):
    at = datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=day)
    return {
        "num": "1.0.0",
        "created_at": at.isoformat().replace("+00:00", "Z"),
        "yanked": yanked,
    }


class Versions(unittest.TestCase):
    def test_stable_versions_only(self):
        for value in ("1.2.3", "0.0.1", "1.2.3+build.7"):
            self.assertIsNotNone(cl.version_key(value), value)
        for value in ("1.2", "01.2.3", "1.2.3-alpha.1", "latest"):
            self.assertIsNone(cl.version_key(value), value)

    def test_semver_ordering(self):
        self.assertLess(cl.version_key("1.9.9"), cl.version_key("1.10.0"))
        self.assertLess(cl.version_key("1.99.0"), cl.version_key("2.0.0"))


class Timeline(unittest.TestCase):
    def setUp(self):
        data = {
            "versions": [
                dict(version(0), num="1.0.0"),
                dict(version(5), num="2.0.0-rc.1"),
                dict(version(10), num="2.0.0"),
                dict(version(20), num="1.9.9"),
                dict(version(30, yanked=True), num="2.1.0"),
                dict(version(40), num="2.2.0"),
            ]
        }
        self.changes = cl.timeline(cl.releases(data))

    def test_changes_and_lookups(self):
        self.assertEqual([v for _, v in self.changes], ["1.0.0", "2.0.0", "2.2.0"])
        day = datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=25)
        self.assertEqual(cl.latest_at(self.changes, day)[0], "2.0.0")

    def test_states(self):
        self.assertEqual(cl.state(fidcal.DAY), "just_released")
        self.assertEqual(cl.state(100 * fidcal.DAY), "quiet")
        self.assertEqual(cl.state(2 * fidcal.YEAR), "dormant")

    def test_observations(self):
        old = datetime(2014, 6, 1, tzinfo=timezone.utc)
        obs = cl.observations({"stable": [(old, "1.0.0")]})
        self.assertEqual(len(obs["all"]), len(cl.SNAPSHOTS) * len(cl.LAGS))
        self.assertTrue(all(correct for _, _, correct in obs["all"]))
        self.assertTrue(all(correct for _, lag, correct in obs["all"] if lag == 0))


if __name__ == "__main__":
    unittest.main()
