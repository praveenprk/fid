"""Generate the fid conformance vectors from the written spec.

This is a second, independent implementation of the scoring rules in
conformance/README.md, in plain Python (stdlib only). It does not call
fid. The Rust and Python test suites check fid against its output, so
fid and this file have to agree.

    python3 conformance/generate.py      # rewrites vectors.json and ledger-example.csv
"""

import copy
import csv
import hashlib
import json
import math
import os
import re
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))

UNITS = {
    "s": 1.0,
    "m": 60.0,
    "h": 3600.0,
    "d": 86400.0,
    "mo": 30.44 * 86400.0,
    "y": 365.25 * 86400.0,
}

SOURCE_CLASSES = {
    "instrument": 0.97,
    "human_observation": 0.87,
    "human_attestation": 0.80,
    "database": 0.90,
    "llm_grounded": 0.55,
    "llm_ungrounded": 0.25,
    "hearsay": 0.17,
    "unknown": None,
}


# ── the spec ─────────────────────────────────────────────────────────────

NUMBER = r"[0-9]+(?:\.[0-9]+)?"
SHORT = re.compile(rf"({NUMBER})(s|m|h|d|mo|y)?", re.I)
ISO_UNITS = {
    "y": 365.25 * 86400.0,
    "mo": 30.44 * 86400.0,
    "w": 7 * 86400.0,
    "d": 86400.0,
    "h": 3600.0,
    "mi": 60.0,
    "s": 1.0,
}
ISO = re.compile(
    rf"p(?:(?P<w>{NUMBER})w"
    rf"|(?:(?P<y>{NUMBER})y)?(?:(?P<mo>{NUMBER})m)?(?:(?P<d>{NUMBER})d)?"
    rf"(?:t(?:(?P<h>{NUMBER})h)?(?:(?P<mi>{NUMBER})m)?(?:(?P<s>{NUMBER})s)?)?)",
    re.I,
)


def parse_duration(text):
    """The draft's Durations grammar: the short form, or an ISO 8601 duration."""
    t = text.strip(" \t")
    m = SHORT.fullmatch(t)
    if m:
        n = float(m.group(1)) * UNITS[(m.group(2) or "s").lower()]
    else:
        m = ISO.fullmatch(t)
        parts = {k: v for k, v in (m.groupdict() if m else {}).items() if v is not None}
        has_t = m is not None and "t" in t.lower()
        time_parts = {"h", "mi", "s"} & set(parts)
        if not parts or (has_t and not time_parts):
            raise ValueError(text)
        n = sum(float(v) * ISO_UNITS[k] for k, v in parts.items())
    if not math.isfinite(n):
        raise ValueError(text)
    return n


def parse_half_life(text):
    if text.strip().lower() in ("infinite", "inf"):
        return None
    seconds = parse_duration(text)
    if seconds <= 0:
        raise ValueError(text)
    return seconds


def fidelity(source, age, half_life, noise, baseline):
    f = source
    for n in noise:
        f *= 1 - min(max(n, 0.0), 1.0)
    temporal = 1.0 if half_life is None else 0.5 ** (max(age, 0.0) / half_life)
    b = min(max(baseline, 0.0), max(f, 0.0))
    return b + (f - b) * temporal


def time_to_floor(f, half_life, baseline, floor):
    """Seconds, or None for never."""
    if f < floor:
        return 0.0
    b = min(max(baseline, 0.0), max(f, 0.0))
    if half_life is None or floor <= b:
        return None
    return half_life * math.log2((f - b) / (floor - b))


def echo_seconds(echo):
    """(period, strength, width, fade) in seconds, fade None for infinite; ValueError if invalid."""
    period, width = parse_half_life(echo["period"]), parse_half_life(echo["width"])
    fade = parse_half_life(echo["fade"])
    strength = echo["strength"]
    if period is None or width is None:
        raise ValueError("period and width must be finite")
    if not math.isfinite(strength) or strength < 0:
        raise ValueError("strength")
    if not width < period / 2:
        raise ValueError("width")
    return period, strength, width, fade


def echo_temporal(age, half_life, echo):
    """min(1, 0.5^(t/h) + r × Σₙ≥₁ 0.5^(nP/h_r) × 0.5^(|t − nP|/w)), returns within 30 widths of t."""
    period, strength, width, fade = echo_seconds(echo)
    t = max(age, 0.0)
    total = 0.0
    n = max(1, math.ceil((t - 30 * width) / period))
    while n * period <= t + 30 * width:
        total += (1.0 if fade is None else 0.5 ** (n * period / fade)) * 0.5 ** (
            abs(t - n * period) / width
        )
        n += 1
    return min(1.0, 0.5 ** (t / half_life) + strength * total)


def echo_fidelity(source, age, half_life, noise, baseline, echo):
    f = fidelity(source, 0.0, None, noise, 0.0)
    b = min(max(baseline, 0.0), max(f, 0.0))
    return b + (f - b) * echo_temporal(age, half_life, echo)


def echo_time_to_floor(f, half_life, baseline, floor, echo):
    """First time below floor: seconds, or None for never (not within 10,000 periods)."""
    if f < floor:
        return 0.0
    b = min(max(baseline, 0.0), max(f, 0.0))
    if floor <= b:
        return None
    period, _, width, _ = echo_seconds(echo)

    def below(t):
        return echo_fidelity(f, t, half_life, [], baseline, echo) < floor

    step = min(half_life, width) / 100.0
    t = 0.0
    while t <= 10_000 * period:
        if below(t + step):
            lo, hi = t, t + step
            for _ in range(100):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if below(mid) else (mid, hi)
            return hi
        t += step
    return None


def fast_seconds(fast, half_life):
    """(share, fast half-life) in seconds; ValueError if invalid. Needs a finite, longer main half-life."""
    share = fast["share"]
    if (
        not isinstance(share, (int, float))
        or not math.isfinite(share)
        or not 0 <= share <= 1
    ):
        raise ValueError("share")
    h = parse_half_life(fast["half_life"])
    if h is None:
        raise ValueError("fast half-life must be finite")
    if half_life is None or not h < half_life:
        raise ValueError("fast half-life must be shorter than a finite half-life")
    return share, h


def shape_value(shape, half_life):
    """The clocks' shape k; ValueError unless finite, from 0.1 to 10, with a finite half-life."""
    if shape is None:
        return 1.0
    if (
        not isinstance(shape, (int, float))
        or not math.isfinite(shape)
        or not 0.1 <= shape <= 10
    ):
        raise ValueError("shape")
    if half_life is None:
        raise ValueError("a shape needs a finite half-life")
    return float(shape)


def curve_temporal(age, half_life, fast=None, echo=None, shape=None):
    """(1 − m) 0.5^((t/h)^k) + m 0.5^((t/h_f)^k), plus the echo's returns, at most 1."""
    t = max(age, 0.0)
    k = shape_value(shape, half_life)
    slow = 1.0 if half_life is None else 0.5 ** ((t / half_life) ** k)
    if fast is None:
        base = slow
    else:
        share, hf = fast_seconds(fast, half_life)
        base = (1 - share) * slow + share * 0.5 ** ((t / hf) ** k)
    if echo is None:
        return base
    period, strength, width, fade = echo_seconds(echo)
    total = 0.0
    n = max(1, math.ceil((t - 30 * width) / period))
    while n * period <= t + 30 * width:
        total += (1.0 if fade is None else 0.5 ** (n * period / fade)) * 0.5 ** (
            abs(t - n * period) / width
        )
        n += 1
    return min(1.0, base + strength * total)


def curve_fidelity(f, age, half_life, baseline, fast=None, echo=None, shape=None):
    b = min(max(baseline, 0.0), max(f, 0.0))
    return b + (f - b) * curve_temporal(age, half_life, fast, echo, shape)


def shortest(half_life, fast, echo):
    scales = [x for x in (half_life,) if x is not None]
    if fast is not None:
        scales.append(fast_seconds(fast, half_life)[1])
    if echo is not None:
        scales.append(echo_seconds(echo)[2])
    return min(scales)


def curve_time_to_floor(
    f, half_life, baseline, floor, fast=None, echo=None, shape=None
):
    """First time below floor, by scanning in steps of a hundredth of the shortest timescale; None for never."""
    if f < floor:
        return 0.0
    b = min(max(baseline, 0.0), max(f, 0.0))
    if half_life is None or floor <= b:
        return None

    def below(t):
        return curve_fidelity(f, t, half_life, baseline, fast, echo, shape) < floor

    step = shortest(half_life, fast, echo) / 100.0
    end = 10_000 * (echo_seconds(echo)[0] if echo else half_life)
    t = 0.0
    while t <= end:
        if below(t + step):
            lo, hi = t, t + step
            for _ in range(100):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if below(mid) else (mid, hi)
            return hi
        t += step
    return None


def exp_integral(t, h):
    """∫₀ᵗ 0.5^(u / h) du."""
    if h is None:
        return t
    return -h / math.log(2) * math.expm1(-t * math.log(2) / h)


def lower_gamma_regularized(a, x):
    """P(a, x) = x^a e^(−x) Σₙ xⁿ / Γ(a + n + 1); 1 once x is far past a, where the rest is under 1e-17."""
    if x <= 0:
        return 0.0
    if x > a + 60 + 10 * math.sqrt(a):
        return 1.0
    total, n = 0.0, 0
    while True:
        term = math.exp(n * math.log(x) - math.lgamma(a + n + 1))
        total += term
        if term < 1e-18 * total and n > x:
            break
        n += 1
    return min(1.0, total * math.exp(a * math.log(x) - x))


def clock_integral(t, h, k):
    """∫₀ᵗ 0.5^((u / h)^k) du = h ln2^(−1/k) / k × Γ(1/k) × P(1/k, ln2 (t/h)^k)."""
    if k == 1.0:
        return exp_integral(t, h)
    if h is None:
        return t
    a = 1 / k
    return (
        h
        * math.log(2) ** (-a)
        / k
        * math.exp(math.lgamma(a))
        * lower_gamma_regularized(a, math.log(2) * (t / h) ** k)
    )


def uncapped_echo(t, period, strength, width, fade):
    """strength × the echo's returns within 30 widths of t."""
    total = 0.0
    n = max(1, math.ceil((t - 30 * width) / period))
    while n * period <= t + 30 * width:
        total += (1.0 if fade is None else 0.5 ** (n * period / fade)) * 0.5 ** (
            abs(t - n * period) / width
        )
        n += 1
    return strength * total


