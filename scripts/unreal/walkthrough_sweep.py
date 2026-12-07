"""S17 step 4 (TOUR-001, D058): where can the walker go? A read-only reachability sweep. Run inside the Unreal Editor
with L_House open and Play off (Output Log, Cmd box); it takes up to a minute, during which Unreal does not respond:

    py "<repo>/scripts/unreal/walkthrough_sweep.py"

It changes and saves nothing, and checks at the end that nothing became unsaved. Method:
1. A grid every 10 cm over each floor (house metres; Unreal x = x * 100, y = -y * 100): in each column a line trace
   down finds the surface the walker would stand on (ground floor band 200 cm to -30 cm; upper floor band 460 cm to
   200 cm, so the stair's treads fall in one band or the other). Only what blocks the walker counts: a component with
   collision on whose response to the Pawn channel is Block, by simple collision (as the walker's own sweeps). A rug
   (no simple shapes) is walked over; a box-collided table is not. A trace that meets the side of something low (a
   spot exactly on a rug's border, a pocket door's floor rail) looks beneath it: the walker steps over anything no
   higher than its step.
2. On that surface the walker's capsule (radius 28 cm, top 178 cm above the surface: 2 cm float + 176 cm) is tested
   for overlap, raised so its bottom is 25 cm up: anything lower is a step the walker climbs (its step height), and
   the flood fill below allows at most 25 cm between neighbouring spots. A surface hit more than 30 cm above the floor
   that has no room above it (a ceiling light, a counter under a cabinet) is ignored and the trace repeated beneath.
3. Along each door's centre line, 80 cm either side, spots every 5 cm are added and joined to the grid, so a door
   narrower than the grid's step is still tested on its exact middle. At the door's middle the capsule is also tried
   at radius 33 cm: a door that passes at 28 but not at 33 has less than 5 cm a side and is "tight".
4. A flood fill from the PlayerStart (1 m inside Door 1) over free spots, 8 neighbours on either floor's band (one
   grid for both, so the stair joins them), at most 25 cm up or down. A door "passes" only if its whole centre line,
   60 cm either side, is reached; a door whose other side is outside (Door 4 opens to the carport) reads "only one side
   reached". A progress bar shows while it runs; Cancel stops it, changing nothing. If the PlayerStart's area is
   closed off from the house's largest connected area, the report says what closes it in and also judges the doors
   and rooms from that main area ("doors_main_area", "rooms_main_area"), so one run still covers every door. Each
   door's narrowest clear width along its wall (30, 100 and 170 cm up) is measured, with what bounds it.
Doors come from DOOR-001's door check (evidence/unreal/2026-11-12-door-001/door-check-after.json, 16 doors); rooms from
the drawings' element positions (evidence/v3/element-positions.json): a room's probe is the centre of its drawn
outlets, switches and fixtures, so it is approximate; the report gives the distance from it to the nearest reached spot,
and the map (report "map", drawn by scripts/walkthrough_map.py) shows the rooms as reached.

Writes work/walkthrough-sweep-<UTC>.json.
"""

import argparse
from collections import deque
import importlib.util
import json
import math
from pathlib import Path
import sys
import time

import unreal

HERE = Path(__file__).resolve().parent
HOUSE_LEVEL = "/Game/House/Maps/L_House"
DOORS_FILE = "evidence/unreal/2026-11-12-door-001/door-check-after.json"
ROOMS_FILE = "evidence/v3/element-positions.json"
SOLID_DOORS = ("Door 1 ", "Door 2 ", "Door 3 ")  # exterior, solid by design (D019, D058)
NOT_ROOMS = ("Exterior", "Roof", "Carport (7)", "Porch (1)")
# band: trace top, trace bottom, its floor (cm), grid x and y ranges in house metres
BANDS = {"GF": (200.0, -30.0, 0.762, (-0.5, 8.2), (5.2, 16.4)),
         "UF": (460.0, 200.0, 259.842, (-0.5, 8.2), (-0.5, 16.4))}
