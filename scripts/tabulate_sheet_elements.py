#!/usr/bin/env python3
"""Tabulate the visible E/P/M and roof-drainage elements for S06 to place (plan session S05b).

Reads the page dumps written by scripts/extract_pdf_vectors.swift for A-1, A-2, P-1, M-1, E-1
and E-2, re-checks that each engineer plan still registers on A-1, detects the drawn symbols and
adds the items read by eye from gridded crops. Writes evidence/v3/element-positions.json.
Positions are model metres (+X left to right on A-1, +Y front to rear) at the diagrammatic
sheets' +/-5 cm tolerance; every element carries a `per <sheet>` label. Standard library only.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PDF = "assets/plans/Modelo VIII PDF - Santa Isabel.pdf"
FT = 0.3048
PT_PER_FT = 18
FRONT_Y = 541.24  # A-1 slab front in bottom-origin points (top 1186.76 in plan-vectors.json)
ORIGIN_X = {"GF": 555.2, "UF": 1290.92, "RF": 0.0}
SHEETS = {"A-1": 2, "A-2": 3, "P-1": 9, "M-1": 12, "E-1": 13, "E-2": 14}
# Translation of each plan relative to A-1, in PDF points. Floor plans were found by
# cross-correlating the wall linework with A-1 and are re-verified below; the A-2 and M-1 roof
# plans have no walls, so they are anchored on their outer roof lines (left edge x, rear edge y).
OFFSETS = {
    ("E-1", "GF"): (-311.4, 0.16), ("E-1", "UF"): (-311.4, 0.16),
    ("E-2", "GF"): (-311.4, 0.16), ("E-2", "UF"): (-311.4, 0.16),
    ("P-1", "GF"): (73.2, 60.72), ("P-1", "UF"): (73.2, 60.72),
    ("M-1", "GF"): (-369.24, -73.89), ("M-1", "UF"): (-480.93, -102.6),
    ("A-2", "RF"): (864.68, 1344.52 - 15.978 / FT * PT_PER_FT - FRONT_Y),
    ("M-1", "RF"): (1359.68, 1381.57 - 15.978 / FT * PT_PER_FT - FRONT_Y),
}
# Roof-plan anchors: outer side lines (x, minimum segment length) and the outer rear line (y).
ROOF_LINES = {"A-2": ([(864.68, 380), (1317.68, 380)], 1344.52), "M-1": ([(1359.68, 380), (1809.68, 380)], 1381.57)}
TEMPLATE_BOX = {"GF": (540, 525, 1025, 1500), "UF": (1275, 525, 1765, 1500)}
TOLERANCE_M = 0.05

# Room zones in model metres, first match wins. The open ground floor is split between A-1's
# room labels (living front-left, dining rear-left, kitchen front-right, family rear-right), so
# items on those boundaries are approximate. Anything outside the zones is "Exterior".
ROOMS = {
    "GF": [
        ("Porch (1)", 0.0, 4.267, 1.268, 5.944), ("Half bath (6)", 2.03, 6.248, 3.404, 7.62),
        ("Storage closet (8)", 4.621, 6.248, 6.882, 7.545), ("Stair (17)", 4.621, 7.545, 7.518, 8.636),
        ("Stair (17)", 6.882, 6.248, 7.518, 7.545), ("Carport (7)", 1.268, 0.0, 7.671, 6.096),
        ("Kitchen (5)", 4.468, 8.636, 7.518, 11.765), ("Family room (4)", 3.48, 11.765, 7.518, 14.986),
        ("Dining room (3)", 0.152, 11.0, 3.48, 14.986), ("Living room (2)", 0.152, 5.944, 4.621, 11.765),
    ],
    "UF": [
        ("Bedroom 2 (10)", 0.152, 12.015, 3.404, 15.673), ("Bedroom 1 (9)", 3.556, 12.625, 7.518, 15.673),
        ("Bedroom 1 (9)", 3.556, 12.015, 4.369, 12.625), ("Bedroom 3 (11)", 0.152, 6.096, 1.27, 6.452),
        ("Closet (19)", 4.47, 12.015, 7.518, 12.625), ("Laundry (14)", 4.572, 10.388, 7.518, 11.914),
        ("Bathroom (15)", 4.572, 8.762, 7.518, 10.286), ("Walk-in closet (13), bedroom 2", 0.152, 10.16, 1.88, 11.914),
        ("Linen closet", 1.981, 10.16, 2.591, 11.914), ("Stair (17)", 4.572, 6.527, 7.518, 8.61),
        ("Bedroom 3 (11)", 0.152, 6.452, 3.404, 10.058), ("Walk-in closet (13), bedroom 3", 1.422, 4.775, 3.404, 6.452),
        ("Master walk-in closet", 4.572, 4.775, 7.518, 6.374), ("Master bathroom (16)", 1.422, 0.457, 3.048, 4.623),
        ("Master bedroom (12)", 3.15, 0.762, 7.518, 4.623), ("Hall (18)", 2.591, 4.775, 4.572, 12.015),
    ],
    "RF": [("Roof", 0.0, -0.152, 7.671, 15.978)],
}

# E-1 lights drawn against a wall; every other light outlet is a ceiling outlet.
WALL_LIGHTS = {
    ("GF", 3.02, 6.46): "above the lavatory; E-1 note E (bathroom wall lights above 6'-0\" AFF)",
    ("GF", 7.34, 7.60): "stair, on the right exterior wall",
    ("GF", 1.09, 1.22): "exterior, on the outer face of the carport left pier above the meter",
    ("UF", 1.60, 3.81): "master vanity wall; E-1 note E",
    ("UF", 7.34, 7.62): "stair, on the right exterior wall",
    ("UF", 5.18, 10.11): "shared bath vanity wall; E-1 note E",
}
# E-1 junction boxes, by role.
J_BOXES = {
    ("GF", 4.49, 3.66): ("carport motor junction box", "ceiling", "E-1 note A: location to coordinate (RFI-006)"),
    ("GF", 3.30, 5.98): ("carport motor control junction box", "wall", "beside the control switch on the carport back wall"),
    ("GF", 5.06, 10.72): ("kitchen hood junction box", "ceiling", "E-1 note C: over the island cooktop, location to coordinate"),
    ("GF", 1.16, 0.11): ("service junction box", "wall, at grade", "service entrance at the carport left pier"),
    ("GF", 1.16, 0.43): ("service junction box", "wall, at grade", "service entrance at the carport left pier"),
}
# E-1 special-purpose outlets (circle with a filled triangle), by role.
SPECIAL_OUTLETS = {
    ("GF", 5.06, 10.94): ("range outlet, 50 A", "island", "cooktop (N.I.C.) at the island"),
    ("UF", 5.31, 10.59): ("water heater outlet, 30 A", "wall", "laundry; load-centre circuit 3/4"),
    ("UF", 7.08, 10.59): ("dryer outlet", "wall", "laundry; load-centre circuits 8/9"),
}
# Smaller E-1/E-2 circles are background fixture details (drains, taps); 11.4 pt ones are cooktop burners.
BACKGROUND_CIRCLE_MAX_PT = 6.5
COOKTOP_BURNER = (11.4, 0.72)
# E-1 switch boxes: centres from a template match on a 3 px/pt render, each confirmed by eye;
# two entry switches were placed from their gang's spacing and two others by eye. Sheet points.
SWITCHES = [
    ("GF", 429.0, 1377.5, "1 of 3"), ("GF", 440.0, 1377.5, "2 of 3"), ("GF", 459.7, 1377.5, "3 of 3"),
    ("GF", 440.0, 1086.5, ""), ("GF", 459.7, 1098.5, "water heater pilot switch (E-1 note B)"),
    ("GF", 519.7, 1089.5, ""), ("GF", 546.5, 1065.3, ""), ("GF", 516.5, 1045.7, "3-way, stair"),
    ("GF", 439.7, 948.5, ""), ("GF", 459.7, 948.5, ""), ("GF", 579.5, 934.3, ""),
    ("GF", 327.5, 916.0, "entry, 1 of 3"), ("GF", 333.5, 916.0, "entry, 2 of 3; placed from gang spacing"),
    ("GF", 340.0, 916.0, "entry, 3 of 3; placed from gang spacing"), ("GF", 450.5, 895.7, "carport motor control (E-1 note A)"),
    ("UF", 1122.5, 1255.7, ""), ("UF", 1033.5, 1239.5, "placed by eye"), ("UF", 1232.7, 1278.5, ""),
    ("UF", 1255.7, 1182.5, ""), ("UF", 1195.7, 1132.8, "3-way, hall"), ("UF", 1255.7, 1116.5, ""),
    ("UF", 1333.7, 1116.5, ""), ("UF", 1175.7, 931.8, ""), ("UF", 1238.7, 918.5, "3-way, hall"),
    ("UF", 1252.5, 932.0, "3-way, stair; placed by eye"), ("UF", 1305.5, 832.7, ""), ("UF", 1113.5, 706.3, ""),
    ("UF", 1154.7, 757.8, ""), ("UF", 1171.7, 757.8, ""),
]
# Items read in model metres from 3-4 px/pt crops with a 10 cm model grid, snapped to the drawn
# symbol where one exists. (type, sheet, floor, x, y, mount, note)
READ_ITEMS = [
    ("meter socket with main breaker", "E-1", "GF", 1.107, 0.798, "wall, exterior", "outer face of the carport left pier"),
    ("load centre (PA), 200 A, 40 spaces", "E-1", "GF", 3.66, 9.11, "wall", "kitchen face of the living room nib"),
    ("hose bib", "P-1", "GF", 6.908, 15.341, "wall, exterior", "rear wall, terrace side; symbol drawn 0.2 m off the wall"),
    ("hose bib", "P-1", "GF", 1.545, 0.865, "wall", "carport face of the left pier"),
    ("cleanout flush with floor or grade, 3 in", "P-1", "GF", 4.266, 15.708, "floor/grade", "rear terrace"),
    ("cleanout flush with floor or grade, 3 in", "P-1", "GF", 0.129, -4.736, "grade", "site connection beyond the sidewalk (site element, S15)"),
    ("water meter", "P-1", "GF", 1.642, -4.736, "grade", "at the sidewalk (site element, S15)"),
    ("ball valve in box, 3/4 in", "P-1", "GF", 1.642, -4.355, "grade", "at the sidewalk (site element, S15)"),
    ("cleanout flush with wall, 2 in", "P-1", "GF", 4.58, 9.07, "wall", "kitchen side of the sink return wall; leader end"),
    ("cleanout flush with wall, 2 in", "P-1", "GF", 6.14, 8.88, "wall", "under the sink, kitchen-stair wall; leader end"),
    ("cleanout flush with wall, 2 in", "P-1", "GF", 2.13, 6.29, "wall", "half bath, carport back wall; leader end"),
    ("cleanout flush with wall, 2 in", "P-1", "UF", 4.57, 10.60, "wall", "laundry, corridor wall; leader end"),
    ("cleanout flush with wall, 2 in", "P-1", "UF", 7.43, 10.26, "wall", "bathroom side of the laundry partition; leader end"),
    ("cleanout flush with wall, 2 in", "P-1", "UF", 2.08, 4.77, "wall", "master bath stack, closet side of the partition; leader end"),
    ("sanitary vent riser, 2 in, up to roof", "P-1", "GF", 5.817, 8.726, "in wall", "kitchen stack; roof exit inferred directly above"),
    ("sanitary vent riser, 2 in, up to roof", "P-1", "GF", 2.819, 6.199, "in wall", "half bath stack; roof exit inferred directly above"),
    ("sanitary vent riser, 2 in, up to roof", "P-1", "UF", 5.101, 10.411, "in wall", "laundry/bath stack; roof exit inferred directly above"),
    ("sanitary vent riser, 2 in, up to roof", "P-1", "UF", 2.031, 4.683, "in wall", "master bath stack; roof exit inferred directly above"),
    ("cold-water riser to the solar water heater, 1/2 in", "P-1", "UF", 7.58, 11.96, "in wall", "right wall at the laundry closet; collector position not drawn (RFI-010)"),
    ("water heater P-8", "P-1", "UF", 7.56, 11.08, "wall", "drawn 0.13 x 0.35 m against the laundry right wall; type not given; E-1 lists a 30 A circuit"),
]


def load(sheet, vectors):
    path = vectors / f"page-{SHEETS[sheet]:02d}.json"
    if not path.is_file():
        sys.exit(f"missing {path}; run: swift scripts/extract_pdf_vectors.swift \"{PDF}\" {SHEETS[sheet]} {path}")
    dump = json.loads(path.read_text(encoding="utf-8"))
    if dump.get("page") != SHEETS[sheet] or dump.get("source") != Path(PDF).name:
        sys.exit(f"{path} is not page {SHEETS[sheet]} of {Path(PDF).name}")
    return dump["paths"]


def to_model(sheet, floor, x, y):
    dx, dy = OFFSETS[(sheet, floor)]
    return (x - dx - ORIGIN_X[floor]) / PT_PER_FT * FT, (y - dy - FRONT_Y) / PT_PER_FT * FT


def in_plan(sheet, floor, x, y):
    """The plans on one sheet sit more than a plan's width apart, so a window around the house is enough."""
    mx, my = to_model(sheet, floor, x, y)
    return -1.0 <= mx <= 8.7 and -2.5 <= my <= 17.0