def temporal_integral(t, half_life, fast=None, echo=None, shape=None):
    """∫₀ᵗ temporal. The clocks and each echo return integrate in closed form;
    the cap at 1 is subtracted by Simpson's rule where it can bind."""
    if t <= 0:
        return 0.0
    k = shape_value(shape, half_life)
    if fast is None:
        total = clock_integral(t, half_life, k)
    else:
        share, hf = fast_seconds(fast, half_life)
        total = (1 - share) * clock_integral(t, half_life, k) + share * clock_integral(
            t, hf, k
        )
    if echo is None:
        return total
    period, strength, width, fade = echo_seconds(echo)
    lam = math.log(2) / width
    n = 1
    while n * period <= t + 30 * width:
        c = n * period
        weight = 1.0 if fade is None else 0.5 ** (c / fade)
        if t <= c:  # ∫₀ᵗ exp(−λ|u − c|) du
            part = (math.exp(-lam * (c - t)) - math.exp(-lam * c)) / lam
        else:
            part = (1 - math.exp(-lam * c)) / lam + (1 - math.exp(-lam * (t - c))) / lam
        total += strength * weight * part
        n += 1

    # The cap can bind only while plain decay is above 1 − strength × 2 / (1 − 0.5^(P/w))
    def plain(u):
        return curve_temporal(u, half_life, fast, None, shape)

    bound = 1 - strength * 2 / (1 - 0.5 ** (period / width))
    reach = t
    if bound > 0 and plain(t) <= bound:
        lo, hi = 0.0, t
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if plain(mid) > bound else (lo, mid)
        reach = hi

    def excess(u):
        return max(0.0, plain(u) + uncapped_echo(u, period, strength, width, fade) - 1)

    m = 4000
    h = reach / m
    cap = (
        excess(0.0)
        + excess(reach)
        + sum(excess(i * h) * (4 if i % 2 else 2) for i in range(1, m))
    )
    return total - cap * h / 3


def mean_staleness(f, half_life, baseline, interval, fast=None, echo=None, shape=None):
    """1 − (1/T) ∫₀ᵀ fidelity."""
    if interval <= 0:
        return 1 - f
    b = min(max(baseline, 0.0), max(f, 0.0))
    return 1 - (
        b
        + (f - b) * temporal_integral(interval, half_life, fast, echo, shape) / interval
    )


def recheck_cost(
    f, half_life, baseline, price, interval, fast=None, echo=None, shape=None
):
    return (
        mean_staleness(f, half_life, baseline, interval, fast, echo, shape)
        + price * 86400.0 / interval
    )


def best_interval(f, half_life, baseline, price, fast=None, echo=None, shape=None):
    """(seconds, cost) minimizing staleness + price × 86400 / T on [1 s, 10,000 × longest scale]; None for never."""
    scale = half_life
    if echo is not None:
        period, _, _, fade = echo_seconds(echo)
        scale = max(scale, period, fade or period)

    def cost(t):
        return recheck_cost(f, half_life, baseline, price, t, fast, echo, shape)

    lo, hi = 0.0, math.log(10_000 * scale)
    grid = [math.exp(lo + (hi - lo) * i / 400) for i in range(401)]
    costs = [cost(t) for t in grid]
    i = min(range(len(grid)), key=costs.__getitem__)
    a, c = math.log(grid[max(i - 1, 0)]), math.log(grid[min(i + 1, len(grid) - 1)])
    for _ in range(100):  # ternary search in log T
        m1, m2 = a + (c - a) / 3, c - (c - a) / 3
        if cost(math.exp(m1)) < cost(math.exp(m2)):
            c = m2
        else:
            a = m1
    t = math.exp((a + c) / 2)
    best = min(cost(t), costs[i])
    b = min(max(baseline, 0.0), max(f, 0.0))
    if 1 - b <= best:
        return None, 1 - b
    return t, best


def interval_for_staleness(
    f, half_life, baseline, target, fast=None, echo=None, shape=None
):
    """Seconds until mean staleness first exceeds target (bisection); None for never."""

    def stale(t):
        return mean_staleness(f, half_life, baseline, t, fast, echo, shape)

    t, prev = 1.0, 0.0
    while t < 10_000 * half_life:
        if stale(t) > target:
            lo, hi = prev, t
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if stale(mid) <= target else (lo, mid)
            return lo
        prev, t = t, t * 1.5
    return None


def canonical_number(x):
    """Shortest round-trip digits (as repr), exponent unpadded, decimal down to 1e-5."""
    text = repr(x)
    if "e" not in text:
        return text
    mantissa, exp = text.split("e")
    exp = int(exp)
    if exp == -5:
        sign, digits = (
            ("-", mantissa[1:]) if mantissa.startswith("-") else ("", mantissa)
        )
        return sign + "0.0000" + digits.replace(".", "")
    return f"{mantissa}e{'+' if exp > 0 else '-'}{abs(exp)}"


def canonical(value):
    """The JSON text fid hashes: keys sorted, no whitespace, UTF-8 unescaped."""
    if isinstance(value, dict):
        return (
            "{"
            + ",".join(
                json.dumps(k, ensure_ascii=False) + ":" + canonical(value[k])
                for k in sorted(value)
            )
            + "}"
        )
    if isinstance(value, list):
        return "[" + ",".join(canonical(v) for v in value) + "]"
    if isinstance(value, float):
        return canonical_number(value)
    return json.dumps(value, ensure_ascii=False)


def es_number(x):
    """A number as ECMAScript's Number.prototype.toString writes it (RFC 8785, 3.2.2.3)."""
    x = float(x)
    if not math.isfinite(x):
        raise ValueError("JCS has no NaN or infinity")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    mantissa, _, exp = repr(abs(x)).partition(
        "e"
    )  # repr is the shortest round-trip form
    whole, _, frac = mantissa.partition(".")
    digits = (whole + frac).lstrip("0").rstrip("0") or "0"
    # n: position of the decimal point relative to the digits, as in ECMAScript
    lead_zeros = len(whole + frac) - len((whole + frac).lstrip("0"))
    n = len(whole) - lead_zeros + int(exp or 0)
    k = len(digits)
    if k <= n <= 21:
        return sign + digits + "0" * (n - k)
    if 0 < n <= 21:
        return sign + digits[:n] + "." + digits[n:]
    if -6 < n <= 0:
        return sign + "0." + "0" * (-n) + digits
    e = n - 1
    return (
        sign
        + digits[0]
        + ("." + digits[1:] if k > 1 else "")
        + "e"
        + ("+" if e > 0 else "-")
        + str(abs(e))
    )


def jcs(value):
    """RFC 8785 JSON Canonicalization Scheme: keys sorted by UTF-16 code units, ECMAScript numbers."""
    if isinstance(value, dict):
        keys = sorted(value, key=lambda k: k.encode("utf-16-be"))
        return (
            "{"
            + ",".join(
                json.dumps(k, ensure_ascii=False) + ":" + jcs(value[k]) for k in keys
            )
            + "}"
        )
    if isinstance(value, list):
        return "[" + ",".join(jcs(v) for v in value) + "]"
    if isinstance(value, bool) or value is None:
        return json.dumps(value)
    if isinstance(value, (int, float)):
        return es_number(value)
    return json.dumps(value, ensure_ascii=False)


def major(version):
    """The MAJOR of a version; 0 for one that is not MAJOR.MINOR (its envelope is not understood anyway)."""
    m = re.fullmatch(r"([0-9]+)\.[0-9]+", version)
    return int(m.group(1)) if m else 0


def integrity(content, version="0.4"):
    """The draft's Integrity: JCS from version 1.0, the legacy canonical form before."""
    text = jcs(content) if major(version) >= 1 else canonical(content)
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


# Envelope members by the version that introduced them (draft, Fields)
MEMBERS = {
    "fid_version": (0, 1),
    "source_class": (0, 1),
    "source_id": (0, 1),
    "measured_at": (0, 1),
    "half_life": (0, 1),
    "transforms": (0, 1),
    "fid_at_stamp": (0, 1),
    "derived_from": (0, 1),
    "integrity": (0, 1),
    "baseline": (0, 2),
    "info_type": (0, 2),
    "state": (0, 2),
    "source_fidelity": (0, 3),
    "echo": (0, 3),
    "fast": (0, 4),
    "shape": (0, 4),
    "ext": (1, 0),
}
NESTED = {
    "echo": {"period", "strength", "width", "fade"},
    "fast": {"share", "half_life"},
}
STEP_MEMBERS = {"step", "noise", "at", "condition"}
READS = {0: 4, 1: 0}  # major -> highest minor this reader implements


def not_understood(env):
    """Why a scorer cannot read this envelope (draft, Versioning), or None."""
    m = re.fullmatch(r"([0-9]+)\.([0-9]+)", str(env.get("fid_version", "")))
    if not m:
        return "malformed version"
    version = (int(m.group(1)), int(m.group(2)))
    if version[0] not in READS or version[1] > READS[version[0]]:
        return "version not implemented"
    for k, v in env.items():
        if k not in MEMBERS or MEMBERS[k] > version:
            return f"member '{k}' not defined for its version"
        if k in NESTED and isinstance(v, dict) and set(v) - NESTED[k]:
            return f"unknown member in '{k}'"
    for t in env.get("transforms", []):
        if set(t) - STEP_MEMBERS:
            return "unknown member in a transform step"
    return None


def rfc3339(t):
    return (
        t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.")
        + f"{t.microsecond // 1000:03d}Z"
    )


# ── cases ────────────────────────────────────────────────────────────────

DAY = 86400.0
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def duration_cases():
    good = [
        "30s",
        "5m",
        "6h",
        "7d",
        "3mo",
        "3y",
        "1.5d",
        "90",
        "0d",
        " 2H ",
        "0.25y",
        "PT5M",
        "P1D",
        "P2W",
        "P1Y2M3DT4H5M6.5S",
        "pt90s",
        "P0D",
        "PT0.5H",
        "P1M",
        "PT1M",
    ]
    bad = [
        "7days",
        "30ms",
        "",
        "abc",
        "-1d",
        "inf",
        "nan",
        "infd",
        "1e400d",
        "1e3d",
        "+5d",
        ".5d",
        "5.d",
        "1,5d",
        "5 d",
        "P",
        "PT",
        "P1H",
        "PT1D",
        "P1W2D",
        "P1DT",
        "P1D1Y",
        "1P",
    ]
    out = [{"input": s, "seconds": parse_duration(s)} for s in good]
    out += [{"input": s, "error": True} for s in bad]
    return out


def half_life_cases():
    good = ["30s", "6h", "7d", "3mo", "5.8y", "infinite", "INF", "90", "P1D", "PT2.4H"]
    bad = ["0d", "0", "-5h", "7days", "nan", "", "PT0S", "1e3d"]
    out = [{"input": s, "seconds": parse_half_life(s)} for s in good]
    out += [{"input": s, "error": True} for s in bad]
    return out


def source_cases():
    out = [{"class": c, "fidelity": f} for c, f in SOURCE_CLASSES.items()]
    out += [
        {"class": "human-observation", "fidelity": 0.87},
        {"class": " Database ", "fidelity": 0.90},
    ]
    out += [{"class": "human", "error": True}, {"class": "", "error": True}]
    return out


