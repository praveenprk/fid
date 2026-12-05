"""Tests for npm_latest.py: SemVer rules and latest-version timeline. No network."""

import unittest
from datetime import datetime, timedelta, timezone

import fidcal
import npm_latest as nl


def at(day):
    return (
        (datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=day))
        .isoformat()
        .replace("+00:00", "Z")
    )


class Versions(unittest.TestCase):
    def test_stable_semver_only(self):
        for version in ("1.2.3", "v2.0.0", "1.2.3+build.4"):
            self.assertIsNotNone(nl.version_key(version), version)
        for version in ("1.2", "1.2.3-beta.1", "01.2.3", "latest"):
            self.assertIsNone(nl.version_key(version), version)

    def test_semver_ordering(self):
        self.assertLess(nl.version_key("1.9.4"), nl.version_key("1.10.0"))
        self.assertLess(nl.version_key("1.9.99"), nl.version_key("1.10.0"))


class Ranking(unittest.TestCase):
    def test_parse_ranking_slices_quoted_names(self):
        source = 'export default ["@scope/one", "two", \'three\'];'
        self.assertEqual(nl.parse_ranking(source, 1, 2), ["two", "three"])

    def test_parse_ranking_rejects_short_input(self):
        with self.assertRaisesRegex(ValueError, "only 1 quoted package names"):
            nl.parse_ranking('["one"]', 0, 3)


class Timeline(unittest.TestCase):
    def setUp(self):
        data = {
            "time": {
                "created": at(-2),
                "1.0.0": at(0),
                "2.0.0-beta.1": at(5),
                "2.0.0": at(10),
                "1.9.9": at(20),
                "2.1.0": at(30),
                "2.2.0": at(40),
                "3.0.0": at(50),
            },
            "versions": {
                "1.0.0": {},
                "2.0.0-beta.1": {},
                "2.0.0": {},
                "1.9.9": {},
                "2.1.0": {"deprecated": "use 2.2"},
                "2.2.0": {},
                # 3.0.0 is absent: unpublished, so ignored.
            },
        }
        self.changes = nl.timeline(nl.releases(data))

    def test_changes_and_latest_at(self):
        self.assertEqual(
            [version for _, version in self.changes], ["1.0.0", "2.0.0", "2.2.0"]
        )

        def day(value):
            return datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(days=value)

        self.assertIsNone(nl.latest_at(self.changes, day(-1)))
        self.assertEqual(nl.latest_at(self.changes, day(25))[0], "2.0.0")
        self.assertEqual(nl.latest_at(self.changes, day(41))[0], "2.2.0")

    def test_state_and_observations(self):
        self.assertEqual(nl.state(fidcal.DAY), "just_released")
        self.assertEqual(nl.state(100 * fidcal.DAY), "quiet")
        self.assertEqual(nl.state(2 * fidcal.YEAR), "dormant")
        old = datetime(2014, 6, 1, tzinfo=timezone.utc)
        obs = nl.observations({"stable": [(old, "1.0.0")]})
        self.assertEqual(len(obs["all"]), len(nl.SNAPSHOTS) * len(nl.LAGS))
        self.assertTrue(all(correct for _, _, correct in obs["all"]))


class Scoring(unittest.TestCase):
    def test_held_out_brier_scores_inline_fixture(self):
        observations = [
            (entity, lag, correct)
            for entity, outcomes in (
                ("train-a", (True, True)),
                ("train-b", (True, False)),
                ("test-a", (True, False)),
                ("test-b", (False, False)),
            )
            for lag, correct in zip((0, 10), outcomes)
        ]
        train_entities = {
            entity for entity, _, _ in observations if fidcal.split_train(entity)
        }
        test_entities = {
            entity for entity, _, _ in observations if not fidcal.split_train(entity)
        }
        self.assertTrue(train_entities)
        self.assertTrue(test_entities)

        tally = fidcal.as_tally(observations)
        test_rows = [
            correct
            for entity, _, correct in observations
            if not fidcal.split_train(entity)
        ]
        expected = sum((0.5 - correct) ** 2 for correct in test_rows) / len(test_rows)
        self.assertEqual(fidcal.brier(lambda _lag: 0.5, tally, half=False), expected)


if __name__ == "__main__":
    unittest.main()