def floor_of(sheet, x, y):
    return next((floor for floor in ("GF", "UF") if (sheet, floor) in OFFSETS and in_plan(sheet, floor, x, y)), None)


def segments(paths, box=None):
    out = []
    for path in paths:
        for sub, closed in zip(path["sub"], path["closed"]):
            for a, b in zip(sub, sub[1:] + sub[:1] if closed else sub[1:]):
                if box and not (box[0] <= a[0] <= box[2] and box[1] <= a[1] <= box[3]):
                    continue
                out.append((a[0], a[1], b[0], b[1], path["lw"]))
    return out


def axis_lines(segs, axis):
    """Axis-aligned segments longer than 8 pt: (position, start, end)."""
    i, j = (0, 1) if axis == "v" else (1, 0)
    return [(s[i], min(s[j], s[j + 2]), max(s[j], s[j + 2])) for s in segs
            if abs(s[i] - s[i + 2]) < 0.01 and abs(s[j + 2] - s[j]) > 8]


def verify_offset(a1_paths, paths, sheet, floor):
    """Match A-1 wall lines to the sheet's at the stored offset; returns (matches, dx, dy medians)."""
    dx, dy = OFFSETS[(sheet, floor)]
    template, target = segments(a1_paths, TEMPLATE_BOX[floor]), segments(paths)
    rx, ry = [], []
    for axis in ("v", "h"):
        index = defaultdict(list)
        for line in axis_lines(target, axis):
            index[round(line[0])].append(line)
        shift_pos, shift_along = (dx, dy) if axis == "v" else (dy, dx)
        for pos, start, end in axis_lines(template, axis):
            for key in range(round(pos + shift_pos) - 3, round(pos + shift_pos) + 4):
                for tpos, tstart, tend in index.get(key, []):
                    if abs(tpos - pos - shift_pos) < 3 and abs(tstart - start - shift_along) < 3 and abs((tend - tstart) - (end - start)) < 0.3:
                        (rx if axis == "v" else ry).append(tpos - pos)
                        (ry if axis == "v" else rx).append(tstart - start)
    return len(rx), median(rx), median(ry)