CELL_CM = 10.0
ORIGIN_M = (-0.5, -0.5)  # one grid for both floors, so a spot's (ix, iy) is the same place on either
RADIUS_CM, TIGHT_RADIUS_CM = 28.0, 33.0
STEP_CM, TOP_CM = 25.0, 178.0  # the walker's step height; its top above the surface (2 cm float + 176 cm)
WALKABLE_NORMAL_Z = math.cos(math.radians(44.765))
RETRACE_ABOVE_FLOOR_CM = 30.0
DOOR_REACH_CM, DOOR_STEP_CM, DOOR_JOIN_CM = 80.0, 5.0, 7.5
SIDE_CM = 60.0
ROOM_OK_M = 1.0
QUERY_ON = ("QUERY_ONLY", "QUERY_AND_PHYSICS", "QUERY_AND_PROBE")
# WorldStatic, WorldDynamic, PhysicsBody, Vehicle, Destructible (not Pawn); UE 5.8 names them by channel
OBJECT_TYPES = [getattr(unreal.ObjectTypeQuery, name, None) or getattr(unreal.ObjectTypeQuery, f"OBJECT_TYPE_QUERY{n}")
                for name, n in (("ECC_WORLD_STATIC", 1), ("ECC_WORLD_DYNAMIC", 2), ("ECC_PHYSICS_BODY", 4),
                                ("ECC_VEHICLE", 5), ("ECC_DESTRUCTIBLE", 6))]
MAX_RETRACES = 8
CLEAR_HEIGHTS_CM, CLEAR_REACH_CM = (30.0, 100.0, 170.0), 100.0  # where a door's clear width is measured
EDGE_BLOCKERS_SHOWN = 8
MAIN_AREA_CANDIDATES = 4
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")