FIDELITY = [
    # name, source, age, half_life, noise, baseline
    ("fresh", 0.97, 0.0, DAY, [], 0.0),
    ("one half-life", 0.90, DAY, DAY, [], 0.0),
    ("two half-lives", 0.90, 2 * DAY, DAY, [], 0.0),
    ("noise chain", 0.90, 0.0, None, [0.05, 0.08, 0.10], 0.0),
    ("noise and decay", 0.90, DAY, DAY, [0.10], 0.0),
    ("baseline", 0.90, DAY, DAY, [], 0.70),
    ("baseline is the long-run limit", 0.97, 1e12, 60.0, [], 0.73),
    ("baseline above fidelity is clamped", 0.50, DAY, DAY, [0.50], 0.70),
    ("negative baseline is clamped to 0", 0.90, DAY, DAY, [], -0.2),
    ("negative age does not raise fidelity", 0.90, -DAY, DAY, [], 0.0),
    ("infinite half-life", 0.90, 1e9, None, [], 0.5),
    ("noise above 1 is clamped", 0.90, 0.0, None, [1.5], 0.0),
    ("negative noise is clamped", 0.90, 0.0, None, [-0.3], 0.0),
    (
        "ceo, 5.8y half-life, 2y old",
        0.90,
        2 * 365.25 * DAY,
        5.8 * 365.25 * DAY,
        [],
        0.0,
    ),
    ("vessel underway, 2.3m", 0.97, 600.0, 2.3 * 60, [], 0.73),
    ("fractional exponent", 0.80, 12345.0, 7000.0, [0.02, 0.03], 0.15),
]

TTL = [
    # name, fidelity, half_life, baseline, floor
    ("one half-life", 0.80, 100.0, 0.0, 0.40),
    ("with baseline", 0.97, 7 * DAY, 0.20, 0.70),
    ("already below", 0.50, 3600.0, 0.0, 0.70),
    ("exactly at floor", 0.70, 3600.0, 0.0, 0.70),
    ("no decay", 0.97, None, 0.0, 0.70),
    ("baseline above floor", 0.97, 3600.0, 0.73, 0.70),
    ("baseline equal to floor", 0.97, 3600.0, 0.70, 0.70),
    ("ceo 5.8y to 0.5", 0.90, 5.8 * 365.25 * DAY, 0.0, 0.50),
]