def median(values):
    return sorted(values)[len(values) // 2] if values else float("nan")


def circles(paths):
    out = []
    for path in paths:
        if not path["curved"]:
            continue
        for sub in path["sub"]:
            xs, ys = [p[0] for p in sub], [p[1] for p in sub]
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            closed = abs(sub[0][0] - sub[-1][0]) < 0.05 and abs(sub[0][1] - sub[-1][1]) < 0.05
            if closed and abs(w - h) < 0.3 and w > 1 and len(sub) > 8:
                out.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, round(w, 1), path["lw"]))
    return out


def triangles(paths, width=(9.5, 10.0), height=(11.2, 11.6)):
    """Closed three-sided shapes of the low-voltage outlet size, from loose segments."""
    segs = [s for s in segments([p for p in paths if not p["curved"]]) if math.hypot(s[2] - s[0], s[3] - s[1]) > 1]
    def key(x, y):
        return round(x, 1), round(y, 1)

    ends = defaultdict(list)
    for i, s in enumerate(segs):
        ends[key(s[0], s[1])].append(i)
        ends[key(s[2], s[3])].append(i)
    found = {}
    for i, s in enumerate(segs):
        a, b = key(s[0], s[1]), key(s[2], s[3])
        for j in ends[b]:
            t = segs[j]
            c = key(t[2], t[3]) if key(t[0], t[1]) == b else key(t[0], t[1])
            if j == i or c == a:
                continue
            for k in ends[c]:
                u = segs[k]
                if k not in (i, j) and a in (key(u[0], u[1]), key(u[2], u[3])):
                    xs, ys = (a[0], b[0], c[0]), (a[1], b[1], c[1])
                    w, h = max(xs) - min(xs), max(ys) - min(ys)
                    if (width[0] <= w <= width[1] and height[0] <= h <= height[1]) or (width[0] <= h <= width[1] and height[0] <= w <= height[1]):
                        found[(round(sum(xs) / 3, 1), round(sum(ys) / 3, 1))] = True
    return list(found)


