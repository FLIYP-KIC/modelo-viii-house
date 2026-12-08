"""Offline checks and plan drawings for the S18 film's shots (D061): unreal/cinematics/s18_shots.json.

    python3 scripts/cinematic_shots.py                 check every shot; print the shot table and the timing
    python3 scripts/cinematic_shots.py --json <file>   also write the report as JSON
    python3 scripts/cinematic_shots.py --plans <dir>   also draw the camera paths on plans (needs matplotlib)

Standard library only (matplotlib only for --plans), no Unreal. The camera maths is S11's (scripts/render_shots.py).
Every camera place of every frame is checked against its zone (unreal/cinematics/s18_shots.json "zones"):

- inside zones: within the floor's outline box on plan (all its objects' extent, so on the ground floor it takes in
  the carport; walls themselves are caught by the clearance), its height above the floor's tile, and its clearance from every
  exported object of the house (each object's box, from the v3.1 export records) and every staged piece;
- outside zones: its height above the site's ground model (scripts/site_detail.py; the paving and lawns lie up to about
  0.3 m above it), and its clearance from the house, the 29 copies of it on the street's other lots and the existing
  houses' blocks behind (as scripts/site_neighbours.py builds them). Poles, wires and plants are not checked: the
  storyboard frames show them.

Speeds and turns are sampled four times a frame. The film's running time counts each dissolve's one-second overlap.
"""

import argparse
import json
import math
from pathlib import Path
import sys

import render_shots as rs
import site_detail as sd
import site_neighbours as sn
import staging_pieces as sp

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "unreal/cinematics/s18_shots.json"
STAGING = ROOT / "unreal/staging/staging.json"
GROUPS = ROOT / "exports/house-v3.1/groups.json"
INSIDE_FLOORS = {"GF": ("01 ", sp.FLOOR_Z), "UF": ("02 ", sp.UPPER_FLOOR_Z)}
TRANSITIONS = ("cut", "dissolve", "fade-in")
SAMPLES_PER_FRAME = 4
TOP_KEYS = ("map", "sublevel", "content", "label_prefix", "lighting_file", "frame_rate", "resolution_px", "storyboard_px",
            "filmback_mm", "output_folder", "zones", "shots", "cards", "presets", "stills", "dissolve_s")
ZONE_KEYS = {"min_clearance_m", "min_height_m", "max_height_m", "max_speed_m_s", "max_turn_deg_s"}


