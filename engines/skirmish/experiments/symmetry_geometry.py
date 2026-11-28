"""Compare compiled v5 workshop sight tables to exact centi-unit closed cylinders."""

import argparse
from collections import Counter
import json
from pathlib import Path

from engine import Game


RELEASE_RANGES = {
    "v5_fit": (170100, 9),
    "v5_calibration": (180100, 6),
    "v5_reserved": (190100, 24),
    "regular_calibration": (880000, 24),
    "regular_reserved": (890000, 48),
    "external_fit": (710000, 9),
    "external_reserved": (720000, 16),
    "external_tier_crossplay": (980100, 20),
    "draw_diagnosis": (286100, 12),
    "aim_diagnostic": (314100, 24),
    "performance_fixture": (402910, 2),
}
BAND = (
    1e-12  # squared model units, triggers an exact check; never enlarged into a radius.
)


def centi(x):
    scaled = round(100 * x)
    assert abs(x - scaled / 100) < 1e-12
    return scaled


def clearance(a, b, p):
    """Exact sign of closest horizontal distance² minus radius² within the z slab."""
    ax, ay, az = a
    bx, by, bz = b
    px, py, r = p
    if az == 100 and bz == 100:
        return None
    dx, dy = bx - ax, by - ay
    norm = dx * dx + dy * dy
    dot = (px - ax) * dx + (py - ay) * dy
    low, high = (52 if az == 100 else 0), (48 if bz == 100 else 100)
    if not norm or 100 * dot < low * norm:
        t, den = low, 100
    elif 100 * dot > high * norm:
        t, den = high, 100
    else:
        t, den = dot, norm
    return (
        ((ax - px) * den + dx * t) ** 2
        + ((ay - py) * den + dy * t) ** 2
        - (r * den) ** 2
    )


def float_gap(a, b, p):
    ax, ay, az = a
    bx, by, bz = b
    px, py, r = p
    if az == bz == 1:
        return None
    dx, dy = bx - ax, by - ay
    norm = dx * dx + dy * dy
    low, high = (0.52 if az == 1 else 0), (0.48 if bz == 1 else 1)
    t = max(low, min(high, ((px - ax) * dx + (py - ay) * dy) / norm)) if norm else low
    return (ax + t * dx - px) ** 2 + (ay + t * dy - py) ** 2 - r * r


def compare(arena, stats):
    m = Game(arena, 0, rules_version=5).map
    coords = {n: tuple(v[k] for k in "xyz") for n, v in m.nodes.items()}
    coords_i = {n: tuple(map(centi, point)) for n, point in coords.items()}
    pillars = [tuple(p[k] for k in ("x", "y", "radius")) for p in m.pillars]
    integer_pillars = [tuple(map(centi, p)) for p in pillars]
    issues = []
    for a, start in coords_i.items():
        for b, end in coords_i.items():
            if a == b:
                continue
            d2 = sum((u - v) ** 2 for u, v in zip(start, end))
            if d2 > 500**2:
                assert b not in m.hit[a] and (a, b) not in m.long_range
                continue
            stats["within_range_directed_pairs"] += 1
            exact_hit = False
            fallback_hit = False
            tolerant_hit = False
            for p, q in zip(pillars, integer_pillars):
                gap = clearance(start, end, q)
                if gap is None:
                    continue
                approximate = float_gap(coords[a], coords[b], p)
                stats["cylinder_comparisons"] += 1
                stats["fallback_calls"] += abs(approximate) <= BAND
                stats["exact_tangent_comparisons"] += gap == 0
                exact_hit |= gap <= 0
                fallback_hit |= (
                    gap <= 0 if abs(approximate) <= BAND else approximate <= 0
                )
                tolerant_hit |= approximate <= BAND
            stats["banded_fallback_vs_exact_ray_differences"] += (
                exact_hit != fallback_hit
            )
            stats["inflated_tolerance_vs_exact_ray_differences"] += (
                exact_hit != tolerant_hit
            )
            target = (
                None if exact_hit else 4 - int(d2 <= 250**2) + int(m.nodes[b]["cover"])
            )
            if m.hit[a].get(b) != target or ((a, b) in m.long_range) != (
                target is not None and d2 > 250**2
            ):
                issues.append(
                    {"from": a, "to": b, "current": m.hit[a].get(b), "exact": target}
                )
    return issues


def audit(workshop_version=1):
    groups = {
        name: [f"workshop-v{workshop_version}-{s}" for s in range(first, first + count)]
        for name, (first, count) in RELEASE_RANGES.items()
    }
    groups.update(
        named=[
            "demo",
            "foundry",
            "conduit",
            "switchyard",
            "relay",
            "spillway",
            "cistern",
            "hoist",
        ],
        fresh=[f"workshop-v{workshop_version}-{s}" for s in range(511000, 515096)],
    )
    report = {}
    for name, maps in groups.items():
        counts = Counter()
        differences = {}
        for m in maps:
            rows = compare(m, counts)
            if rows:
                differences[m] = rows
        report[name] = {"maps": len(maps), "differences": differences, **counts}
    return {
        "workshop_version": workshop_version,
        "band_squared_model_units": BAND,
        "groups": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("symmetry-geometry-v5.json"),
    )
    parser.add_argument("--workshop-version", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(audit(args.workshop_version), indent=2, sort_keys=True) + "\n"
    )