def clusters(points, radius):
    groups = []
    for p in points:
        for g in groups:
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < radius for q in g):
                g.append(p)
                break
        else:
            groups.append([p])
    return groups


def room_of(floor, x, y):
    for name, x0, y0, x1, y1 in ROOMS[floor]:
        if x0 - 0.12 <= x <= x1 + 0.12 and y0 - 0.12 <= y <= y1 + 0.12:
            return name
    return "Exterior"


def near(table, floor, x, y, radius=0.1):
    return next((v for (f, kx, ky), v in table.items() if f == floor and math.hypot(kx - x, ky - y) < radius), None)


def element(kind, sheet, floor, x, y, mount, source, note=""):
    row = {"type": kind, "sheet": sheet, "pdf_page": SHEETS[sheet], "floor": floor,
           "room": room_of(floor, x, y), "x_m": round(x, 3), "y_m": round(y, 3), "mount": mount,
           "label": f"per {sheet}", "source": source}
    if note:
        row["note"] = note
    return row


def electrical(e1, e2):
    rows = []
    for x, y, d, lw in circles(e1):
        floor = floor_of("E-1", x, y)
        if not floor:
            continue
        mx, my = to_model("E-1", floor, x, y)
        if abs(d - 10.9) < 0.2 and lw == 1.68:
            wall = near(WALL_LIGHTS, floor, mx, my)
            rows.append(element("light outlet", "E-1", floor, mx, my, "wall" if wall else "ceiling",
                                "symbol centre (vector)", wall or "fixture type not scheduled (RFI-007)"))
        elif abs(d - 10.9) < 0.2 and lw == 0.84:
            rows.append(element("duplex receptacle", "E-1", floor, mx, my, "wall", "symbol centre (vector)"))
        elif abs(d - 13.1) < 0.2 and lw == 0.6:
            role = near(J_BOXES, floor, mx, my)
            if not role:
                raise SystemExit(f"unexpected E-1 junction box at {floor} {mx:.2f}, {my:.2f}")
            rows.append(element(role[0], "E-1", floor, mx, my, role[1], "symbol centre (vector)", role[2]))
        elif abs(d - 13.1) < 0.2 and lw == 0.84:
            role = near(SPECIAL_OUTLETS, floor, mx, my)
            if not role:
                raise SystemExit(f"unexpected E-1 special-purpose outlet at {floor} {mx:.2f}, {my:.2f}")
            rows.append(element(role[0], "E-1", floor, mx, my, role[1], "symbol centre (vector)", role[2]))
        elif d >= BACKGROUND_CIRCLE_MAX_PT and (d, lw) != COOKTOP_BURNER:
            raise SystemExit(f"unrecognised E-1 circle {d} pt / {lw} pt at {floor} {mx:.2f}, {my:.2f}")
    for floor, x, y, note in SWITCHES:
        mx, my = to_model("E-1", floor, x, y)
        rows.append(element("switch", "E-1", floor, mx, my, "wall", "switch box centre (template match)", note))
    junctions = [(r["floor"], r["x_m"], r["y_m"]) for r in rows if "junction" in r["type"]]
    for x, y, d, lw in circles(e2):
        floor = floor_of("E-2", x, y)
        if not floor or abs(d - 13.1) > 0.2 or lw != 0.6:
            continue
        mx, my = to_model("E-2", floor, x, y)
        if not any(f == floor and math.hypot(jx - mx, jy - my) < 0.1 for f, jx, jy in junctions):
            rows.append(element("smoke detector (interconnected)", "E-2", floor, mx, my, "not stated",
                                "symbol centre (vector)", "E-1 note D: all detectors interconnected"))
    for x, y in triangles(e2):
        floor = floor_of("E-2", x, y)
        if floor:
            mx, my = to_model("E-2", floor, x, y)
            rows.append(element("low-voltage outlet", "E-2", floor, mx, my, "wall", "triangle centroid (vector)",
                                "T.V. where the sheet labels it; the rest are unlabelled"))
    return rows


