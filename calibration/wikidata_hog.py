"""How fast does "the head of government of country X is Y" go stale?

Ground truth: Wikidata P6 statements on sovereign states (Q3624078), with
P580 start and P582 end qualifiers. At each snapshot, Y is the person on the
unique statement covering that date; the fact is still correct at a later
date if that same statement still covers it.

Snapshots are 1 January and 1 July, 1990 through two years before the newest
start date in the data. Lags match wikidata_ceo.py: quarterly through ten years.
Later dates with zero or multiple covering statements are scored as not still
correct, while a zero- or multiple-covering baseline snapshot is excluded.
This asymmetric coverage rule can bias the measured decay.

States: new (tenure under one year), settled (one to five years), long (over
five years). Snapshots with no statement or multiple covering statements are
excluded. Undated or malformed statements are excluded; an open-ended tenure
is bounded by the next recorded start, as in wikidata_ceo.py. Wikidata's
coverage and date quality limit the result; this is not a census of governments.
Each country-snapshot contributes up to 41 lag observations, which are
correlated; the effective sample is far smaller than the observation count.
No confidence interval is given.

Usage: python3 wikidata_hog.py
"""

import json
import os
import urllib.parse
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import fidcal

QUERY = 'SELECT ?country ?countryLabel ?hog ?hogLabel ?start ?end WHERE { ?country wdt:P31 wd:Q3624078; p:P6 ?st. ?st ps:P6 ?hog. OPTIONAL{?st pq:P580 ?start} OPTIONAL{?st pq:P582 ?end} SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'
URL = "https://query.wikidata.org/sparql"
LAGS = [round(q * fidcal.YEAR / 4) for q in range(0, 41)]
NEW = fidcal.YEAR
SETTLED = 5 * fidcal.YEAR


def parse_time(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def fetch(cache_dir):
    path = os.path.join(cache_dir, "wikidata", "heads_of_government.json")
    url = URL + "?" + urllib.parse.urlencode({"format": "json", "query": QUERY})
    fidcal.download(url, path)
    with open(path) as f:
        return json.load(f)["results"]["bindings"]


def tenures(rows):
    """Per country, cleaned (head, start, end_or_None) statements."""
    by_country = defaultdict(dict)
    for row in rows:
        start = parse_time(row.get("start", {}).get("value"))
        if start is None:
            continue
        end = parse_time(row.get("end", {}).get("value")) if "end" in row else None
        if end is not None and end <= start:
            continue
        country = row["country"]["value"]
        head = row["hog"]["value"]
        key = (head, start)
        previous = by_country[country].get(key)
        if previous is None or (
            end is not None and (previous[0] is None or end < previous[0])
        ):
            by_country[country][key] = (end,)

    out = {}
    for country, statements in by_country.items():
        spans = sorted(
            ((head, start, value[0]) for (head, start), value in statements.items()),
            key=lambda span: span[1],
        )
        cleaned = []
        for i, (head, start, end) in enumerate(spans):
            if end is None:
                successors = [later for _, later, _ in spans[i + 1 :] if later > start]
                end = min(successors) if successors else None
            cleaned.append((head, start, end))
        out[country] = cleaned
    return out


def snapshots(tenure_data):
    latest_start = max(start for spans in tenure_data.values() for _, start, _ in spans)
    last_year = latest_start.year - 2
    return [
        datetime(year, month, 1, tzinfo=timezone.utc)
        for year in range(1990, last_year + 1)
        for month in (1, 7)
    ]


def state(age):
    if age < NEW:
        return "new"
    if age <= SETTLED:
        return "settled"
    return "long"


def observations(tenure_data, snapshot_dates=None):
    """Observations grouped by state and all; ambiguous/empty snapshots count as skipped."""
    snapshot_dates = snapshot_dates or snapshots(tenure_data)
    out = {"all": [], "new": [], "settled": [], "long": []}
    skipped_countries = set()
    for country, spans in tenure_data.items():
        for snapshot in snapshot_dates:
            covering = [
                (head, start, end)
                for head, start, end in spans
                if start <= snapshot and (end is None or end > snapshot)
            ]
            if len(covering) != 1:
                skipped_countries.add(country)
                continue
            head, start, _ = covering[0]
            category = state((snapshot - start).total_seconds())
            for lag in LAGS:
                at = snapshot + timedelta(seconds=lag)
                later = [
                    name
                    for name, later_start, later_end in spans
                    if later_start <= at and (later_end is None or later_end > at)
                ]
                correct = later == [head]
                observation = (country, lag, correct, snapshot.timestamp())
                out["all"].append(observation)
                out[category].append(observation)
    return out, skipped_countries


def main():
    rows = fetch(fidcal.default_cache_dir())
    fidcal.log(f"{len(rows):,} head-of-government statements from Wikidata")
    tenure_data = tenures(rows)
    obs, skipped = observations(tenure_data)
    fidcal.log(
        f"{len(tenure_data):,} countries; {len(skipped):,} excluded for at least one snapshot"
    )
    labels = {
        "all": "all snapshots",
        "new": "tenure under one year",
        "settled": "tenure one to five years",
        "long": "tenure over five years",
    }
    truth = "the same Y is the unique head of government at the later date"
    results = [
        fidcal.analyze(
            f"Wikidata heads of government — {labels[group]}",
            "the head of government of country X is Y",
            obs[group],
            LAGS,
            truth=truth,
        )
        for group in ("all", "new", "settled", "long")
    ]
    fidcal.write_results(results, "wikidata_hog")


if __name__ == "__main__":
    main()