class Probe:
    """Traces and capsule overlaps in the editor world, counting only what blocks the walker."""

    def __init__(self, world, ignore):
        self.world, self.ignore, self.blocks = world, list(ignore), {}

    def blocks_pawn(self, component):
        if component is None:
            return False
        key = component.get_path_name()
        if key not in self.blocks:
            enabled = component.get_collision_enabled()
            response = component.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)
            self.blocks[key] = (getattr(enabled, "name", str(enabled)) in QUERY_ON
                                and getattr(response, "name", str(response)) == "ECR_BLOCK")
        return self.blocks[key]

    def trace(self, x, y, top, bottom, ignore):
        return self.line(unreal.Vector(x, y, top), unreal.Vector(x, y, bottom), ignore)

    def line(self, start, end, ignore):
        """The first hit of a simple-collision line trace from start to end (Unreal cm), or None."""
        hit = unreal.SystemLibrary.line_trace_single_for_objects(
            self.world, start, end, OBJECT_TYPES, False, self.ignore + ignore, unreal.DrawDebugTrace.NONE, True)
        if hit is None:
            return None
        # GameplayStatics.BreakHitResult is the struct's native break: Python hides it and to_tuple() calls it, its
        # outputs in order (blocking hit, initial overlap, time, distance, location, impact point, normal, impact
        # normal, physical material, actor, component, ...)
        parts = hit.to_tuple()
        return {"z": parts[5].z, "point": parts[5], "normal_z": parts[7].z, "started_inside": bool(parts[1]),
                "actor": parts[9], "component": parts[10]}

    def first_blocker(self, start, end):
        """(distance cm, label) of the first thing along start-end that blocks the walker, or (None, None)."""
        ignore = []
        for _ in range(MAX_RETRACES):
            hit = self.line(start, end, ignore)
            if hit is None:
                return None, None
            if hit["actor"] is None:
                return None, "unresolved"
            if self.blocks_pawn(hit["component"]):
                distance = 0.0 if hit["started_inside"] else math.dist(
                    (start.x, start.y, start.z), (hit["point"].x, hit["point"].y, hit["point"].z))
                return distance, hit["actor"].get_actor_label()
            ignore.append(hit["actor"])
        return None, None

    def overlap(self, x, y, z, radius):
        """Labels of what blocks the raised capsule standing on z; empty when the walker fits."""
        half = (TOP_CM - STEP_CM) / 2.0
        found = unreal.SystemLibrary.capsule_overlap_components(
            self.world, unreal.Vector(x, y, z + STEP_CM + half), radius, half, OBJECT_TYPES,
            unreal.PrimitiveComponent.static_class(), self.ignore) or []
        return sorted({c.get_owner().get_actor_label() for c in found if self.blocks_pawn(c) and c.get_owner()})

    def column(self, x, y, band):
        """(state, z, blockers): free, blocked, steep, none or unresolved, at house-metre x, y in this band."""
        top, bottom, floor = BANDS[band][:3]
        ux, uy, ignore = x * 100.0, -y * 100.0, []
        low_edge = None  # (z, label): a steep surface near the floor, such as a rug's border or a door's floor rail
        for _ in range(MAX_RETRACES):
            hit = self.trace(ux, uy, top, bottom, ignore)
            if hit is None:
                if low_edge is not None:
                    return "steep", low_edge[0], [low_edge[1]]
                return "none", None, []
            if hit["actor"] is None:
                return "unresolved", None, []
            if not self.blocks_pawn(hit["component"]) or hit["started_inside"]:
                ignore.append(hit["actor"])  # not a walker blocker, or the trace began inside it
                continue
            z, high = hit["z"], hit["z"] > floor + RETRACE_ABOVE_FLOOR_CM
            if hit["normal_z"] < WALKABLE_NORMAL_Z:
                if high:
                    top = z - 1.0  # under a fixture or a sloping soffit: look again just below it
                    continue
                if low_edge is None:
                    # the trace met the side of something low (a spot exactly on a rug's border, a pocket door's
                    # floor rail): look beneath it; the walker steps over it if it is no higher than a step, and
                    # the capsule test below still counts it if it rises into the capsule
                    low_edge = (z, hit["actor"].get_actor_label())
                    ignore.append(hit["actor"])
                    continue
                return "steep", low_edge[0], [low_edge[1]]
            if low_edge is not None and low_edge[0] - z > STEP_CM:
                return "steep", low_edge[0], [low_edge[1]]
            blockers = self.overlap(ux, uy, z, RADIUS_CM)
            if not blockers:
                return "free", z, []
            if high:
                top = z - 1.0  # a surface with no room above (a light, a counter under a cabinet): look below it
                continue
            return "blocked", z, blockers
        return "unresolved", None, []


def house_world():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
        raise RuntimeError("stop Play first (Esc), then run this again")
    world = common.editor_world()
    if common.package_name(world) != HOUSE_LEVEL:
        raise RuntimeError(f"open {HOUSE_LEVEL} first (load_level line), then run this again")
    return world


