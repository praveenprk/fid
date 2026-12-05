"""How fast does "the latest version of npm package X is Y" go stale?

Ground truth: the npm registry packument's `time` map and `versions` map.
Packages are the first 1,000 names in the published ranking npm-high-impact
1.13.0 (`https://cdn.jsdelivr.net/npm/npm-high-impact@1.13.0/lib/top.js`),
parsed from its ES-module export without executing JavaScript.

"Latest" means the highest semver release without a prerelease part,
published so far, present in `versions`, and not deprecated. Deprecation
status is today's status, applied to historical releases. Ground truth is
the highest stable version, not necessarily the latest dist-tag that npm
installs; this definition difference may partly explain the gap from PyPI.
We take the same monthly snapshots, lags and states as pypi_latest.py.
Still correct means that Y remains that package's latest version at the
later snapshot.

States:
  just_released  latest version came out in the 30 days before the snapshot
  quiet          latest version is 30 days to 1 year old
  dormant        no new latest version for over a year

Caveats: registry metadata is a current view and may omit unpublished
versions. The popularity ranking is npm-high-impact 1.13.0, not a ranking
from npm's registry search endpoint.

Usage: python3 npm_latest.py [--packages 1000]
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta, timezone

import fidcal

TOP_URL = "https://cdn.jsdelivr.net/npm/npm-high-impact@1.13.0/lib/top.js"
NPM_URL = "https://registry.npmjs.org/{name}"

SNAPSHOTS = [
    datetime(y, m, 1, tzinfo=timezone.utc)
    for y in range(2015, 2025)
    for m in range(1, 13)
    if (y, m) <= (2024, 10)
]
LAGS = [
    round(d * fidcal.DAY) for d in (0, 1, 3, 7, 14, 30, 61, 91, 182, 274, 365, 548, 730)
]
JUST_RELEASED, DORMANT = 30 * fidcal.DAY, fidcal.YEAR
TIME_CUTOFF = datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp()
TOP_NAME = re.compile(r"""['"]([^'"]+)['"]""")
SEMVER = re.compile(
    r"^[v=]?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([^+]+))?(?:\+.+)?$"
)


def version_key(version):
    """Sort a stable SemVer release, or return None for prereleases/non-SemVer."""
    match = SEMVER.fullmatch(version)
    if not match or match.group(4) is not None:
        return None
    return tuple(int(part) for part in match.group(1, 2, 3))


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def releases(data):
    """[(publish time, semver key, version)] for live stable releases."""
    times = data.get("time", {})
    versions = data.get("versions", {})
    out = []
    for version, published in times.items():
        if version in ("created", "modified") or version not in versions:
            continue
        key = version_key(version)
        if key is None or versions[version].get("deprecated"):
            continue
        out.append((parse_time(published), key, version))
    return sorted(out)


def timeline(rels):
    """When the latest version changed: [(time, version)]."""
    out, best = [], None
    for at, key, version in rels:
        if best is None or key > best:
            best = key
            out.append((at, version))
    return out


def latest_at(changes, at):
    """(version, since) that the registry would select at `at`, or None."""
    current = None
    for changed, version in changes:
        if changed > at:
            break
        current = (version, changed)
    return current


def parse_ranking(source, start, n):
    """Read the quoted names in the published ranking's ES-module export."""
    names = TOP_NAME.findall(source)[start : start + n]
    if len(names) < min(n, 1000 - start):
        raise ValueError(f"ranking contains only {len(names)} quoted package names")
    return names


def state(age):
    if age <= JUST_RELEASED:
        return "just_released"
    return "dormant" if age > DORMANT else "quiet"


def observations(packages, with_recorded_at=False):
    """Per snapshot and lag, split by state; optionally include snapshot time."""
    out = {"all": [], "just_released": [], "quiet": [], "dormant": []}
    for name, changes in packages.items():
        for snapshot in SNAPSHOTS:
            now = latest_at(changes, snapshot)
            if now is None:
                continue
            version, since = now
            group = state((snapshot - since).total_seconds())
            for lag in LAGS:
                later = latest_at(changes, snapshot + timedelta(seconds=lag))
                obs = (name, lag, later[0] == version)
                if with_recorded_at:
                    obs += (snapshot.timestamp(),)
                out["all"].append(obs)
                out[group].append(obs)
    return out


def fetch(cache_dir, n, start=0):
    """Fetch top package packuments and return timelines and failed count."""
    top_path = os.path.join(cache_dir, "npm", "_top.js")
    fidcal.download(TOP_URL, top_path, pause=0)
    with open(top_path) as f:
        names = parse_ranking(f.read(), start, n)
    packages, skipped = {}, 0
    for i, name in enumerate(names):
        encoded = name.replace("/", "%2f")
        path = os.path.join(cache_dir, "npm", name.replace("/", "__") + ".json")
        try:
            fidcal.download(NPM_URL.format(name=encoded), path, pause=0.05, attempts=3)
            with open(path) as f:
                changes = timeline(releases(json.load(f)))
        except Exception as e:
            fidcal.log(f"  {name}: {e}")
            skipped += 1
            continue
        if changes:
            packages[name] = changes
        if (i + 1) % 100 == 0:
            fidcal.log(f"  {i + 1}/{len(names)} packages")
    if names and skipped / len(names) > 0.05:
        raise RuntimeError(f"{skipped}/{len(names)} package packuments missing (>5%)")
    return packages, skipped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--packages", type=int, default=1000, help="how many ranked packages"
    )
    args = ap.parse_args(argv)
    packages, skipped = fetch(fidcal.default_cache_dir(), args.packages)
    fidcal.log(
        f"{len(packages):,} packages with stable releases ({skipped} could not be fetched)"
    )
    obs = observations(packages, with_recorded_at=True)
    labels = {
        "all": "all snapshots",
        "just_released": "latest released in the 30 days before",
        "quiet": "latest is 30 days to 1 year old",
        "dormant": "no new latest version for over a year",
    }
    truth = (
        "Y is still the highest stable version, using today's deprecation status; "
        "this may differ from the latest dist-tag npm installs"
    )
    results = [
        fidcal.analyze(
            f"npm latest version — {labels[group]}",
            "the latest version of package X is Y",
            obs[group],
            LAGS,
            truth=truth,
            time_cutoff=TIME_CUTOFF,
        )
        for group in ("all", "just_released", "quiet", "dormant")
    ]
    fidcal.write_results(
        results,
        "npm_latest",
        f"\nSkipped {skipped} package entities during fetch. "
        f"{1000 - len(packages) - skipped} of 1,000 names had no stable release "
        f"({len(packages)} used).\n",
    )


if __name__ == "__main__":
    main()