def mechanical(m1):
    rows = []
    outlines = segments([p for p in m1 if p["lw"] == 1.44])
    for floor in ("GF", "UF", "RF"):
        ends = []
        for s in outlines:
            if in_plan("M-1", floor, (s[0] + s[2]) / 2, (s[1] + s[3]) / 2):
                ends.append((to_model("M-1", floor, s[0], s[1]), to_model("M-1", floor, s[2], s[3])))
        mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a, b)) for a, b in ends]
        for group in clusters(mids, 0.7):
            xs = [p[0] for g in group for p in g[2]]
            ys = [p[1] for g in group for p in g[2]]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            if not 0.9 < y1 - y0 < 1.1:
                continue  # window and wall linework drawn at the same weight
            # Each unit has its own top and bottom edge, so side-by-side units split exactly on them.
            parts = sorted({(round(min(a[0], b[0]), 3), round(max(a[0], b[0]), 3)) for _, _, (a, b) in group
                            if abs(a[1] - b[1]) < 0.001 and 0.25 < abs(a[0] - b[0]) < 0.45})
            if not parts or abs(sum(b - a for a, b in parts) - (x1 - x0)) > 0.15 * len(parts):
                raise SystemExit(f"cannot split the M-1 outline at {floor} x {x0:.2f}-{x1:.2f}, y {y0:.2f}")
            for a, b in parts:
                if floor == "RF":
                    row = element("A/C condensing unit", "M-1", floor, (a + b) / 2, (y0 + y1) / 2, "roof", "outline centre (vector)",
                                  "drawn at its air handler's plan position with the same block; real size not given (RFI-010); generic per D017")
                else:
                    row = element("A/C wall-mounted air handler", "M-1", floor, (a + b) / 2, (y0 + y1) / 2, "high on wall",
                                  "outline centre (vector)", "N.I.C.; generic per D017; 1 in PVC drain and conduit up to the roof drawn beside it")
                row["drawn_size_m"] = [round(b - a, 3), round(y1 - y0, 3)]
                rows.append(row)
    return rows