def player_start():
    starts = [a for a in actors_sub.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
    if len(starts) != 1:
        raise RuntimeError(f"expected one PlayerStart, found {len(starts)}")
    place = starts[0].get_actor_location()
    return starts, (place.x / 100.0, -place.y / 100.0)


def index_range(lo, hi, origin):
    step = CELL_CM / 100.0
    return range(int(round((lo - origin) / step)), int(round((hi - origin) / step)) + 1)


def grid(probe, band, task):
    """{(band, ix, iy): (state, z, blockers)} over the band's rectangle, on the grid shared by both floors."""
    (x0, x1), (y0, y1) = BANDS[band][3], BANDS[band][4]
    cells = {}
    for iy in index_range(y0, y1, ORIGIN_M[1]):
        progress(task, f"{band} row {iy}")
        for ix in index_range(x0, x1, ORIGIN_M[0]):
            cells[(band, ix, iy)] = probe.column(*cell_xy((band, ix, iy)), band)
    return cells


def progress(task, text):
    if task.should_cancel():
        raise RuntimeError("cancelled by the owner; nothing was changed")
    task.enter_progress_frame(1, text)


def cell_xy(key):
    _, ix, iy = key
    step = CELL_CM / 100.0
    return ORIGIN_M[0] + ix * step, ORIGIN_M[1] + iy * step


def door_line(door):
    """The door's middle, the unit normal across its wall (house metres) and its floor's band."""
    (ax, ay), (bx, by) = door["model_frame_m"][0][:2], door["model_frame_m"][1][:2]
    centre = ((ax + bx) / 2.0, (ay + by) / 2.0)
    normal = (0.0, 1.0) if abs(bx - ax) >= abs(by - ay) else (1.0, 0.0)
    return centre, normal, door["floor"]


def door_spots(probe, doors, task):
    """Spots every 5 cm along each door's normal: {("door", i, k): (state, z, blockers)} and their x, y."""
    spots, places = {}, {}
    count = int(DOOR_REACH_CM / DOOR_STEP_CM)
    for i, door in enumerate(doors):
        progress(task, door["door"])
        (cx, cy), (nx, ny), band = door_line(door)
        for k in range(-count, count + 1):
            x, y = cx + nx * k * DOOR_STEP_CM / 100.0, cy + ny * k * DOOR_STEP_CM / 100.0
            spots[("door", i, k)] = probe.column(x, y, band)
            places[("door", i, k)] = (x, y)
    return spots, places


def neighbours(key, cells, door_index):
    """Grid keys around a spot: 8 neighbours in both bands, door spots on the same line and within 7.5 cm."""
    if key[0] == "door":
        _, i, k = key
        near = [("door", i, k - 1), ("door", i, k + 1)]
        near += door_index.get(("near", i, k), [])
        return near
    band, ix, iy = key
    near = [(b, ix + dx, iy + dy) for b in BANDS for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            if (b, ix + dx, iy + dy) in cells and (b, ix + dx, iy + dy) != key]
    return near + door_index.get(("grid", band, ix, iy), [])


def join_doors(cells, places):
    """Two-way links between each door spot and the grid spots within 7.5 cm of it (any band)."""
    index, step = {}, CELL_CM / 100.0
    for key, (x, y) in places.items():
        for band in BANDS:
            x0, y0 = ORIGIN_M
            for ix in (math.floor((x - x0) / step), math.ceil((x - x0) / step)):
                for iy in (math.floor((y - y0) / step), math.ceil((y - y0) / step)):
                    grid_key = (band, ix, iy)
                    if grid_key in cells and math.dist((x, y), cell_xy(grid_key)) <= DOOR_JOIN_CM / 100.0:
                        index.setdefault(("near",) + key[1:], []).append(grid_key)
                        index.setdefault(("grid",) + grid_key, []).append(key)
    return index


def flood(start, spots, door_index):
    reached, queue = {start}, deque([start])
    while queue:
        key = queue.popleft()
        z = spots[key][1]
        for other in neighbours(key, spots, door_index):
            if other in reached or other not in spots or spots[other][0] != "free":
                continue
            if abs(spots[other][1] - z) <= STEP_CM:
                reached.add(other)
                queue.append(other)
    return reached


def areas(spots, door_index):
    """The connected areas of free spots, as the flood joins them, largest first."""
    seen, found = set(), []
    for key, value in spots.items():
        if value[0] == "free" and key not in seen:
            area = flood(key, spots, door_index)
            seen |= area
            found.append(area)
    return sorted(found, key=len, reverse=True)


def edge_blockers(area, spots, door_index):
    """What closes an area in: the first blocker of each non-free spot beside it at about the same height (not the
    other floor's band above or below), each spot counted once, most frequent first."""
    edge = {}
    for key in area:
        z = spots[key][1]
        for other in neighbours(key, spots, door_index):
            if other in spots and other not in area and spots[other][2]:
                other_z = spots[other][1]
                if other_z is not None and abs(other_z - z) <= STEP_CM:
                    edge[other] = spots[other][2][0]
    tally = {}
    for label in edge.values():
        tally[label] = tally.get(label, 0) + 1
    return [{"blocker": label, "spots": n} for label, n in
            sorted(tally.items(), key=lambda kv: -kv[1])[:EDGE_BLOCKERS_SHOWN]]


def rooms_reached(area, places, doors):
    return sum(row["result"] == "reached" for row in room_rows(area, places, doors))


def main_area(found, places, doors):
    """The house's main area: of the largest few areas, the one that reaches the most rooms (the yard outside or a
    table top can be large too), then the largest. Also a short list of the candidates for the report."""
    candidates = [(rooms_reached(area, places, doors), len(area), area) for area in found[:MAIN_AREA_CANDIDATES]]
    best = max(candidates, key=lambda c: (c[0], c[1]))
    return best[2], [{"spots": size, "rooms_reached": rooms} for rooms, size, _ in candidates]


def clear_width(probe, door):
    """The door's narrowest clear width (cm) along its wall, at three heights above its floor, and what bounds it,
    measured from the middle of its frame (0 on a side where the middle is inside something); None if no height has
    something within a metre on both sides."""
    (cx, cy), (nx, ny), band = door_line(door)
    tx, ty = ny, nx  # along the wall
    base = BANDS[band][2]
    narrowest = None
    for height in CLEAR_HEIGHTS_CM:
        start = unreal.Vector(cx * 100.0, -cy * 100.0, base + height)
        sides = [probe.first_blocker(start, unreal.Vector((cx + sign * tx * CLEAR_REACH_CM / 100.0) * 100.0,
                                                          -(cy + sign * ty * CLEAR_REACH_CM / 100.0) * 100.0,
                                                          base + height))
                 for sign in (1, -1)]
        if any(distance is None for distance, _ in sides):
            continue  # nothing within a metre on one side at this height
        width = sides[0][0] + sides[1][0]
        if narrowest is None or width < narrowest[0]:
            narrowest = (width, {"width_cm": round(width, 1), "at_height_cm": height,
                                 "bounded_by": [sides[0][1], sides[1][1]]})
    return None if narrowest is None else narrowest[1]


def start_key(cells, xy):
    free = [k for k, v in cells.items() if k[0] == "GF" and v[0] == "free"
            and abs(v[1] - BANDS["GF"][2]) <= STEP_CM]
    if not free:
        raise RuntimeError("no free spot on the ground floor at all: is L_House fully loaded?")
    key = min(free, key=lambda k: math.dist(cell_xy(k), xy))
    if math.dist(cell_xy(key), xy) > 0.15:
        raise RuntimeError(f"the PlayerStart at {xy} m has no free spot within 15 cm (nearest {cell_xy(key)})")
    return key


def door_rows(probe, doors, spots, reached, clears):
    rows = []
    for i, door in enumerate(doors):
        (cx, cy), _, band = door_line(door)
        count = int(SIDE_CM / DOOR_STEP_CM)
        middle, side_a, side_b = spots[("door", i, 0)], ("door", i, -count), ("door", i, count)
        z = middle[1]
        roomy = (not probe.overlap(cx * 100.0, -cy * 100.0, z, TIGHT_RADIUS_CM)) if middle[0] == "free" else False
        solid = door["door"].startswith(SOLID_DOORS)
        gaps = [k for k in range(-count, count + 1) if ("door", i, k) not in reached]
        through = not gaps
        first_gap = min(gaps, key=abs) if gaps else None
        sides = (side_a in reached) + (side_b in reached)
        if solid:
            verdict = "OPEN (expected solid)" if through else "solid by design"
        elif through:
            verdict = "passes" if roomy else "passes, tight"
        else:
            verdict = ("BLOCKED (both sides reached by other ways)" if sides == 2 else
                       "only one side reached" if sides == 1 else "neither side reached")
        rows.append({"door": door["door"], "floor": band, "middle_m": [round(cx, 3), round(cy, 3)],
                     "middle": middle[0], "blocked_by": middle[2], "clear": clears[i],
                     "stuck_at_cm": None if first_gap is None else first_gap * DOOR_STEP_CM,
                     "stuck_by": [] if first_gap is None else spots[("door", i, first_gap)][2],
                     "side_minus_reached": side_a in reached,
                     "side_plus_reached": side_b in reached, "roomy_at_33cm": roomy, "result": verdict})
    return rows


def room_rows(reached, places, doors):
    data = json.loads(common.repo_path(ROOMS_FILE).read_text(encoding="utf-8"))
    rooms = {}
    for element in data["elements"]:
        if element["floor"] in BANDS and element["room"] not in NOT_ROOMS:
            rooms.setdefault((element["floor"], element["room"]), []).append((element["x_m"], element["y_m"]))
    spots = [(k, places[k] if k[0] == "door" else cell_xy(k)) for k in reached]
    rows = []
    for (floor, room), points in sorted(rooms.items()):
        probe = (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))
        mine = [xy for k, xy in spots if k[0] == floor or (k[0] == "door" and doors[k[1]]["floor"] == floor)]
        nearest = min((math.dist(probe, xy) for xy in mine), default=None)
        rows.append({"floor": floor, "room": room, "probe_m": [round(probe[0], 2), round(probe[1], 2)],
                     "drawn_elements": len(points),
                     "nearest_reached_m": round(nearest, 2) if nearest is not None else None,
                     "result": "reached" if nearest is not None and nearest <= ROOM_OK_M else "see the map"})
    return rows