def load(path=DATA) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def lighting(data) -> dict:
    return json.loads((ROOT / data["lighting_file"]).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- validation

def validate(data: dict, looks: dict) -> list:
    """Problems with the file's shape and its rules; an empty list when it is usable."""
    problems = [f"missing {k}" for k in TOP_KEYS if k not in data]
    if problems:
        return problems
    for key in ("map", "sublevel", "content"):
        if not str(data[key]).startswith("/Game/House/"):
            problems.append(f"{key} must be under /Game/House/")
    if data["frame_rate"] not in (24, 25, 30):
        problems.append("frame_rate must be 24, 25 or 30")
    aspect = data["filmback_mm"][0] / data["filmback_mm"][1]
    for key in ("resolution_px", "storyboard_px"):
        width, height = data[key]
        if abs(width / height - aspect) > 1e-3:
            problems.append(f"{key} must have the filmback's aspect ratio")
    if not str(data["output_folder"]).startswith("work/"):
        problems.append("output_folder must be under work/ (ignored by Git)")
    for name, zone in data["zones"].items():
        if ZONE_KEYS - set(zone) or not all(isinstance(zone[k], (int, float)) and not isinstance(zone[k], bool)
                                            and zone[k] > 0 for k in ZONE_KEYS):
            problems.append(f"zone {name}: needs positive {sorted(ZONE_KEYS)}")
        elif zone["min_height_m"] >= zone["max_height_m"]:
            problems.append(f"zone {name}: min_height_m must be below max_height_m")
        if name.startswith("inside"):
            if zone.get("floor") not in INSIDE_FLOORS or not name.endswith("-" + str(zone.get("floor"))):
                problems.append(f"zone {name}: an inside zone needs floor {sorted(INSIDE_FLOORS)}, matching its name")
        elif "floor" in zone:
            problems.append(f"zone {name}: only inside zones have a floor")
    problems += validate_shots(data, looks)
    for name in ("storyboard", "final"):
        for kind in rs.KINDS:
            preset = data["presets"].get(name, {}).get(kind, {})
            problems += [f"preset {name} {kind}: {p}" for p in rs.validate_preset(preset)]
    ids = {shot.get("id") for shot in data["shots"]}
    by_id = {shot.get("id"): shot for shot in data["shots"]}
    for card in data["cards"]:
        for key in ("over_shot", "after_shot"):
            if key in card and card[key] not in ids:
                problems.append(f"card {card.get('id')}: {key} {card[key]!r} is not a shot")
        if card.get("after_shot") and data["shots"] and card["after_shot"] != data["shots"][-1].get("id"):
            problems.append(f"card {card.get('id')}: only the last shot can have a card after it")
        over = by_id.get(card.get("over_shot"))
        if over and card.get("from_s", 0) + card.get("seconds", 0) > over.get("seconds", 0) - 1:
            problems.append(f"card {card.get('id')}: must end at least 1 s before its shot does")
    if sum("after_shot" in card for card in data["cards"]) > 1:
        problems.append("only one card can follow the film")
    for group, listed in data["stills"].items():
        if isinstance(listed, list) and set(listed) - ids:
            problems.append(f"stills {group}: unknown shots {sorted(set(listed) - ids)}")
    return problems


def validate_shots(data: dict, looks: dict) -> list:
    problems = []
    shots, fps = data["shots"], data["frame_rate"]
    ids = [shot.get("id", "") for shot in shots]
    sequences = [shot.get("sequence", "") for shot in shots]
    if not ids or len(set(ids)) != len(ids) or not all(rs.SHOT_ID.match(i) for i in ids):
        problems.append(f"shots need unique ids of lower-case letters, digits and hyphens; found {ids}")
    if len(set(sequences)) != len(sequences) or not all(rs.ASSET_NAME.match(s) for s in sequences):
        problems.append("shots need unique sequence names of letters, digits and underscores")
    if [shot.get("number") for shot in shots] != list(range(1, len(shots) + 1)):
        problems.append("shots must be numbered 1, 2, 3 ... in order")
    previous = None
    for shot in shots:
        label = shot.get("id", "?")
        problems += rs.validate_shot(shot, fps)
        if shot.get("kind") != "move":
            problems.append(f"{label}: every film shot is a move")
        if shot.get("zone") not in data["zones"]:
            problems.append(f"{label}: unknown zone {shot.get('zone')!r}")
        look = looks.get(shot.get("look"))
        if look is None or shot.get("look") == "golden-hour-lights-off":
            problems.append(f"{label}: look must be one of lighting.json's looks for pictures")
        elif data["zones"].get(shot.get("zone"), {}).get("floor") == "UF" and look["fixtures_on"]:
            problems.append(f"{label}: the upper floor is filmed only with the lights off (bedside lamps unlit, D050)")
        transition = shot.get("transition_in")
        if transition not in TRANSITIONS:
            problems.append(f"{label}: transition_in must be one of {TRANSITIONS}")
        elif previous is None and transition != "fade-in":
            problems.append(f"{label}: the film opens with a fade-in")
        elif previous is not None and transition == "fade-in":
            problems.append(f"{label}: only the first shot fades in")
        elif previous is not None and (transition == "dissolve") != (previous.get("look") != shot.get("look")):
            problems.append(f"{label}: a dissolve where, and only where, the look (time of day) changes")
        if shot.get("kind") == "move" and transition == "dissolve" and shot.get("seconds", 0) < 2 * data["dissolve_s"]:
            problems.append(f"{label}: too short for its dissolve")
        previous = shot
    return problems


# ---------------------------------------------------------------- the scene

def house_boxes():
    """(name, box) of every exported object of the house, in house metres."""
    boxes = []
    groups = json.loads(GROUPS.read_text(encoding="utf-8"))
    for group in groups["groups"]:
        spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
        record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
        boxes += [(f"{group['id']} {o['name']}", tuple(map(tuple, o["bounds_m"]))) for o in record["objects"]
                  if "bounds_m" in o]
    return boxes


def staging_boxes():
    """(name, box) of every staged piece, its local extent turned and moved (as scripts/test_staging.py)."""
    staging = json.loads(STAGING.read_text(encoding="utf-8"))
    boxes = []
    for piece in staging["pieces"]:
        spec = staging["models"][piece["model"]]
        low, high = sp.extent(sp.PIECES[piece["model"]]) if spec["source"] == "built" else spec["local_extent_m"]
        x0, y0, x1, y1 = sp.footprint((low, high), piece["location_m"], piece["facing_deg"])
        z = piece["location_m"][2]
        boxes.append((f"staging {piece['name']}", ((x0, y0, z + low[2]), (x1, y1, z + high[2]))))
    return boxes


def neighbour_boxes(site, grading):
    """(name, box) of the copies of the house on the street's other lots and of the existing houses behind."""
    layout = site["layout"]
    shell = json.loads((ROOT / site["neighbours"]["shell"]).read_text(encoding="utf-8"))
    (x0, y0, z0), (x1, y1, z1) = shell["bounds_m"]
    boxes = []
    for lot in sn.copies(layout):
        corners = [lot.place(layout, x, y) for x in (x0, x1) for y in (y0, y1)]
        dz = grading.lot_delta(lot.index)
        xs, ys = [c[0] for c in corners], [c[1] for c in corners]
        side = "across" if lot.across else "this side"
        boxes.append((f"copy lot {lot.index} {side}", ((min(xs), min(ys), z0 + dz), (max(xs), max(ys), z1 + dz))))
    existing = json.loads((ROOT / site["neighbours"]["existing"]).read_text(encoding="utf-8"))
    spec = site["neighbours"]
    for k, ring in enumerate(existing["footprints"]):
        ground = [sd.ground_z(grading, x, y) for x, y in ring]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        boxes.append((f"existing house {k + 1}", ((min(xs), min(ys), min(ground) - spec["existing_sink_m"]),
                                                  (max(xs), max(ys), max(ground) + spec["existing_height_m"]))))
    return boxes


class Scene:
    """Everything a camera place is checked against."""

    def __init__(self):
        self.house = house_boxes()
        self.staging = staging_boxes()
        site = sd.load_site()
        self.grading = sd.Grading(site, sd.Terrain(site))
        self.neighbours = neighbour_boxes(site, self.grading)
        self.plans = {}
        for floor, (prefix, _) in INSIDE_FLOORS.items():
            shell = [box for name, box in self.house if name.startswith(prefix)]
            self.plans[floor] = (min(b[0][0] for b in shell), min(b[0][1] for b in shell),
                                 max(b[1][0] for b in shell), max(b[1][1] for b in shell))

    def ground(self, x, y) -> float:
        return sd.ground_z(self.grading, x, y)


# ---------------------------------------------------------------- checks

def check_shot(scene: Scene, data: dict, shot: dict) -> dict:
    """The shot's worst clearance, heights, speed and turn against its zone, and the problems found."""
    zone = data["zones"][shot["zone"]]
    fps = data["frame_rate"]
    floor = zone.get("floor") if shot["zone"].startswith("inside") else None
    boxes = scene.house + scene.staging if floor else scene.house + scene.neighbours
    worst = (math.inf, None, None)
    heights = []
    outside_plan = 0
    for frame, point_cm in enumerate(rs.camera_points_cm(shot, fps)):
        point = rs.house_m(point_cm)
        if floor:
            x0, y0, x1, y1 = scene.plans[floor]
            outside_plan += not (x0 < point[0] < x1 and y0 < point[1] < y1)
            heights.append(point[2] - INSIDE_FLOORS[floor][1])
        else:
            heights.append(point[2] - scene.ground(point[0], point[1]))
        gap, name = rs.nearest(point, boxes)
        if gap < worst[0]:
            worst = (gap, name, frame)
    profile = rs.motion_profile(shot, fps, SAMPLES_PER_FRAME)
    problems = []
    if outside_plan:
        problems.append(f"{outside_plan} frames outside the floor's outline box")
    if worst[0] < zone["min_clearance_m"]:
        problems.append(f"{worst[0]:.2f} m from {worst[1]} at frame {worst[2]} (needs {zone['min_clearance_m']} m)")
    if min(heights) < zone["min_height_m"] or max(heights) > zone["max_height_m"]:
        problems.append(f"height {min(heights):.2f}-{max(heights):.2f} m (zone {zone['min_height_m']}-{zone['max_height_m']})")
    if profile["max_speed_m_s"] > zone["max_speed_m_s"]:
        problems.append(f"top speed {profile['max_speed_m_s']:.2f} m/s (zone {zone['max_speed_m_s']})")
    if profile["max_turn_deg_s"] > zone["max_turn_deg_s"]:
        problems.append(f"top turn {profile['max_turn_deg_s']:.1f} deg/s (zone {zone['max_turn_deg_s']})")
    return {"id": shot["id"], "number": shot["number"], "zone": shot["zone"], "look": shot["look"],
            "frames": rs.frame_count(shot, fps), "clearance_m": round(worst[0], 3), "nearest": worst[1],
            "height_m": [round(min(heights), 3), round(max(heights), 3)],
            "fov_deg": round(rs.horizontal_fov_deg(shot["focal_length_mm"], data["filmback_mm"][0]), 1),
            **profile, "problems": problems, "ok": not problems}


def timeline(data: dict) -> dict:
    """Each shot's start and end in the film (seconds), the end card after the last shot, and the running time."""
    rows, clock = [], 0.0
    for shot in data["shots"]:
        if shot["transition_in"] == "dissolve":
            clock -= data["dissolve_s"]
        rows.append({"id": shot["id"], "start_s": round(clock, 3), "end_s": round(clock + shot["seconds"], 3)})
        clock += shot["seconds"]
    end_card = next((c for c in data["cards"] if "after_shot" in c), None)
    if end_card:
        rows.append({"id": f"card {end_card['id']}", "start_s": round(clock, 3), "end_s": round(clock + end_card["seconds"], 3)})
        clock += end_card["seconds"]
    return {"rows": rows, "total_s": round(clock, 3), "frames": round(clock * data["frame_rate"]),
            "shot_frames": sum(rs.frame_count(s, data["frame_rate"]) for s in data["shots"])}


def report(data: dict, scene: Scene = None) -> dict:
    scene = scene or Scene()
    problems = validate(data, lighting(data)["looks"])
    shots = [] if problems else [check_shot(scene, data, shot) for shot in data["shots"]]
    return {"data_problems": problems, "shots": shots, "timeline": None if problems else timeline(data),
            "ok": not problems and all(s["ok"] for s in shots)}


# ---------------------------------------------------------------- plans

def draw_plans(data: dict, scene: Scene, folder: Path) -> list:
    """One plan per area (ground floor, upper floor, the street) with each shot's path and its view at start and end."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    folder.mkdir(parents=True, exist_ok=True)
    fps, width_mm = data["frame_rate"], data["filmback_mm"][0]
    areas = {"GF": ("Ground floor", ("inside-GF",), lambda b: b[0][2] < 2.3 and b[1][2] > 0.3, (-1.5, 9.0, 4.5, 17.0)),
             "UF": ("Upper floor", ("inside-UF",), lambda b: b[0][2] < 4.9 and b[1][2] > 2.9, (-1.5, 9.0, -1.0, 17.0)),
             "site": ("Outside", ("outside", "raised", "aerial"), None, (-40.0, 48.0, -60.0, 60.0))}
    written = []
    for key, (title, zones, cut, (x0, x1, y0, y1)) in areas.items():
        fig, ax = plt.subplots(figsize=(9, 9 * (y1 - y0) / (x1 - x0)) if key != "site" else (11, 12))
        if key == "site":
            for name, ((bx0, by0, _), (bx1, by1, _)) in scene.neighbours + [("house", (scene.plans["GF"][:2] + (0,), scene.plans["GF"][2:] + (0,)))]:
                ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, color="#c9c4b8" if name != "house" else "#7a7a7a"))
        else:
            for name, ((bx0, by0, bz0), (bx1, by1, bz1)) in scene.house + scene.staging:
                if cut((( bx0, by0, bz0), (bx1, by1, bz1))) and (bx1 - bx0) * (by1 - by0) < 30:
                    ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, color="#b9b9b9" if name.startswith("staging") else "#5b5b5b", lw=0))
        for shot in data["shots"]:
            if shot["zone"] not in zones:
                continue
            points = [rs.house_m(p) for p in rs.camera_points_cm(shot, fps)]
            colour = {"golden-hour": "#d98a00", "day": "#1f5fbf", "twilight": "#7a3db8"}.get(shot["look"], "black")
            ax.plot([p[0] for p in points], [p[1] for p in points], color=colour, lw=2)
            half = rs.horizontal_fov_deg(shot["focal_length_mm"], width_mm) / 2
            reach = 2.5 if key != "site" else 14.0
            for frame, alpha in ((0, 0.18), (len(points) - 1, 0.35)):
                location, rotation = rs.pose_at(shot, frame, fps)
                px, py, _ = rs.house_m(location)
                yaw = -rotation[1]  # Unreal yaw to a plan angle in house metres (Y negated)
                for side in (-half, half):
                    a = math.radians(yaw + side)
                    ax.plot([px, px + reach * math.cos(a)], [py, py + reach * math.sin(a)], color=colour, alpha=alpha + 0.3, lw=1)
            ax.annotate(str(shot["number"]), rs.house_m(rs.camera_points_cm(shot, fps)[0])[:2], fontsize=11, weight="bold",
                        color=colour, xytext=(4, 4), textcoords="offset points")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m): the street and the front at the bottom, the rear at the top")
        ax.set_title(f"S18 shots: {title}. Path from the number; lines show the view at the start (faint) and end."
                     "\nOrange golden hour, blue day, purple twilight", fontsize=10)
        path = folder / f"s18-shots-{key}.png"
        fig.savefig(path, dpi=110, bbox_inches="tight")
        plt.close(fig)
        written.append(path)
    return written


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="cinematic_shots.py")
    parser.add_argument("--data", default=str(DATA))
    parser.add_argument("--json", help="write the report here")
    parser.add_argument("--plans", help="draw the plans into this folder")
    args = parser.parse_args(argv)
    data = load(args.data)
    scene = Scene()
    result = report(data, scene)
    for problem in result["data_problems"]:
        print("DATA:", problem)
    for row in result["shots"]:
        print(f"{row['number']:>2} {row['id']:<16} {row['look']:<12} {row['zone']:<10} {row['frames']:>4} fr  "
              f"clear {row['clearance_m']:5.2f} m ({row['nearest']})  height {row['height_m'][0]:.2f}-{row['height_m'][1]:.2f}  "
              f"{row['max_speed_m_s']:.2f} m/s  {row['max_turn_deg_s']:4.1f} deg/s  {'ok' if row['ok'] else '; '.join(row['problems'])}")
    if result["timeline"]:
        t = result["timeline"]
        print(f"running time {t['total_s']} s ({t['frames']} frames at {data['frame_rate']} fps); "
              f"{t['shot_frames']} shot frames to render")
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.plans:
        for path in draw_plans(data, scene, Path(args.plans)):
            print("plan:", path)
    print("PASS" if result["ok"] else "FAIL")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