def roof_drainage(a2):
    rows = []
    drains = []
    for x, y, d, lw in circles(a2):
        mx, my = to_model("A-2", "RF", x, y)
        if abs(d - 3.0) < 0.2 and lw == 0.6 and -0.5 < mx < 8.2 and -0.5 < my < 16.5:
            drains.append((mx, my))
    for group in clusters(drains, 0.6):
        x, y = min(group, key=lambda p: abs(p[0] - 3.835))
        note = "leader discharges to grade (A-2 detail A)"
        if len(group) > 1:
            note += f"; {len(group)} drawn circles, the inboard one is listed"
            if 3.5 < y < 5.0:
                note = "drains the low roof at the front-left step; leader labelled TO GRADE, no splash block drawn; position +/-10 cm"
        rows.append(element("roof drain", "A-2", "RF", x, y, "roof, at parapet", "drain circle (vector)", note))
    seen = set()
    for path in a2:
        for sub in path["sub"]:
            xs, ys = [p[0] for p in sub], [p[1] for p in sub]
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            mx, my = to_model("A-2", "RF", cx, cy)
            if not path["curved"] and abs(w - 27) < 0.3 and abs(h - 27) < 0.3 and -1 < mx < 8.7 and -1 < my < 17:
                if (round(mx, 2), round(my, 2)) not in seen:
                    seen.add((round(mx, 2), round(my, 2)))
                    row = element("splash block 18 x 18 in", "A-2", "GF", mx, my, "grade", "square centre (vector)",
                                  "drawn beside the drain above; sits at grade under the leader")
                    row["room"] = "Exterior"
                    rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vectors", default="work/vectors", help="folder of page-NN.json dumps")
    parser.add_argument("--output", default="evidence/v3/element-positions.json")
    args = parser.parse_args()
    output = (ROOT / args.output).resolve()
    rel = output.relative_to(ROOT).parts if output.is_relative_to(ROOT) else ()
    if output.suffix != ".json" or not rel or not (rel[0] == "work" or (rel[0] == "evidence" and output.name.startswith("element-positions"))):
        parser.error("--output must be a .json file under work/, or evidence/<revision>/element-positions*.json")
    vectors = (ROOT / args.vectors).resolve()
    pages = {sheet: load(sheet, vectors) for sheet in SHEETS}
    registration = []
    for (sheet, floor), (dx, dy) in OFFSETS.items():
        if floor == "RF":
            sides, rear = ROOF_LINES[sheet]
            segs = segments(pages[sheet])
            found = [x for x, length in sides
                     if any(abs(s[0] - x) < 0.05 and abs(s[0] - s[2]) < 0.01 and abs(s[3] - s[1]) > length for s in segs)]
            rear_found = any(abs(s[1] - rear) < 0.05 and abs(s[1] - s[3]) < 0.01 and abs(s[2] - s[0]) > 200 for s in segs)
            ok = len(found) == len(sides) and rear_found
            registration.append({"sheet": sheet, "plan": "roof", "offset_pt": [round(dx, 2), round(dy, 2)],
                                 "anchor": "outer roof lines", "ok": ok})
        else:
            matches, mdx, mdy = verify_offset(pages["A-1"], pages[sheet], sheet, floor)
            ok = matches >= 100 and abs(mdx - dx) < 0.1 and abs(mdy - dy) < 0.1
            registration.append({"sheet": sheet, "plan": floor, "offset_pt": [dx, dy], "matched_wall_lines": matches,
                                 "median_offset_pt": [round(mdx, 2), round(mdy, 2)], "ok": ok})
        if not ok:
            sys.exit(f"{sheet} {floor} no longer registers on A-1: {registration[-1]}")
    rows = electrical(pages["E-1"], pages["E-2"]) + mechanical(pages["M-1"]) + roof_drainage(pages["A-2"])
    for kind, sheet, floor, x, y, mount, note in READ_ITEMS:
        rows.append(element(kind, sheet, floor, x, y, mount, "read from a gridded crop", note))
    rows.sort(key=lambda r: (r["sheet"], r["floor"], r["type"], -r["y_m"], r["x_m"]))
    prefix = {"E-1": "E1", "E-2": "E2", "P-1": "P1", "M-1": "M1", "A-2": "A2"}
    numbers = Counter()
    for row in rows:
        numbers[row["sheet"]] += 1
        row["id"] = f"{prefix[row['sheet']]}-{numbers[row['sheet']]:03d}"
    counts = defaultdict(Counter)
    for row in rows:
        counts[f"{row['floor']} | {row['room']}"][row["type"]] += 1
    report = {
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_pdf": PDF,
        "source_pdf_sha256": hashlib.sha256((ROOT / PDF).read_bytes()).hexdigest(),
        "purpose": "Positions and per-room counts of the visible E, P, M and roof-drainage elements for plan session S06 to place",
        "tolerance_m": TOLERANCE_M,
        "conventions": ("Model metres: +X left to right on A-1, +Y front (carport) to rear. Floor GF/UF/RF; z is not on these "
                        "sheets except E-1 note E (bathroom wall lights above 6'-0\" AFF). Positions are the drawn symbol "
                        "centres on diagrammatic sheets, labelled `per <sheet>`; a wall-mounted item sits on the nearest wall face."),
        "method": {
            "vectors": "swift scripts/extract_pdf_vectors.swift <pdf> <page> work/vectors/page-NN.json for pages 2, 3, 9, 12, 13, 14",
            "mapping": "x_m = (X - dx - origin_x) / 18 * 0.3048; y_m = (Y - dy - 541.24) / 18 * 0.3048; origin_x 555.2 (GF), 1290.92 (UF), 0 (roof)",
            "registration": registration,
            "ignored": "circles under 6.5 pt (fixture drains and taps in the background) and the 11.4 pt cooktop burners",
            "symbols": {
                "light outlet": "E-1 circle 10.9 pt, line 1.68 pt, four ticks",
                "duplex receptacle": "E-1 circle 10.9 pt, line 0.84 pt, two bars",
                "junction box": "E-1 circle 13.1 pt, line 0.6 pt, letter J",
                "special-purpose outlet": "E-1 circle 13.1 pt, line 0.84 pt, filled triangle (range, water heater, dryer)",
                "switch": "E-1 boxed $ found by template match on a 3 px/pt render, checked by eye",
                "smoke detector": "E-2 circle 13.1 pt, line 0.6 pt, labelled SD (the two front J boxes excluded)",
                "low-voltage outlet": "E-2 triangle about 9.8 x 11.4 pt",
                "air handler / condensing unit": "M-1 outline drawn at 1.44 pt",
                "roof drain": "A-2 circle 3.0 pt inside the drain box",
                "splash block": "A-2 square 27 x 27 pt (18 in)",
                "P-1 items and the meter, load centre": "read in model metres from gridded crops, snapped to the drawn symbol where one exists",
            },
        },
        "not_tabulated": [
            "GFCI and weatherproof marks on individual receptacles (GF, WP/GF tags on E-1)",
            "Mounting heights of switches, receptacles and smoke detectors: E-3 notes not read in S05b",
            "Hidden piping, conduit and sanitary runs (P-2, E-1 home runs): out of scope (D011)",
            "Fixture tags P-1...P-7 and P-9: the fixtures are already modelled and their positions are checked in room-expectations.json",
            "Roof ridge and swales: A-2 ridge on the centreline (+3 in) with swales to each drain; the v2 roof finish is flat (S06 item)",
        ],
        "discrepancies": [
            "M-1 draws six air handlers (two on the ground floor) and six roof units, while the E-1 load-centre schedule lists A/C circuits only for the master bedroom and bedrooms 1-3 (RFI-012)",
        ],
        "elements": rows,
        "counts": {key: dict(sorted(value.items())) for key, value in sorted(counts.items())},
        "totals": dict(sorted(Counter(r["type"] for r in rows).items())),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} elements written to {output.relative_to(ROOT)}")
    for kind, number in report["totals"].items():
        print(f"  {number:3d}  {kind}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