def map_rows(cells, reached, main):
    """Per floor: a character per spot (R reached from the PlayerStart; M in the house's main area, not reached),
    the surface height (cm) and the first thing that blocks it (an index into
    "labels"), so a blocked line on the map can be traced to the object that makes it."""
    marks = {"free": "o", "blocked": "#", "steep": "^", "none": " ", "unresolved": "?"}
    labels, label_index, out = [], {}, {}
    for band in BANDS:
        keys = [k for k in cells if k[0] == band]
        ix0, iy0 = min(k[1] for k in keys), min(k[2] for k in keys)
        rows, z_rows, by_rows = [], [], []
        for iy in range(iy0, max(k[2] for k in keys) + 1):
            row, z_row, by_row = "", [], []
            for ix in range(ix0, max(k[1] for k in keys) + 1):
                state, z, blockers = cells[(band, ix, iy)]
                z_row.append(None if z is None else round(z))
                if blockers:
                    label_index.setdefault(blockers[0], len(labels))
                    if label_index[blockers[0]] == len(labels):
                        labels.append(blockers[0])
                by_row.append(label_index[blockers[0]] if blockers else -1)
                mark = "R" if (band, ix, iy) in reached else "M" if (band, ix, iy) in main else marks[state]
                if mark == "o" and z is not None and abs(z - BANDS[band][2]) > STEP_CM:
                    mark = "t"  # free, but on top of something (a table, a counter) or on a stair tread
                row += mark
            rows.append(row)
            z_rows.append(z_row)
            by_rows.append(by_row)
        out[band] = {"origin_m": [round(v, 3) for v in cell_xy((band, ix0, iy0))], "cell_m": CELL_CM / 100.0,
                     "rows_by_y": rows, "floor_cm": BANDS[band][2], "z_cm_rows": z_rows, "blocked_by_rows": by_rows}
    out["labels"] = labels
    return out


