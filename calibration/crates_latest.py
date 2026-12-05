"""How fast does "the latest version of crate X is Y" go stale?

Ground truth: the crates.io API, which lists every version of a crate with
its creation time and yanked status. The crates are the 1,000 most
downloaded, from ten pages of crates.io's download-sorted crate list.

"Latest" means the highest semantic version with no prerelease part,
created so far and not yanked. We take monthly snapshots, 1 Jan 2015 to
1 Oct 2024, and ask whether that version is still latest 1 day, 1 week, …
2 years later. Snapshots stop two years before the data ends.

States:
  just_released  latest version came out in the 30 days before the snapshot
  quiet          latest version is 30 days to 1 year old
  dormant        no new latest version for over a year

Caveats: the sample is today's 1,000 most-downloaded crates, so crates
that were popular earlier and later died are missing. This survivorship
bias likely pushes estimated dormant half-lives up: the sample omits
crates that stopped being maintained and may have had shorter half-lives.
Versions are observed as they are now; deleted versions cannot be
recovered. Today's yank status is applied to every snapshot. If a later
release was yanked after an old snapshot, that snapshot can report an older
"latest" version than was latest at the time. Crates.io histories may also
be affected by crate transfers or other registry corrections.

Usage: python3 crates_latest.py
"""

import json
import os
import re
from datetime import datetime, timedelta, timezone

import fidcal

TOP_URL = "https://crates.io/api/v1/crates?sort=downloads&per_page=100&page={page}"
CRATE_URL = "https://crates.io/api/v1/crates/{name}/versions"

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
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$"
)


def version_key(version):
    """Sort a stable SemVer, or return None for prerelease/invalid versions."""
    match = SEMVER.fullmatch(version.strip())
    if not match or match.group(4):
        return None
    return tuple(int(part) for part in match.groups()[:3])


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def releases(data):
    """[(created time, version key, version)] for stable, unyanked releases."""
    out = []
    for version in data.get("versions", []):
        key = version_key(version["num"])
        if key is not None and not version.get("yanked", False):
            out.append((parse_time(version["created_at"]), key, version["num"]))
    return sorted(out)


def timeline(rels):
    """When the highest stable version changed: [(time, version)]."""
    out, best = [], None
    for at, key, version in rels:
        if best is None or key > best:
            best = key
            out.append((at, version))
    return out


def latest_at(changes, at):
    """(version, since) latest at `at`, or None before the first release."""
    current = None
    for changed, version in changes:
        if changed > at:
            break
        current = (version, changed)
    return current


def state(age):
    if age <= JUST_RELEASED:
        return "just_released"
    return "dormant" if age > DORMANT else "quiet"


def observations(crates, with_recorded_at=False):
    """Per snapshot and lag, split by state; optionally include snapshot time."""
    out = {"all": [], "just_released": [], "quiet": [], "dormant": []}
    for name, changes in crates.items():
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


def fetch(cache_dir):
    """Return {crate: timeline}, skipped per-crate histories, and list size."""
    names = []
    for page in range(1, 11):
        path = os.path.join(cache_dir, "crates", f"_top_{page}.json")
        fidcal.download(TOP_URL.format(page=page), path, pause=1.0)
        with open(path) as source:
            names.extend(crate["id"] for crate in json.load(source)["crates"])
    names = list(dict.fromkeys(names))
    crates, skipped = {}, 0
    for i, name in enumerate(names):
        path = os.path.join(cache_dir, "crates", name + ".json")
        try:
            fidcal.download(CRATE_URL.format(name=name), path, pause=1.0)
            with open(path) as source:
                changes = timeline(releases(json.load(source)))
        except Exception as error:
            fidcal.log(f"  {name}: {error}")
            skipped += 1
            continue
        if changes:
            crates[name] = changes
        if (i + 1) % 100 == 0:
            fidcal.log(f"  {i + 1}/{len(names)} crates")
    return crates, skipped, len(names)


def main():
    crates, skipped, listed = fetch(fidcal.default_cache_dir())
    if listed and skipped / listed > 0.05:
        raise RuntimeError(f"{skipped}/{listed} crate histories missing (over 5%)")
    fidcal.log(
        f"{len(crates):,} crates with stable releases; {skipped} histories skipped"
    )
    obs = observations(crates, with_recorded_at=True)
    labels = {
        "all": "all snapshots",
        "just_released": "latest released in the 30 days before",
        "quiet": "latest is 30 days to 1 year old",
        "dormant": "no new latest version for over a year",
    }
    truth = "Y is still the highest stable, unyanked version on crates.io"
    results = [
        fidcal.analyze(
            f"crates.io latest version — {labels[group]}",
            "the latest version of crate X is Y",
            obs[group],
            LAGS,
            truth=truth,
            time_cutoff=TIME_CUTOFF,
        )
        for group in ("all", "just_released", "quiet", "dormant")
    ]
    used = {observation[0] for observation in obs["all"]}
    no_stable_in_period = listed - skipped - len(used)
    extra = (
        f"\nData: {listed:,} crates listed; {no_stable_in_period:,} had no "
        f"stable release in the snapshot period and were left out; "
        f"{len(used):,} used; "
        f"{len(obs['all']):,} observations; "
        f"{SNAPSHOTS[0].date()}–{SNAPSHOTS[-1].date()}. "
        f"{skipped} of {listed} crate histories skipped.\n"
    )
    fidcal.write_results(results, "crates_latest", extra)


if __name__ == "__main__":
    main()
