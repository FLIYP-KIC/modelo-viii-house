#!/usr/bin/env python3
"""The existing houses behind the lot for S15 step 3 (D047): building footprints from the survey's OpenStreetMap answer
(2026-11-27, kept outside the repository), turned into house metres and written to assets/site/existing-houses.json.

    python3 -I scripts/site_existing_import.py <survey answer, pin-relative> [--output assets/site/existing-houses.json]

The input is the survey's list of features with "kind" and "pts" in metres east and north of the pin (EPSG:32161, the
same grid as the lidar heights). Only footprints are kept, rounded to 0.1 m, inside the 1 m ground (a margin from its
edge) and clear of the graded strip (its lots, street and rear walls, and the blend past its ends); OpenStreetMap's ids,
tags and every coordinate stay out, as the owner asked for the pin (D045, D047). The file credits
"© OpenStreetMap contributors" (ODbL).
"""
import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_detail as sd  # noqa: E402

OUTPUT = "assets/site/existing-houses.json"
EDGE_MARGIN_M = 5.0     # from the ground's outer edge
STRIP_MARGIN_M = 0.5    # from the graded strip's rear walls
MIN_AREA_M2 = 12.0      # sheds and slivers are left out


def to_house(layout, east, north):
    """A point given in metres east and north of the pin, in house metres: the inverse of Terrain.window_point's turn."""
    bearing = math.radians(layout["grid_bearing_deg"])
    cos, sin = math.cos(bearing), math.sin(bearing)
    a, c = east * cos - north * sin, east * sin + north * cos
    pin_x, pin_y = layout["pin_in_house_m"]
    return pin_x - a, pin_y - c


def footprint(layout, points):
    """The ring in house metres, counter-clockwise from above, without its closing point; None if degenerate."""
    ring = [tuple(round(v, 1) + 0.0 for v in to_house(layout, e, n)) for e, n in points]
    if len(ring) > 1 and ring[0] == ring[-1]:
        ring.pop()
    ring = [p for i, p in enumerate(ring) if p != ring[i - 1]]
    if len(ring) < 3:
        return None
    if sd.signed_area(ring) < 0:
        ring.reverse()
    return ring


def strip_box(site):
    """(x0, x1, y0, y1) of the graded strip: every lot, the street and both rear walls, and the blend past the ends."""
    layout = site["layout"]
    x0, x1 = sd.lots_x_range(layout)
    (far0, _), (_, near1) = sorted(sd.rear_walls(layout))
    reach = layout["blend_m"] + STRIP_MARGIN_M
    return x0 - reach, x1 + reach, far0 - STRIP_MARGIN_M, near1 + STRIP_MARGIN_M


def keep(ring, ground, strip):
    gx0, gx1, gy0, gy1 = ground
    sx0, sx1, sy0, sy1 = strip
    inside_ground = all(gx0 + EDGE_MARGIN_M <= x <= gx1 - EDGE_MARGIN_M and gy0 + EDGE_MARGIN_M <= y <= gy1 - EDGE_MARGIN_M
                        for x, y in ring)
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    clear_of_strip = max(xs) < sx0 or min(xs) > sx1 or max(ys) < sy0 or min(ys) > sy1
    return inside_ground and clear_of_strip and sd.signed_area(ring) >= MIN_AREA_M2


def convert(site, features):
    layout = site["layout"]
    xs, ys = sd.ground_lines(site)
    ground, strip = (xs[0], xs[-1], ys[0], ys[-1]), strip_box(site)
    counts = {"buildings": 0, "kept": 0, "outside_ground": 0, "in_graded_strip": 0, "small_or_degenerate": 0}
    kept = []
    for feature in features:
        if feature.get("kind") != "building":
            continue
        counts["buildings"] += 1
        ring = footprint(layout, feature["pts"])
        if ring is None or sd.signed_area(ring) < MIN_AREA_M2:
            counts["small_or_degenerate"] += 1
        elif keep(ring, ground, strip):
            kept.append(ring)
        elif keep(ring, ground, (math.inf, -math.inf, math.inf, -math.inf)):
            counts["in_graded_strip"] += 1
        else:
            counts["outside_ground"] += 1
    kept.sort(key=lambda r: (round(sum(p[1] for p in r) / len(r), 1), round(sum(p[0] for p in r) / len(r), 1)))
    counts["kept"] = len(kept)
    return kept, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("source", help="the survey's pin-relative OpenStreetMap answer (outside the repository)")
    parser.add_argument("--output", default=OUTPUT)
    args = parser.parse_args()
    site = sd.load_site()
    features = json.loads(Path(args.source).expanduser().read_text(encoding="utf-8"))
    footprints, counts = convert(site, features)
    record = {"scope": "S15 step 3 (D047): the existing houses behind the lot, as footprints in house metres",
              "source": "OpenStreetMap, the S15 survey's one Overpass query (2026-11-27, 350 m around the pin)",
              "credit": "© OpenStreetMap contributors",
              "licence": "ODbL 1.0 (openstreetmap.org/copyright): the footprints are derived data; credit OpenStreetMap",
              "frame": "house metres (site.json layout); no coordinates, ids or tags kept",
              "selection": {"edge_margin_m": EDGE_MARGIN_M, "strip_margin_m": STRIP_MARGIN_M, "min_area_m2": MIN_AREA_M2},
              "counts": counts, "footprints": footprints}
    sd.write_text_whole(sd.ROOT / args.output, json.dumps(record, indent=1) + "\n")
    print(f"WROTE {args.output}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