def dirty_packages():
    utils = unreal.EditorLoadingAndSavingUtils
    packages = list(utils.get_dirty_map_packages()) + list(utils.get_dirty_content_packages())
    return sorted({p.get_name() for p in packages})


def sweep():
    world = house_world()
    began, before = time.time(), dirty_packages()
    report = {"run_at_utc": common.now_utc(), "mode": "sweep", "finished": False,
              "walker": {"radius_cm": RADIUS_CM, "tight_radius_cm": TIGHT_RADIUS_CM, "step_cm": STEP_CM,
                         "top_above_surface_cm": TOP_CM, "cell_cm": CELL_CM}}
    try:
        starts, start_xy = player_start()
        probe = Probe(world, starts)
        doors = json.loads(common.repo_path(DOORS_FILE).read_text(encoding="utf-8"))["doors"]
        rows = sum(len(index_range(*BANDS[b][4], ORIGIN_M[1])) for b in BANDS)
        with unreal.ScopedSlowTask(rows + len(doors), "Walkthrough sweep (read-only)") as task:
            task.make_dialog(True)
            cells = {}
            for band in BANDS:
                cells.update(grid(probe, band, task))
            door_states, places = door_spots(probe, doors, task)
        spots = {**cells, **door_states}
        door_index = join_doors(cells, places)
        start = start_key(cells, start_xy)
        reached = flood(start, spots, door_index)
        main, candidates = main_area(areas(spots, door_index), places, doors)
        clears = [clear_width(probe, door) for door in doors]
        upper = [k for k in reached if k[0] == "UF" and abs(spots[k][1] - BANDS["UF"][2]) <= STEP_CM]
        highest = max(spots[k][1] for k in reached)
        report["start_m"] = [round(v, 3) for v in start_xy]
        report["doors"] = door_rows(probe, doors, spots, reached, clears)
        report["rooms"] = room_rows(reached, places, doors)
        # the largest connected area: if the PlayerStart is closed off from it, the doors and rooms are also
        # judged from it, so one run still shows every door, and "start_area_closed_by" says what closes the start in
        report["start_in_main_area"] = start in main
        report["main_area_spots"] = len(main)
        report["largest_areas"] = candidates
        if start not in main:
            report["start_area_closed_by"] = edge_blockers(reached, spots, door_index)
            report["doors_main_area"] = door_rows(probe, doors, spots, main, clears)
            report["rooms_main_area"] = room_rows(main, places, doors)
        report["upper_floor_reached"], report["highest_reached_cm"] = bool(upper), round(highest, 1)
        report["upper_floor_in_main_area"] = any(k[0] == "UF" and abs(spots[k][1] - BANDS["UF"][2]) <= STEP_CM
                                                 for k in main)
        report["counts"] = {state: sum(1 for v in cells.values() if v[0] == state)
                            for state in ("free", "blocked", "steep", "none", "unresolved")}
        report["counts"]["reached"] = len(reached)
        report["map"] = map_rows(cells, reached, set() if start in main else main)
        tally = {}
        for state, _, blockers in cells.values():
            for label in blockers[:1]:
                tally[label] = tally.get(label, 0) + 1
        report["blocked_spots_by_first_blocker"] = dict(sorted(tally.items(), key=lambda kv: -kv[1]))
        report["finished"] = True
    finally:
        after = dirty_packages()
        report["seconds"] = round(time.time() - began, 1)
        report["changed_nothing"] = after == before
        report["newly_unsaved"] = sorted(set(after) - set(before))
        output = common.write_report("walkthrough", "sweep", report)
        unreal.log(f"walkthrough_sweep: report {output}")
    unsaved = str(report["newly_unsaved"])
    if not report["start_in_main_area"]:
        closed_by = ", ".join(b["blocker"] for b in report["start_area_closed_by"][:3])
        unreal.log_warning(f"walkthrough_sweep: the PlayerStart is closed off ({len(reached)} spots) from the house's "
                           f"main area ({len(main)} spots), mostly by {closed_by}; doors and rooms are also judged "
                           f"from the main area")
    doors_ok = sum(r["result"].startswith(("passes", "solid")) for r in report.get("doors_main_area", report["doors"]))
    rooms_ok = sum(r["result"] == "reached" for r in report.get("rooms_main_area", report["rooms"]))
    unreal.log(f"walkthrough_sweep: {doors_ok} of {len(report['doors'])} doors as expected; {rooms_ok} of "
               f"{len(report['rooms'])} rooms reached within {ROOM_OK_M:g} m of their probe; upper floor "
               f"{'reached' if report['upper_floor_reached'] else 'NOT reached'}; {report['seconds']} s; "
               f"{'changed nothing' if report['changed_nothing'] else 'WARNING: newly unsaved ' + unsaved}")


def main():
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args(sys.argv[1:])
    sweep()


main()