def envelope(
    content,
    source_class,
    half_life,
    baseline=None,
    transforms=(),
    measured=T0,
    version=None,
    **extra,
):
    if version is None:  # the oldest version that defines every member used
        version = (
            "0.4"
            if {"fast", "shape"} & set(extra)
            else "0.3"
            if {"echo", "source_fidelity"} & set(extra)
            else "0.2"
        )
    hl = None if half_life is None else parse_half_life(half_life)
    source = envelope_source(source_class, extra.get("source_fidelity"))
    noise = [t[1] for t in transforms]
    steps = []
    for i, (step, n, *condition) in enumerate(transforms):
        at = (measured + timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
        steps.append(
            {
                "step": step,
                "noise": n,
                "at": at,
                **({"condition": condition[0]} if condition else {}),
            }
        )
    env = {
        "fid_version": version,
        "source_class": source_class,
        "source_id": "conformance",
        "measured_at": measured.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "half_life": half_life,
        "transforms": steps,
        "fid_at_stamp": None
        if source is None
        else (
            curve_fidelity(
                fidelity(source, 0.0, None, noise, 0.0),
                0.0,
                hl,
                baseline or 0.0,
                extra.get("fast"),
                extra.get("echo"),
            )
            if "echo" in extra or "fast" in extra
            else fidelity(source, 0.0, hl, noise, baseline or 0.0)
        ),
        "derived_from": None,
        "integrity": integrity(content, version),
    }
    if baseline is not None:
        env["baseline"] = baseline
    env.update(extra)
    return {"fid": env, "content": content}


def bad_hash(stamped, as_version):
    """The envelope with its content hashed as another version would."""
    stamped["fid"]["integrity"] = integrity(stamped["content"], as_version)
    return stamped


def with_step_member(stamped):
    stamped["fid"]["transforms"][0]["model"] = "x"
    return stamped


def envelope_source(source_class, source_fidelity):
    """The measured source fidelity when there is one, else the class constant; unknown stays unknown."""
    constant = SOURCE_CLASSES[source_class]
    if constant is None:
        return None
    return constant if source_fidelity is None else source_fidelity


def envelope_case(name, stamped, now, floor, tamper=None):
    env = stamped["fid"]
    if tamper is not None:
        stamped = {"fid": env, "content": tamper}
    reason = not_understood(env)
    if reason is not None:
        return {
            "name": name,
            "stamped": stamped,
            "now": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "floor": floor,
            "status": "UNKNOWN",
            "fidelity": None,
            "integrity_ok": None,
            "expires_at": "unknown",
            "not_understood": reason,
        }
    hl = None if env["half_life"] is None else parse_half_life(env["half_life"])
    measured = datetime.fromisoformat(env["measured_at"].replace("Z", "+00:00"))
    age = (now - measured).total_seconds()
    noise = [t["noise"] for t in env["transforms"]]
    baseline = env.get("baseline") or 0.0
    source = envelope_source(env["source_class"], env.get("source_fidelity"))
    echo = env.get("echo")
    fast = env.get("fast")
    ok = integrity(stamped["content"], env["fid_version"]) == env["integrity"]
    # a null half-life is unknown decay (draft, Fields)
    decay_known = env["half_life"] is not None

    if source is None or not decay_known:
        f = None
    elif fast is not None:
        f = curve_fidelity(
            fidelity(source, 0.0, None, noise, 0.0), age, hl, baseline, fast, echo
        )
    elif echo is not None:
        f = echo_fidelity(source, age, hl, noise, baseline, echo)
    else:
        f = fidelity(source, age, hl, noise, baseline)
    if not ok or f is None:
        status = "UNKNOWN"
    else:
        status = "SIGNAL" if f >= floor else "NOISE"

    if source is None or not decay_known:
        expires = "unknown"
    else:
        at_measurement = fidelity(source, 0.0, None, noise, 0.0)
        if fast is not None:
            ttl = curve_time_to_floor(at_measurement, hl, baseline, floor, fast, echo)
        elif echo is not None:
            ttl = echo_time_to_floor(at_measurement, hl, baseline, floor, echo)
        else:
            ttl = time_to_floor(at_measurement, hl, baseline, floor)
        if ttl is None:
            expires = "never"
        else:
            ms = math.floor(ttl * 1000 + 0.5)
            expires = rfc3339(measured + timedelta(milliseconds=ms))

    return {
        "name": name,
        "stamped": stamped,
        "now": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "floor": floor,
        "status": status,
        "fidelity": f,
        "integrity_ok": ok,
        "expires_at": expires,
    }


def envelope_cases():
    reading = {"reading": 42}
    ceo = {"company": "Q12345", "ceo": "Ada"}
    return [
        envelope_case(
            "instrument, fresh", envelope(reading, "instrument", "7d"), T0, 0.70
        ),
        envelope_case(
            "instrument, 7 days",
            envelope(reading, "instrument", "7d"),
            T0 + timedelta(days=7),
            0.70,
        ),
        envelope_case(
            "database ceo, 3 years",
            envelope(ceo, "database", "5.8y"),
            T0 + timedelta(days=3 * 365),
            0.50,
        ),
        envelope_case(
            "baseline keeps it above the floor",
            envelope(
                {"mmsi": 1, "state": "underway"},
                "instrument",
                "2.3m",
                baseline=0.73,
                info_type="vessel_position",
                state="underway",
            ),
            T0 + timedelta(hours=6),
            0.70,
        ),
        envelope_case(
            "transform chain",
            envelope(
                reading,
                "human_observation",
                "30d",
                transforms=[("normalize", 0.05), ("aggregate", 0.07)],
            ),
            T0 + timedelta(days=18),
            0.50,
        ),
        envelope_case(
            "conditioned transform",
            envelope(
                {"flight": "AA100"},
                "database",
                "1d",
                transforms=[("next_leg", 0.30, "previous_leg_late")],
            ),
            T0 + timedelta(hours=2),
            0.60,
        ),
        envelope_case(
            "null half-life: decay unknown",
            envelope(reading, "database", None),
            T0 + timedelta(days=3650),
            0.85,
        ),
        envelope_case(
            "infinite half-life never decays",
            envelope(reading, "database", "infinite"),
            T0 + timedelta(days=3650),
            0.85,
        ),
        envelope_case(
            "exactly at the floor is SIGNAL",
            envelope(reading, "instrument", "1d"),
            T0 + timedelta(days=1),
            0.485,
        ),
        envelope_case("unknown source", envelope(reading, "unknown", "7d"), T0, 0.50),
        envelope_case(
            "content changed since stamp",
            envelope(reading, "instrument", "7d"),
            T0,
            0.50,
            tamper={"reading": 43},
        ),
        envelope_case(
            "clock skew: now before measured_at",
            envelope(reading, "instrument", "1h"),
            T0 - timedelta(hours=1),
            0.90,
        ),
        envelope_case(
            "version 0.1 envelope (no baseline field)",
            envelope(reading, "database", "30d", version="0.1"),
            T0 + timedelta(days=30),
            0.40,
        ),
        envelope_case(
            "already below at measurement",
            envelope(reading, "llm_ungrounded", "7d"),
            T0,
            0.50,
        ),
        envelope_case(
            "hearsay, months",
            envelope({"rumor": "x"}, "hearsay", "3mo"),
            T0 + timedelta(days=45),
            0.10,
        ),
        envelope_case(
            "measured source fidelity replaces the class constant",
            envelope(
                {"clause": 7},
                "database",
                "30d",
                baseline=0.30,
                version="0.3",
                source_fidelity=0.62,
            ),
            T0 + timedelta(days=30),
            0.50,
        ),
        envelope_case(
            "echo: a day-old temperature is back above the floor",
            envelope(
                {"station": "KLAX", "temp_f": 64},
                "instrument",
                "2.42h",
                baseline=0.13,
                version="0.3",
                echo=TEMPERATURE,
            ),
            T0 + timedelta(hours=24),
            0.30,
        ),
        envelope_case(
            "echo: half a day old it is not",
            envelope(
                {"station": "KLAX", "temp_f": 64},
                "instrument",
                "2.42h",
                baseline=0.13,
                version="0.3",
                echo=TEMPERATURE,
            ),
            T0 + timedelta(hours=12),
            0.30,
        ),
        envelope_case(
            "measured source fidelity, unknown class stays unknown",
            envelope(
                {"clause": 7}, "unknown", "30d", version="0.3", source_fidelity=0.95
            ),
            T0,
            0.50,
        ),
        envelope_case(
            "fast share: a week-old release",
            envelope(
                {"package": "requests", "latest": "2.32.3"},
                "instrument",
                "80d",
                baseline=0.1,
                version="0.4",
                source_fidelity=1.0,
                fast={"share": 0.3, "half_life": "3d"},
            ),
            T0 + timedelta(days=7),
            0.80,
        ),
        envelope_case(
            "fast share: three months old",
            envelope(
                {"package": "requests", "latest": "2.32.3"},
                "instrument",
                "80d",
                baseline=0.1,
                version="0.4",
                source_fidelity=1.0,
                fast={"share": 0.3, "half_life": "3d"},
            ),
            T0 + timedelta(days=90),
            0.50,
        ),
        envelope_case(
            "version 1.0: JCS integrity",
            envelope({"reading": 42, "scale": 1.0}, "instrument", "7d", version="1.0"),
            T0 + timedelta(days=1),
            0.70,
        ),
        envelope_case(
            "version 1.0 hashed the legacy way does not verify",
            bad_hash(
                envelope(
                    {"reading": 42, "scale": 1.0}, "instrument", "7d", version="1.0"
                ),
                "0.4",
            ),
            T0 + timedelta(days=1),
            0.70,
        ),
        envelope_case(
            "version 1.0 with ext: ignored",
            envelope(
                reading, "instrument", "7d", version="1.0", ext={"pipeline": "nightly"}
            ),
            T0,
            0.70,
        ),
        envelope_case(
            "ext in a 0.4 envelope: not understood",
            envelope(
                reading, "instrument", "7d", version="0.4", ext={"pipeline": "nightly"}
            ),
            T0,
            0.70,
        ),
        envelope_case(
            "newer minor version: not understood",
            envelope(reading, "instrument", "7d", version="1.1"),
            T0,
            0.70,
        ),
        envelope_case(
            "unknown major version: not understood",
            envelope(reading, "instrument", "7d", version="2.0"),
            T0,
            0.70,
        ),
        envelope_case(
            "malformed version: not understood",
            envelope(reading, "instrument", "7d", version="one"),
            T0,
            0.70,
        ),
        envelope_case(
            "unknown member: not understood",
            envelope(reading, "instrument", "7d", version="1.0", colour="red"),
            T0,
            0.70,
        ),
        envelope_case(
            "unknown member inside echo: not understood",
            envelope(
                reading,
                "instrument",
                "2.42h",
                version="1.0",
                baseline=0.13,
                echo={
                    "period": "24h",
                    "strength": 0.31,
                    "width": "3.75h",
                    "fade": "345h",
                    "phase": 1,
                },
            ),
            T0,
            0.70,
        ),
        envelope_case(
            "member newer than its version: not understood",
            envelope(
                reading,
                "instrument",
                "80d",
                version="0.2",
                fast={"share": 0.3, "half_life": "3d"},
            ),
            T0,
            0.70,
        ),
        envelope_case(
            "unknown member in a transform step: not understood",
            with_step_member(
                envelope(
                    reading,
                    "instrument",
                    "7d",
                    transforms=[("clean.py", 0.05)],
                    version="1.0",
                )
            ),
            T0,
            0.70,
        ),
    ]


def timestamp_rounding_cases():
    """Computed timestamps round half up to a millisecond (draft, Timestamps).

    With source fidelity 1 and floor 0.5, a half-life of t makes the time to
    floor exactly t, isolating the timestamp rounding from the decay curve.
    """
    just_before_second = datetime(2026, 1, 1, 0, 0, 0, 999000, tzinfo=timezone.utc)
    cases = [
        ("exactly .5 ms rounds up", T0, 0.0005),
        ("just below .5 ms rounds down", T0, 0.000499),
        ("just above .5 ms rounds up", T0, 0.000501),
        (
            "just below .5 ms at a second boundary stays below it",
            just_before_second,
            0.000499,
        ),
        (
            "exactly .5 ms at a second boundary rounds across it",
            just_before_second,
            0.0005,
        ),
        (
            "just above .5 ms at a second boundary rounds across it",
            just_before_second,
            0.000501,
        ),
    ]
    out = []
    for name, measured, seconds in cases:
        stamped = envelope(
            {"reading": 42},
            "instrument",
            f"{seconds}s",
            measured=measured,
            version="1.0",
            source_fidelity=1.0,
        )
        stamped["fid"]["measured_at"] = rfc3339(measured)
        ms = math.floor(seconds * 1000 + 0.5)
        out.append(
            {
                "name": name,
                "stamped": stamped,
                "floor": 0.5,
                "expires_at": rfc3339(measured + timedelta(milliseconds=ms)),
            }
        )
    return out


# Airport temperature, rounded from calibration/results/weather_periodic.json
TEMPERATURE = {"period": "24h", "strength": 0.31, "width": "3.75h", "fade": "345h"}

ECHO = [
    # name, source, age, half_life, noise, baseline, echo
    ("fresh", 1.0, 0.0, 2.42 * 3600, [], 0.13, TEMPERATURE),
    ("half a day: trough", 1.0, 12 * 3600.0, 2.42 * 3600, [], 0.13, TEMPERATURE),
    ("one day: first return", 1.0, 24 * 3600.0, 2.42 * 3600, [], 0.13, TEMPERATURE),
    ("between returns", 1.0, 30 * 3600.0, 2.42 * 3600, [], 0.13, TEMPERATURE),
    ("a week: faded returns", 1.0, 168 * 3600.0, 2.42 * 3600, [], 0.13, TEMPERATURE),
    (
        "with source and noise",
        0.97,
        24 * 3600.0,
        2.42 * 3600,
        [0.05],
        0.13,
        TEMPERATURE,
    ),
    (
        "never fades",
        0.9,
        240 * 3600.0,
        3600.0,
        [],
        0.0,
        {"period": "1d", "strength": 0.5, "width": "2h", "fade": "infinite"},
    ),
    (
        "strong echo is capped at 1",
        1.0,
        3600.0,
        3600.0,
        [],
        0.0,
        {"period": "2h", "strength": 5.0, "width": "0.5h", "fade": "infinite"},
    ),
    ("negative age counts as zero", 0.9, -3600.0, 3600.0, [], 0.0, TEMPERATURE),
]

ECHO_TTL = [
    # name, fidelity, half_life, baseline, floor, echo
    ("temperature to 0.5", 1.0, 2.42 * 3600, 0.13, 0.5, TEMPERATURE),
    ("temperature to 0.3", 1.0, 2.42 * 3600, 0.13, 0.3, TEMPERATURE),
    ("floor under the baseline", 1.0, 2.42 * 3600, 0.13, 0.1, TEMPERATURE),
    ("already below", 0.4, 2.42 * 3600, 0.13, 0.5, TEMPERATURE),
]

ECHO_ERRORS = [
    (
        {"period": "24h", "strength": 0.3, "width": "12h", "fade": "10d"},
        "width not under half the period",
    ),
    (
        {"period": "24h", "strength": -0.1, "width": "3h", "fade": "10d"},
        "negative strength",
    ),
    (
        {"period": "infinite", "strength": 0.3, "width": "3h", "fade": "10d"},
        "infinite period",
    ),
    ({"period": "24h", "strength": 0.3, "width": "0h", "fade": "10d"}, "zero width"),
    ({"period": "24h", "strength": 0.3, "width": "3h", "fade": "0h"}, "zero fade"),
]


def integrity_cases():
    contents = [
        {"reading": 42},
        {"b": 1, "a": 2},
        {"nested": {"z": [3, 2, 1], "a": None}, "flag": True},
        {"name": "Zoë", "city": "München"},
        "plain text",
        [1, "two", 3.5],
        {"x": 0.1, "y": -2.5e-07},
        [1e-4, 1e-5, 1.5e-5, -3e-5, 9.99e-6, 1e-7, 5e-324],
        [1e15, 1e16, 2e16, 1.2345678901234567e20, 1.7976931348623157e308, 1.0, 100.0],
        {"quote": 'a "b" \\ c', "tab": "\t", "ctrl": "\u0001"},
    ]
    return [
        {"content": c, "canonical": canonical(c), "hash": integrity(c)}
        for c in contents
    ]


def jcs_cases():
    """RFC 8785 canonical form (version 1.0). The first is the RFC's own example (section 3.2.2)."""
    rfc = json.loads(
        '{"numbers": [333333333.33333329, 1E30, 4.50, 2e-3, 0.000000000000000000000000001], '
        '"string": "\\u20ac$\\u000F\\u000aA\'\\u0042\\u0022\\u005c\\\\\\"\\/", '
        '"literals": [null, true, false]}'
    )
    contents = [
        rfc,
        {"reading": 42, "scale": 1.0},
        [
            1e20,
            1e21,
            1.5e21,
            1e-6,
            9.99e-7,
            1e-7,
            -2.5e-7,
            5e-324,
            1.7976931348623157e308,
            -0.0,
            100.0,
        ],
        {"\ue000": 1, "\U0001f600": 2, "b": 3, "a": {"z": [3, 2, 1], "a": None}},
        {"name": "Zoë", "tab": "\t", "ctrl": "\u0001", "del": "\u007f", "slash": "/"},
        "plain text",
    ]
    return [
        {"content": c, "canonical": jcs(c), "hash": integrity(c, "1.0")}
        for c in contents
    ]


def writer_error_cases():
    """Content a writer must reject: not I-JSON (draft, Structure)."""
    return [
        {"content_json": '{"id": 9007199254740993}', "error": "integer beyond 2^53"},
        {"content_json": "[-9007199254740993]", "error": "integer beyond -2^53"},
    ]


def reader_error_cases():
    """Artifacts a reader must reject: not exactly {"fid", "content"} (draft, Structure)."""
    env = envelope({"reading": 42}, "instrument", "7d")["fid"]
    cases = [
        (
            {"fid": env, "content": {"reading": 42}, "note": "x"},
            "a third top-level member",
        ),
        (
            {"fid": env, "content": 1, "ext": {}},
            "ext at the top level, not in the envelope",
        ),
        ({"fid": env}, "no content"),
        ({"content": {"reading": 42}}, "no envelope"),
        ({"fid": env, "contents": {"reading": 42}}, "content misnamed"),
        ([env, {"reading": 42}], "not an object"),
    ]
    for artifact, _ in cases:
        assert structure_error(artifact) is not None
    return [{"artifact": a, "error": e} for a, e in cases]


def structure_error(artifact):
    """Why an artifact is not {"fid", "content"} (draft, Structure), or None."""
    if not isinstance(artifact, dict):
        return "not an object"
    if set(artifact) != {"fid", "content"}:
        return "members other than exactly 'fid' and 'content'"
    return None


MARK = 0.123456789  # stands in for a non-finite value, which JSON cannot write


def number_error_cases():
    """Non-finite values where the draft says "number" are rejected (draft, Numbers).

    Each case has a control: the same text with 0.5 in place of the
    non-finite value, which must read, so the rejection is the number's.

    JSON has no NaN or infinity, but 1e999 parses to infinity in many
    readers, so an envelope reader must reject it. A YAML registry can write
    .nan and .inf directly.
    """
    reading = {"reading": 42}
    one = "1.0"
    echo = {"period": "24h", "strength": 0.31, "width": "3h", "fade": "345h"}
    bases = [
        ("baseline", envelope(reading, "instrument", "7d", baseline=0.2, version=one)),
        (
            "source_fidelity",
            envelope(reading, "instrument", "7d", version=one, source_fidelity=0.9),
        ),
        ("shape", envelope(reading, "instrument", "7d", version=one, shape=2.0)),
        (
            "echo.strength",
            envelope(reading, "instrument", "2.42h", version=one, echo=echo),
        ),
        (
            "fast.share",
            envelope(
                reading,
                "instrument",
                "80d",
                version=one,
                fast={"share": 0.3, "half_life": "3d"},
            ),
        ),
        (
            "transforms.noise",
            envelope(
                reading, "instrument", "7d", transforms=[("clean", 0.05)], version=one
            ),
        ),
        ("fid_at_stamp", envelope(reading, "instrument", "7d", version=one)),
    ]
    fields = []
    for field, art in bases:
        env = art["fid"]
        if field == "transforms.noise":
            env["transforms"][0]["noise"] = MARK
        elif "." in field:
            outer, inner = field.split(".")
            env[outer][inner] = MARK
        else:
            env[field] = MARK
        fields.append((field, art))
    out = []
    for field, art in fields:
        text = json.dumps(art, ensure_ascii=False)
        assert text.count(repr(MARK)) == 1, field
        for value in ("1e999", "-1e999"):
            out.append(
                {
                    "where": "envelope",
                    "field": field,
                    "artifact_json": text.replace(repr(MARK), value),
                    "control_json": text.replace(repr(MARK), "0.5"),
                }
            )
    registry = [
        ("baseline", "x:\n  half_life: 1d\n  baseline: {v}\n"),
        ("shape", "x:\n  half_life: 1d\n  shape: {v}\n"),
        ("source_fidelity", "x:\n  half_life: 1d\n  source_fidelity: {v}\n"),
        (
            "echo.strength",
            "x:\n  half_life: 2h\n  echo: {{period: 24h, strength: {v},"
            " width: 3h, fade: 345h}}\n",
        ),
        ("fast.share", "x:\n  half_life: 80d\n  fast: {{share: {v}, half_life: 3d}}\n"),
    ]
    for field, text in registry:
        for value in (".nan", ".inf", "-.inf"):
            out.append(
                {
                    "where": "registry",
                    "field": field,
                    "registry": text.format(v=value),
                    "control": text.format(v="0.5"),
                    "type": "x",
                }
            )
    return out


def field_error_cases():
    """Missing, out-of-range and mistyped required envelope members (draft, Fields).

    Every case has the same complete envelope as its control. Malformed input
    is an error; an unsupported version is not understood, and a bad integrity
    value makes the assessment UNKNOWN, as the draft requires.
    """
    base = envelope(
        {"reading": 42},
        "instrument",
        "7d",
        transforms=[("clean", 0.05)],
        version="1.0",
    )
    control = json.dumps(base, ensure_ascii=False)
    invalid_unicode = "__invalid_unicode__"
    out_of_range = {
        "fid_version": "1.1",
        "source_class": "not-a-source-class",
        "source_id": invalid_unicode,
        "measured_at": "2026-02-30T00:00:00Z",
        "half_life": "0d",
        "transforms": [{"step": "clean", "noise": 0.05, "at": "2026-02-30T00:00:00Z"}],
        "fid_at_stamp": MARK,
        "derived_from": invalid_unicode,
        "integrity": "sha256:00",
    }
    wrong_type = {
        "fid_version": 1,
        "source_class": 1,
        "source_id": 1,
        "measured_at": 1,
        "half_life": 1,
        "transforms": {},
        "fid_at_stamp": "0.9215",
        "derived_from": 1,
        "integrity": 1,
    }
    out = []
    for field in out_of_range:
        for kind in ("missing", "out-of-range", "wrong-type"):
            artifact = copy.deepcopy(base)
            if kind == "missing":
                del artifact["fid"][field]
            else:
                artifact["fid"][field] = copy.deepcopy(
                    out_of_range[field] if kind == "out-of-range" else wrong_type[field]
                )
            text = json.dumps(artifact, ensure_ascii=False)
            if kind == "out-of-range" and field in ("source_id", "derived_from"):
                # I-JSON strings cannot contain an unpaired surrogate. Keep its
                # escape in the JSON text so the vector file itself is valid UTF-8.
                text = text.replace(json.dumps(invalid_unicode), '"\\ud800"')
            if kind == "out-of-range" and field == "fid_at_stamp":
                assert text.count(repr(MARK)) == 1
                text = text.replace(repr(MARK), "1e999")
            expected = "error"
            if kind == "out-of-range" and field == "fid_version":
                expected = "not-understood"
            elif kind == "out-of-range" and field == "integrity":
                expected = "unknown"
            out.append(
                {
                    "field": field,
                    "case": kind,
                    "artifact_json": text,
                    "control_json": control,
                    "expected": expected,
                }
            )
    return out


DERIVED_OVERRIDES = (
    "half_life",
    "baseline",
    "echo",
    "fast",
    "shape",
    "info_type",
    "state",
)


def derived_options(source="step", **changes):
    """Options for one derived stamp; null means that no override was given."""
    options = {
        "source": source,
        "source_class": None,
        "noise": 0.0,
        "half_life": None,
        "baseline": None,
        "source_fidelity": None,
        "echo": None,
        "fast": None,
        "shape": None,
        "info_type": None,
        "state": None,
        "condition": None,
        "derived_from": None,
    }
    options.update(changes)
    return options


def derived_upstream(source_id, source_class="instrument", half_life="1d", **extra):
    """A version 0.4 input, so every derived case also checks the move to 1.0."""
    stamped = envelope({"v": 1}, source_class, half_life, version="0.4", **extra)
    stamped["fid"]["source_id"] = source_id
    return stamped


def derived_stamp(input_value, options, now, upstream=None):
    """The draft's Stamping and derivation rules, without calling fid."""
    stamped_input = isinstance(input_value, dict) and "fid" in input_value
    upstream_stamp = input_value if stamped_input else upstream
    if upstream_stamp is None:
        raise ValueError("a derived stamp needs an upstream artifact")
    reason = not_understood(upstream_stamp["fid"])
    if reason is not None:
        raise ValueError(reason)

    content = input_value["content"] if stamped_input else input_value
    env = copy.deepcopy(upstream_stamp["fid"])
    # Source class, source id, measured source fidelity and measurement time
    # stay upstream. Only the fields the draft permits may be replaced.
    for field in DERIVED_OVERRIDES:
        if options[field] is not None:
            env[field] = copy.deepcopy(options[field])
    step = {
        "step": options["source"],
        "noise": options["noise"],
        "at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if options["condition"] is not None:
        step["condition"] = options["condition"]
    env["transforms"].append(step)
    env["derived_from"] = options["derived_from"]
    env["fid_version"] = "1.0"
    env["integrity"] = integrity(content, "1.0")

    source = envelope_source(env["source_class"], env.get("source_fidelity"))
    if source is None or env["half_life"] is None:
        env["fid_at_stamp"] = None
    else:
        measured = datetime.fromisoformat(env["measured_at"].replace("Z", "+00:00"))
        age = (now - measured).total_seconds()
        noise = [t["noise"] for t in env["transforms"]]
        fresh = fidelity(source, 0.0, None, noise, 0.0)
        env["fid_at_stamp"] = curve_fidelity(
            fresh,
            age,
            parse_half_life(env["half_life"]),
            env.get("baseline") or 0.0,
            env.get("fast"),
            env.get("echo"),
            env.get("shape"),
        )
    return {"fid": env, "content": copy.deepcopy(content)}


def derived_case(name, input_value, options, now, upstream=None):
    case = {
        "name": name,
        "input": input_value,
        "upstream": upstream,
        "options": options,
        "now": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    try:
        case["stamped"] = derived_stamp(input_value, options, now, upstream)
    except ValueError as e:
        case["error"] = str(e)
    return case


def derived_stamp_cases():
    """One language-neutral case for each derived-stamp rule in src/stamp.rs."""
    return [
        derived_case(
            "append one step and keep the source and original measurement",
            derived_upstream("sensor-12", transforms=[("normalise", 0.05)]),
            derived_options("aggregate.py", noise=0.10),
            T0 + timedelta(days=1),
        ),
        derived_case(
            "source class cannot be replaced",
            derived_upstream("sensor-12"),
            derived_options(source_class="hearsay"),
            T0,
        ),
        derived_case(
            "measured source fidelity is kept",
            derived_upstream("crm", "database", "90d", source_fidelity=0.62),
            derived_options(source_fidelity=0.99),
            T0 + timedelta(days=90),
        ),
        derived_case(
            "half-life may be replaced",
            derived_upstream("sensor-12"),
            derived_options(half_life="1y"),
            T0 + timedelta(days=365.25),
        ),
        derived_case(
            "baseline is inherited and decay starts at measurement",
            derived_upstream("db", "database", baseline=0.70),
            derived_options("copy"),
            T0 + timedelta(days=1),
        ),
        derived_case(
            "fast share is inherited",
            derived_upstream(
                "pypi", half_life="80d", fast={"share": 0.3, "half_life": "3d"}
            ),
            derived_options("copy"),
            T0,
        ),
        derived_case(
            "type, state and baseline are inherited",
            derived_upstream(
                "ais", info_type="vessel_position", state="underway", baseline=0.1
            ),
            derived_options(),
            T0,
        ),
        derived_case(
            "state may be replaced",
            derived_upstream("ais", state="underway"),
            derived_options(state="moored"),
            T0,
        ),
        derived_case(
            "condition is recorded on the appended step",
            derived_upstream("schedule", "database", "infinite"),
            derived_options("flight_leg", noise=0.54, condition="previous_leg_late"),
            T0,
        ),
        derived_case(
            "a separate upstream artifact supplies the source",
            "plain text",
            derived_options("report.py", noise=0.05, derived_from="upstream.json"),
            T0,
            derived_upstream("db", "database", "infinite"),
        ),
        derived_case(
            "stamped input takes precedence over separate upstream",
            derived_upstream("a", "database", "1y"),
            derived_options(),
            T0,
            derived_upstream("b", "hearsay", "infinite"),
        ),
        derived_case(
            "an envelope not understood cannot be derived",
            {"fid": {"fid_version": "2.0", "anything": 1}, "content": 1},
            derived_options(),
            T0,
        ),
        derived_case(
            "integrity is recomputed when derived content changed",
            {
                "fid": derived_upstream("sensor-12", half_life="infinite")["fid"],
                "content": {"v": 2},
            },
            derived_options(),
            T0,
        ),
    ]


# A half-life registry as JSON text (YAML 1.2 reads JSON unchanged)
REGISTRY = {
    "plain": "1y",
    "typed": {"half_life": "2.9h", "baseline": 0.73},
    "shaped": {
        "half_life": "1h",
        "shape": 2.0,
        "baseline": 0.2,
        "source_fidelity": 0.9,
        "states": {
            "bare": "30m",
            "full": {"half_life": "10m", "baseline": 0.05, "shape": 3.0},
        },
    },
    "stateful": {
        "states": {
            "a": "1d",
            "b": {"half_life": "2d", "fast": {"share": 0.3, "half_life": "1d"}},
        }
    },
}
FIELDS = ("half_life", "baseline", "source_fidelity", "echo", "fast", "shape")


def registry_lookup(registry, info_type, state):
    """The draft's Half-life registry lookup: a state's entry alone, else the type's own fields."""
    if info_type not in registry:
        raise KeyError("unknown type")
    entry = registry[info_type]
    entry = {"half_life": entry} if isinstance(entry, str) else entry
    if state is not None:
        states = entry.get("states", {})
        if not states:
            raise KeyError("type has no states")
        if state not in states:
            raise KeyError("unknown state")
        entry = states[state]
        entry = {"half_life": entry} if isinstance(entry, str) else entry
    if entry.get("half_life") is None:
        raise KeyError("needs a state")
    return {f: entry.get(f) for f in FIELDS}


def registry_cases():
    text = json.dumps(REGISTRY)
    out = []
    for t, st in [
        ("plain", None),
        ("typed", None),
        ("shaped", None),
        ("shaped", "bare"),
        ("shaped", "full"),
        ("stateful", "b"),
        ("nope", None),
        ("stateful", None),
        ("plain", "a"),
        ("stateful", "zzz"),
    ]:
        try:
            out.append(
                {
                    "registry": text,
                    "type": t,
                    "state": st,
                    "spec": registry_lookup(REGISTRY, t, st),
                }
            )
        except KeyError as e:
            out.append({"registry": text, "type": t, "state": st, "error": e.args[0]})
    for bad, reason in [
        ({"x": {"half_life": "1d", "colour": 1}}, "unknown key"),
        (
            {"x": {"states": {"a": {"half_life": "1d", "states": {"b": "1h"}}}}},
            "a state with states",
        ),
        (
            {"x": {"half_life": "1d", "shape": 2.0, "states": {"a": "0d"}}},
            "zero half-life",
        ),
        (
            {"x": {"half_life": "1d", "fast": {"share": 0.3, "half_life": "2d"}}},
            "fast clock not shorter",
        ),
    ]:
        state = "a" if "states" in bad["x"] else None
        out.append(
            {"registry": json.dumps(bad), "type": "x", "state": state, "error": reason}
        )
    return out


def ledger_cases():
    """CSV text an exporter writes → observations fid reads."""
    ok = [
        (
            "entity,age,correct\nq1,30d,true\nq2,0,false\n",
            [("q1", 30 * DAY, True, None), ("q2", 0.0, False, None)],
        ),
        (
            "Entity,Correct,Age,State\nq1,yes,6h,underway\nq2,N,90,moored\n",
            [("q1", 6 * 3600.0, True, "underway"), ("q2", 90.0, False, "moored")],
        ),
        (
            "entity,observed_at,checked_at,correct,note\n"
            "q1,2026-01-01T00:00:00Z,2026-01-31T00:00:00Z,1,ignored\n"
            "q2,2026-01-01T00:00:00+05:30,2026-01-01T00:00:00Z,0,\n",
            [("q1", 30 * DAY, True, None), ("q2", 5.5 * 3600, False, None)],
        ),
        (
            "entity,age,correct,state\nq1,1d,t,\nq2,2d,f,\n",
            [("q1", DAY, True, None), ("q2", 2 * DAY, False, None)],
        ),
    ]
    bad = [
        ("entity,correct\nq1,true\n", "no age column"),
        ("entity,age\nq1,1d\n", "no correct column"),
        ("age,correct\n1d,true\n", "no entity column"),
        (
            "entity,age,observed_at,checked_at,correct\nq1,1d,2026-01-01T00:00:00Z,2026-01-02T00:00:00Z,true\n",
            "both age and times",
        ),
        ("entity,age,correct\nq1,1d,maybe\n", "correct not a boolean"),
        ("entity,age,correct\n,1d,true\n", "empty entity"),
        ("entity,age,correct\nq1,-1d,true\n", "negative age"),
        (
            "entity,observed_at,checked_at,correct\nq1,2026-01-02T00:00:00Z,2026-01-01T00:00:00Z,true\n",
            "checked before observed",
        ),
        (
            "entity,observed_at,checked_at,correct\nq1,2026-01-01,2026-01-02,true\n",
            "dates without times",
        ),
    ]
    out = [
        {
            "csv": text,
            "observations": [
                {"entity": e, "age_seconds": a, "correct": c, "state": s}
                for e, a, c, s in obs
            ],
        }
        for text, obs in ok
    ]
    out += [{"csv": text, "error": reason} for text, reason in bad]
    return out


ENTITY_COLUMNS = [
    "type",
    "state",
    "entity",
    "baseline",
    "speed",
    "baseline_low",
    "baseline_high",
    "speed_low",
    "speed_high",
    "raw_baseline",
    "raw_speed",
    "checks",
]


def parse_entity_csv(text):
    """Parse and validate the per-entity CSV columns and numeric values."""
    try:
        rows = list(csv.DictReader(text.splitlines(), strict=True))
    except csv.Error as exc:
        raise ValueError("malformed CSV") from exc
    if not rows or rows[0] is None:
        raise ValueError("missing header or rows")
    columns = list(rows[0])
    if columns != ENTITY_COLUMNS:
        if [column.lower() for column in columns] == ENTITY_COLUMNS:
            raise ValueError("header columns must match exact names and order")
        missing = [column for column in ENTITY_COLUMNS if column not in columns]
        if missing:
            raise ValueError(f"missing required column '{missing[0]}'")
        extra = [column for column in columns if column not in ENTITY_COLUMNS]
        if extra:
            raise ValueError(f"unknown column '{extra[0]}'")
        raise ValueError("header columns must match exact names and order")
    parsed = []
    for row in rows:
        if None in row:
            raise ValueError("row has extra fields")
        item = dict(row)
        try:
            for field in ENTITY_COLUMNS[3:11]:
                item[field] = float(item[field])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"non-numeric value in {field}") from exc
        try:
            item["checks"] = int(item["checks"])
        except (TypeError, ValueError) as exc:
            raise ValueError("non-numeric value in checks") from exc
        if item["speed"] <= 0:
            raise ValueError("speed must be positive")
        if not 0 <= item["baseline"] <= 1:
            raise ValueError("baseline must be in [0, 1]")
        parsed.append(item)
    return parsed


def entity_csv_cases():
    header = ",".join(ENTITY_COLUMNS)
    row_a = "weather,underway,q1,0.2,1.5,0.1,0.3,1.2,1.8,0.18,1.4,12"
    row_b = "weather,moored,q2,0.1,0.8,0.05,0.15,0.6,1.0,0.12,0.9,8"
    good = f"{header}\n{row_a}\n{row_b}\n"
    cases = [
        ("two entity rows", good, None),
        (
            "header with different case",
            f"{header.upper()}\n{row_a}\n",
            "header columns must match exact names and order",
        ),
        (
            "missing checks column",
            f"{','.join(ENTITY_COLUMNS[:-1])}\n{','.join(row_a.split(',')[:-1])}\n",
            "missing required column 'checks'",
        ),
        (
            "extra unknown column",
            f"{header},note\n{row_a},ignored\n",
            "unknown column 'note'",
        ),
        (
            "non-numeric baseline",
            f"{header}\n{row_a.replace('0.2', 'invalid', 1)}\n",
            "non-numeric value in baseline",
        ),
        (
            "non-numeric speed",
            f"{header}\n{row_a.replace('1.5', 'invalid', 1)}\n",
            "non-numeric value in speed",
        ),
        (
            "non-positive speed",
            f"{header}\n{row_a.replace('1.5', '0', 1)}\n",
            "speed must be positive",
        ),
        (
            "baseline outside unit interval",
            f"{header}\n{row_a.replace('0.2', '1.1', 1)}\n",
            "baseline must be in [0, 1]",
        ),
        (
            "unterminated quoted field",
            f'{header}\n"weather,underway,q1,0.2,1.5,0.1,0.3,1.2,1.8,0.18,1.4,12\n',
            "malformed CSV",
        ),
    ]
    out = []
    for name, text, error in cases:
        case = {"name": name, "csv": text}
        try:
            case["rows"] = parse_entity_csv(text)
        except ValueError as exc:
            case["error"] = str(exc)
        else:
            assert error is None, name
        if error is not None:
            assert case["error"] == error, name
        out.append(case)
    return out


# ── example ledger ───────────────────────────────────────────────────────

LEDGER_TRUTH = {"s0": 0.95, "baseline": 0.30, "half_life_days": 30.0}


def write_ledger(path):
    """A synthetic re-verification export with known decay, in the format a store would write.

    For each age, the fraction of entities still correct follows the model
    exactly (rounded to whole entities), so `fid calibrate` should recover
    LEDGER_TRUTH closely.
    """
    s0, b, h = (
        LEDGER_TRUTH["s0"],
        LEDGER_TRUTH["baseline"],
        LEDGER_TRUTH["half_life_days"],
    )
    per_age = 200
    rows = ["claim_id,entity,observed_at,checked_at,correct,outcome"]
    n = 0
    for days in [0, 3, 7, 14, 21, 30, 45, 60, 90, 120, 180, 270, 365]:
        p = b + (s0 - b) * 0.5 ** (days / h)
        right = round(per_age * p)
        for i in range(per_age):
            n += 1
            # spread the correct ones across entity ids so both held-out halves see the curve
            correct = (i * 7919) % per_age < right
            observed = T0 + timedelta(hours=n % 24)
            checked = observed + timedelta(days=days)
            outcome = (
                "confirmed" if correct else ("superseded" if i % 2 else "rejected")
            )
            rows.append(
                ",".join(
                    [
                        f"c{n}",
                        f"company-{n:05d}",
                        observed.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        checked.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "true" if correct else "false",
                        outcome,
                    ]
                )
            )
    with open(path, "w") as f:
        f.write("\n".join(rows) + "\n")


# A PyPI-like release: 30% replaced within days, the rest over months
PACKAGE = {"share": 0.3, "half_life": "3d"}
DAY = 86400.0

FAST = [
    # name, fidelity, age, half_life, baseline, fast, echo[, shape]
    ("fresh", 1.0, 0.0, 80 * DAY, 0.1, PACKAGE, None),
    (
        "three days: the fast share half gone",
        1.0,
        3 * DAY,
        80 * DAY,
        0.1,
        PACKAGE,
        None,
    ),
    ("a year: only the slow clock", 0.97, 365 * DAY, 80 * DAY, 0.1, PACKAGE, None),
    (
        "zero share is plain decay",
        1.0,
        10 * DAY,
        80 * DAY,
        0.0,
        {"share": 0.0, "half_life": "3d"},
        None,
    ),
    (
        "whole share is the fast clock",
        1.0,
        10 * DAY,
        80 * DAY,
        0.0,
        {"share": 1.0, "half_life": "3d"},
        None,
    ),
    (
        "with an echo",
        1.0,
        24 * 3600.0,
        2.42 * 3600,
        0.13,
        {"share": 0.2, "half_life": "0.5h"},
        TEMPERATURE,
    ),
    ("shape: a moving ship, one minute", 1.0, 60.0, 180.0, 0.03, None, None, 3.0),
    ("shape: a moving ship, five minutes", 1.0, 300.0, 180.0, 0.03, None, None, 3.0),
    (
        "shape below 1: falls fast, lingers",
        0.98,
        10 * DAY,
        30 * DAY,
        0.0,
        None,
        None,
        0.5,
    ),
    (
        "shape with two clocks",
        1.0,
        240.0,
        480.0,
        0.02,
        {"share": 0.6, "half_life": "3m"},
        None,
        2.5,
    ),
    ("shape with an echo", 1.0, 24 * 3600.0, 2.42 * 3600, 0.13, None, TEMPERATURE, 1.7),
]

FAST_TTL = [
    # name, fidelity, half_life, baseline, floor, fast, echo
    ("package to 0.9", 1.0, 80 * DAY, 0.1, 0.9, PACKAGE, None),
    ("package to 0.5", 1.0, 80 * DAY, 0.1, 0.5, PACKAGE, None),
    ("floor under the baseline", 1.0, 80 * DAY, 0.1, 0.05, PACKAGE, None),
    ("already below", 0.8, 80 * DAY, 0.1, 0.9, PACKAGE, None),
    (
        "with an echo",
        1.0,
        2.42 * 3600,
        0.13,
        0.5,
        {"share": 0.2, "half_life": "0.5h"},
        TEMPERATURE,
    ),
    ("shape: a moving ship to 0.9", 1.0, 180.0, 0.03, 0.9, None, None, 3.0),
    ("shape below 1 to 0.5", 0.98, 30 * DAY, 0.0, 0.5, None, None, 0.5),
    (
        "shape with two clocks to 0.7",
        1.0,
        480.0,
        0.02,
        0.7,
        {"share": 0.6, "half_life": "3m"},
        None,
        2.5,
    ),
]

SHAPE_ERRORS = [
    (0.0, 3600.0, "zero shape"),
    (-1.0, 3600.0, "negative shape"),
    (11.0, 3600.0, "shape above 10"),
    (2.0, None, "no finite half-life"),
]

FAST_ERRORS = [
    ({"share": 1.5, "half_life": "3d"}, 80 * DAY, "share above 1"),
    ({"share": -0.1, "half_life": "3d"}, 80 * DAY, "negative share"),
    ({"share": 0.3, "half_life": "infinite"}, 80 * DAY, "infinite fast half-life"),
    ({"share": 0.3, "half_life": "90d"}, 80 * DAY, "fast half-life not shorter"),
    ({"share": 0.3, "half_life": "3d"}, None, "no finite half-life"),
]

SCHEDULE = [
    # name, fidelity, half_life, baseline, price, fast, echo
    ("one day half-life, cheap re-checks", 1.0, DAY, 0.1, 1e-4, None, None),
    ("one day half-life, dear re-checks", 1.0, DAY, 0.1, 1e-2, None, None),
    ("too dear: never", 1.0, DAY, 0.1, 100.0, None, None),
    ("two clocks", 1.0, 80 * DAY, 0.1, 1e-3, PACKAGE, None),
    ("source below 1", 0.95, 7 * DAY, 0.0, 1e-3, None, None),
    ("temperature with its echo", 1.0, 2.42 * 3600, 0.13, 1e-3, None, TEMPERATURE),
    ("a moving ship, shape 3", 1.0, 180.0, 0.03, 1e-4, None, None, 3.0),
    (
        "shape with two clocks",
        1.0,
        480.0,
        0.02,
        1e-4,
        {"share": 0.6, "half_life": "3m"},
        None,
        2.5,
    ),
]

STALENESS = [
    # name, fidelity, half_life, baseline, target, fast, echo
    ("one day half-life, 5%", 1.0, DAY, 0.1, 0.05, None, None),
    ("two clocks, 5%", 1.0, 80 * DAY, 0.1, 0.05, PACKAGE, None),
    ("two clocks, 20%", 0.99, 80 * DAY, 0.1, 0.20, PACKAGE, None),
    ("baseline already under the target: never", 1.0, DAY, 0.9, 0.2, None, None),
    ("a moving ship, shape 3, 5%", 1.0, 180.0, 0.03, 0.05, None, None, 3.0),
]


def recheck_envelope(f, half_life, baseline, fast=None, echo=None, shape=None):
    """An envelope whose source fidelity and curve give recheck_at its inputs."""
    extra = {"source_fidelity": f}
    for name, value in (("fast", fast), ("echo", echo), ("shape", shape)):
        if value is not None:
            extra[name] = value
    return envelope(
        {"reading": 42},
        "instrument",
        "infinite" if half_life is None else f"{half_life}s",
        baseline=baseline,
        **extra,
    )


def recheck_at_case(
    name, stamped, price=None, staleness=None, floor=None, error=None, exact=False
):
    """Apply the draft's Re-check time operation to a complete envelope."""
    case = {
        "name": name,
        "artifact_json": json.dumps(stamped, ensure_ascii=False),
        "price": price,
        "staleness": staleness,
        "floor": floor,
    }
    if error is not None:
        case["error"] = error
        return case

    env = stamped["fid"]
    measured = datetime.fromisoformat(env["measured_at"].replace("Z", "+00:00"))
    source = envelope_source(env["source_class"], env.get("source_fidelity"))
    if not_understood(env) is not None or source is None or env["half_life"] is None:
        case["recheck_at"] = "unknown"
        return case

    hl = parse_half_life(env["half_life"])
    noise = [t["noise"] for t in env["transforms"]]
    f = fidelity(source, 0.0, None, noise, 0.0)
    baseline = env.get("baseline") or 0.0
    fast, echo, shape = env.get("fast"), env.get("echo"), env.get("shape")
    no_decay = hl is None and echo is None
    cost = None
    if price is not None:
        if no_decay:
            interval, cost = None, 1 - min(max(baseline, 0.0), max(f, 0.0))
        else:
            interval, cost = best_interval(f, hl, baseline, price, fast, echo, shape)
    elif no_decay:
        interval = None
    else:
        interval = interval_for_staleness(f, hl, baseline, staleness, fast, echo, shape)

    ttl = None
    if floor is not None:
        if fast is not None or shape is not None:
            ttl = curve_time_to_floor(f, hl, baseline, floor, fast, echo, shape)
        elif echo is not None:
            ttl = echo_time_to_floor(f, hl, baseline, floor, echo)
        else:
            ttl = time_to_floor(f, hl, baseline, floor)
    capped = ttl is not None and (interval is None or ttl < interval)
    seconds = ttl if capped else interval
    case["exact"] = capped or exact
    if seconds is None:
        case["recheck_at"] = "never"
    else:
        ms = math.floor(seconds * 1000 + 0.5)
        case["recheck_at"] = rfc3339(measured + timedelta(milliseconds=ms))
        if not case["exact"]:
            case["seconds"] = interval
            if price is not None:
                case["cost"] = cost
    return case


def recheck_at_cases():
    """Envelope-level recheck_at results, bounds, unknowns and malformed inputs."""
    out = []
    for case in SCHEDULE:
        n, f, h, b, price, fast, echo, shape = (
            case if len(case) == 8 else case + (None,)
        )
        out.append(
            recheck_at_case(
                n, recheck_envelope(f, h, b, fast, echo, shape), price=price
            )
        )
    for case in STALENESS:
        n, f, h, b, target, fast, echo, shape = (
            case if len(case) == 8 else case + (None,)
        )
        out.append(
            recheck_at_case(
                n,
                recheck_envelope(f, h, b, fast, echo, shape),
                staleness=target,
            )
        )

    ordinary = recheck_envelope(1.0, DAY, 0.1)
    out += [
        recheck_at_case(
            "price: floor caps the interval", ordinary, price=1e-2, floor=0.99
        ),
        recheck_at_case(
            "price: a later floor does not cap", ordinary, price=1e-2, floor=0.2
        ),
        recheck_at_case(
            "price: never is still capped by a floor",
            ordinary,
            price=100.0,
            floor=0.5,
        ),
        recheck_at_case(
            "price: the one-second lower bound",
            ordinary,
            price=1e-11,
            exact=True,
        ),
        recheck_at_case(
            "no decay: never",
            recheck_envelope(0.9, None, 0.1),
            price=1e-3,
        ),
        recheck_at_case(
            "no decay: a floor cannot make it finite",
            recheck_envelope(0.9, None, 0.1),
            price=1e-3,
            floor=0.5,
        ),
        recheck_at_case(
            "already below the floor: recheck at measurement",
            recheck_envelope(0.25, 7 * DAY, 0.0),
            price=1e-3,
            floor=0.5,
        ),
        recheck_at_case(
            "exactly at the floor: recheck at measurement",
            recheck_envelope(0.5, 7 * DAY, 0.0),
            price=1e-3,
            floor=0.5,
        ),
        recheck_at_case("staleness 1: never", ordinary, staleness=1.0),
        recheck_at_case(
            "source class and transforms feed the floor cap",
            envelope(
                {"reading": 42},
                "instrument",
                "1d",
                transforms=[("clean", 0.1)],
            ),
            price=100.0,
            floor=0.5,
        ),
        recheck_at_case(
            "unknown source: unknown",
            envelope(
                {"reading": 42},
                "unknown",
                "1d",
                version="0.3",
                source_fidelity=1.0,
            ),
            price=1e-3,
        ),
        recheck_at_case(
            "null half-life: unknown",
            envelope({"reading": 42}, "instrument", None),
            price=1e-3,
        ),
        recheck_at_case(
            "not understood: unknown",
            envelope(
                {"reading": 42},
                "instrument",
                "1d",
                version="1.1",
                source_fidelity=1.0,
            ),
            price=1e-3,
        ),
    ]
    bad_integrity = recheck_envelope(1.0, DAY, 0.1)
    bad_integrity["fid"]["integrity"] = "sha256:" + "0" * 64
    out.append(
        recheck_at_case(
            "integrity does not affect the schedule", bad_integrity, price=1e-2
        )
    )

    for price in (0.0, -1e-3, "inf", "nan"):
        out.append(
            recheck_at_case(
                f"malformed price: {price}",
                ordinary,
                price=price,
                error="price must be finite and positive",
            )
        )
    for target in (-0.1, 1.1, "nan"):
        out.append(
            recheck_at_case(
                f"malformed staleness: {target}",
                ordinary,
                staleness=target,
                error="staleness target must be in [0, 1]",
            )
        )
    out.append(
        recheck_at_case(
            "staleness below a fresh fact's staleness",
            recheck_envelope(0.9, DAY, 0.1),
            staleness=0.05,
            error="target is below 1 - f",
        )
    )
    return out


def temporal_cases():
    """Echo returns compose with every shape and a fast share (draft, Temporal factor)."""
    half_life = 2.42 * 3600
    fast = {"share": 0.2, "half_life": "0.5h"}
    shapes = (("default", None), ("below 1", 0.5), ("above 1", 1.7))
    clocks = (("one clock", None), ("a fast share", fast))
    ages = (("between returns", 12 * 3600.0), ("at the first return", 24 * 3600.0))
    out = []
    for shape_name, shape in shapes:
        for clock_name, fa in clocks:
            for age_name, age in ages:
                out.append(
                    {
                        "name": f"echo, {shape_name} shape, {clock_name}, {age_name}",
                        "fidelity_at_measurement": 1.0,
                        "age_seconds": age,
                        "half_life_seconds": half_life,
                        "baseline": 0.13,
                        "fast": fa,
                        "echo": TEMPERATURE,
                        "shape": shape,
                        "fidelity": curve_fidelity(
                            1.0, age, half_life, 0.13, fa, TEMPERATURE, shape
                        ),
                    }
                )
    return out


def bounded_scoring_cases():
    """Echo sums and searches stop at the draft's bounds (draft, Security).

    Every out-of-bounds case has an in-bounds control. The time-to-floor
    controls cross midway between very narrow echo returns, so the first
    crossing is the plain curve's half-life. At and beyond 10,000 periods,
    fidelity has not fallen below the floor inside the search interval.
    """
    window = {"period": "100s", "strength": 100.0, "width": "1s", "fade": "infinite"}

    def score(name, age):
        return {
            "name": name,
            "operation": "fidelity",
            "source": 1.0,
            "age_seconds": age,
            "half_life_seconds": 0.001,
            "noise": [],
            "baseline": 0.0,
            "echo": window,
            "fidelity": echo_fidelity(1.0, age, 0.001, [], 0.0, window),
        }

    narrow = {
        "period": "0.1s",
        "strength": 0.1,
        "width": "0.000001s",
        "fade": "infinite",
    }
    end = 10_000 * parse_duration(narrow["period"])

    def time_to_floor_case(name, half_life):
        return {
            "name": name,
            "operation": "time_to_floor",
            "fidelity": 1.0,
            "half_life_seconds": half_life,
            "baseline": 0.0,
            "floor": 0.5,
            "echo": narrow,
            "seconds": half_life if half_life < end else None,
        }

    out = []
    for name, control_name, outside, control in (
        (
            "age just beyond 30 widths after a return",
            "age exactly 30 widths after a return",
            130.001,
            130.0,
        ),
        (
            "age just beyond 30 widths before a return",
            "age exactly 30 widths before a return",
            69.999,
            70.0,
        ),
    ):
        case = score(f"echo sum: {name}", outside)
        case["control"] = score(f"echo sum: {control_name}", control)
        out.append(case)

    control = time_to_floor_case(
        "time to floor finds a crossing within 10,000 periods", end - 0.45
    )
    for name, half_life in (
        ("time to floor stops with the crossing at 10,000 periods", end),
        ("time to floor stops before a crossing beyond 10,000 periods", end + 0.55),
    ):
        case = time_to_floor_case(name, half_life)
        case["control"] = copy.deepcopy(control)
        out.append(case)
    return out


# The draft sections (spec/draft-kumar-fid-00.md anchors) each group of vectors tests
GROUP_SECTIONS = {
    "parse_duration": ["durations"],
    "parse_half_life": ["half-lives"],
    "source_fidelity": ["source-classes"],
    "fidelity": ["at-measurement", "temporal", "fidelity", "tolerances"],
    "time_to_floor": ["time-to-floor", "tolerances"],
    "echo": ["temporal", "fidelity", "tolerances"],
    "echo_time_to_floor": ["time-to-floor", "tolerances"],
    "echo_errors": ["temporal"],
    "fast": ["temporal", "fidelity", "tolerances"],
    "fast_time_to_floor": ["time-to-floor", "tolerances"],
    "fast_errors": ["temporal"],
    "shape_errors": ["temporal"],
    "temporal": ["temporal", "fidelity", "tolerances"],
    "schedule": ["staleness", "tolerances"],
    "staleness_target": ["staleness", "tolerances"],
    "integrity": ["integrity", "legacy-canonical"],
    "integrity_jcs": ["integrity"],
    "writer_errors": ["structure", "stamping"],
    "reader_errors": ["structure"],
    "number_errors": ["numbers"],
    "field_errors": ["envelope-fields"],
    "recheck_at": ["recheck"],
    "derived_stamps": ["stamping"],
    "timestamp_rounding": ["timestamps"],
    "bounded_scoring": ["security"],
    "envelope": ["structure", "envelope-fields", "timestamps", "check", "expiry"],
    "ledger_csv": ["ledger"],
    "entity_csv": ["entity-curves"],
    "registry": ["half-life-registry"],
}

# Envelope vectors that also test another section, by name
ENVELOPE_SECTIONS = {
    "null half-life: decay unknown": ["half-lives"],
    "infinite half-life never decays": ["half-lives"],
    "version 1.0: JCS integrity": ["integrity", "versioning"],
    "version 1.0 hashed the legacy way does not verify": ["integrity"],
    "version 1.0 with ext: ignored": ["versioning"],
    "ext in a 0.4 envelope: not understood": ["versioning"],
    "newer minor version: not understood": ["versioning"],
    "unknown major version: not understood": ["versioning"],
    "malformed version: not understood": ["versioning"],
    "unknown member: not understood": ["versioning"],
    "unknown member inside echo: not understood": ["versioning"],
    "member newer than its version: not understood": ["versioning"],
    "unknown member in a transform step: not understood": ["versioning"],
    "transform chain": ["at-measurement"],
    "conditioned transform": ["at-measurement"],
    "exactly at the floor is SIGNAL": ["time-to-floor"],
    "unknown source": ["source-classes"],
    "content changed since stamp": ["integrity"],
    "clock skew: now before measured_at": ["timestamps"],
    "version 0.1 envelope (no baseline field)": ["versioning"],
    "measured source fidelity replaces the class constant": ["source-classes"],
    "measured source fidelity, unknown class stays unknown": ["source-classes"],
}

# Vectors that encode fid 0.4's behaviour where the draft says otherwise: the issue that changes them
DEVIATIONS = {}


def tag(vectors):
    """Give every vector the draft sections it tests, and mark known deviations."""
    for group, sections in GROUP_SECTIONS.items():
        for v in vectors[group]:
            name = v.get("name", "")
            v["sections"] = sections + [
                s for s in ENVELOPE_SECTIONS.get(name, []) if s not in sections
            ]
            if name in DEVIATIONS:
                v["deviation_issue"] = DEVIATIONS[name]
    vectors["ledger_example"]["sections"] = ["calibrator"]
    names = {v.get("name") for g in GROUP_SECTIONS for v in vectors[g]}
    missing = (set(ENVELOPE_SECTIONS) | set(DEVIATIONS)) - names
    if missing:
        raise SystemExit(f"tagged names with no vector: {sorted(missing)}")
    return vectors


def main():
    vectors = {
        "fid_conformance": "1",
        "spec": "spec/draft-kumar-fid-00.md",
        "tolerance": 1e-9,
        "parse_duration": duration_cases(),
        "parse_half_life": half_life_cases(),
        "source_fidelity": source_cases(),
        "fidelity": [
            {
                "name": n,
                "source": s,
                "age_seconds": a,
                "half_life_seconds": h,
                "noise": z,
                "baseline": b,
                "fidelity": fidelity(s, a, h, z, b),
            }
            for n, s, a, h, z, b in FIDELITY
        ],
        "time_to_floor": [
            {
                "name": n,
                "fidelity": f,
                "half_life_seconds": h,
                "baseline": b,
                "floor": fl,
                "seconds": time_to_floor(f, h, b, fl),
            }
            for n, f, h, b, fl in TTL
        ],
        "echo": [
            {
                "name": n,
                "source": s,
                "age_seconds": a,
                "half_life_seconds": h,
                "noise": z,
                "baseline": b,
                "echo": e,
                "fidelity": echo_fidelity(s, a, h, z, b, e),
            }
            for n, s, a, h, z, b, e in ECHO
        ],
        "echo_time_to_floor": [
            {
                "name": n,
                "fidelity": f,
                "half_life_seconds": h,
                "baseline": b,
                "floor": fl,
                "echo": e,
                "seconds": echo_time_to_floor(f, h, b, fl, e),
            }
            for n, f, h, b, fl, e in ECHO_TTL
        ],
        "echo_errors": [{"echo": e, "error": reason} for e, reason in ECHO_ERRORS],
        "fast": [
            {
                "name": n,
                "fidelity_at_measurement": f,
                "age_seconds": a,
                "half_life_seconds": h,
                "baseline": b,
                "fast": fa,
                "echo": e,
                "shape": k,
                "fidelity": curve_fidelity(f, a, h, b, fa, e, k),
            }
            for n, f, a, h, b, fa, e, k in (
                c if len(c) == 8 else c + (None,) for c in FAST
            )
        ],
        "fast_time_to_floor": [
            {
                "name": n,
                "fidelity": f,
                "half_life_seconds": h,
                "baseline": b,
                "floor": fl,
                "fast": fa,
                "echo": e,
                "shape": k,
                "seconds": curve_time_to_floor(f, h, b, fl, fa, e, k),
            }
            for n, f, h, b, fl, fa, e, k in (
                c if len(c) == 8 else c + (None,) for c in FAST_TTL
            )
        ],
        "fast_errors": [
            {"fast": fa, "half_life_seconds": h, "error": reason}
            for fa, h, reason in FAST_ERRORS
        ],
        "shape_errors": [
            {"shape": k, "half_life_seconds": h, "error": reason}
            for k, h, reason in SHAPE_ERRORS
        ],
        "temporal": temporal_cases(),
        "schedule": [
            dict(
                zip(
                    (
                        "name",
                        "fidelity",
                        "half_life_seconds",
                        "baseline",
                        "price",
                        "fast",
                        "echo",
                        "shape",
                    ),
                    case,
                ),
                **dict(zip(("seconds", "cost"), best_interval(*case[1:]))),
            )
            for case in (c if len(c) == 8 else c + (None,) for c in SCHEDULE)
        ],
        "staleness_target": [
            {
                "name": n,
                "fidelity": f,
                "half_life_seconds": h,
                "baseline": b,
                "target": t,
                "fast": fa,
                "echo": e,
                "shape": k,
                "seconds": interval_for_staleness(f, h, b, t, fa, e, k),
            }
            for n, f, h, b, t, fa, e, k in (
                c if len(c) == 8 else c + (None,) for c in STALENESS
            )
        ],
        "integrity": integrity_cases(),
        "integrity_jcs": jcs_cases(),
        "writer_errors": writer_error_cases(),
        "reader_errors": reader_error_cases(),
        "number_errors": number_error_cases(),
        "field_errors": field_error_cases(),
        "recheck_at": recheck_at_cases(),
        "derived_stamps": derived_stamp_cases(),
        "timestamp_rounding": timestamp_rounding_cases(),
        "bounded_scoring": bounded_scoring_cases(),
        "envelope": envelope_cases(),
        "ledger_csv": ledger_cases(),
        "entity_csv": entity_csv_cases(),
        "registry": registry_cases(),
        "ledger_example": {
            "file": "conformance/ledger-example.csv",
            "type": "company_ceo",
            "truth": LEDGER_TRUTH,
            "half_life_within": 0.10,
            "baseline_within": 0.05,
        },
    }
    tag(vectors)
    untagged = [
        g
        for g, v in vectors.items()
        if isinstance(v, list) and any(not c.get("sections") for c in v)
    ]
    if untagged:
        raise SystemExit(
            f"vectors without a draft section: {untagged}; add them to GROUP_SECTIONS"
        )
    with open(os.path.join(HERE, "vectors.json"), "w") as f:
        json.dump(vectors, f, indent=1, ensure_ascii=False)
        f.write("\n")
    write_ledger(os.path.join(HERE, "ledger-example.csv"))


if __name__ == "__main__":
    main()
