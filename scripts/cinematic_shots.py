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

It also holds what scripts/unreal/render_s18.py renders (S19 step 3, D065): the four render routes (RENDER_ROUTES), each
route's Movie Render Queue jobs (render_jobs) and the check of the frames they write (check_render_frames), so the job
lists and file names are tested here, without Unreal.
"""

import argparse
import json
import math
import re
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
EASINGS = ("linear", "ease-out")
LATERAL = ("right", "left")
MIN_TRUCK_M, MIN_PAN_DEG = 0.2, 3.0  # below these a shot has no sideways screen direction
MIN_PATH_M, MIN_TURN_DEG = 0.15, 8.0  # every shot visibly moves
TOP_KEYS = ("map", "sublevel", "content", "label_prefix", "lighting_file", "frame_rate", "resolution_px", "storyboard_px",
            "filmback_mm", "output_folder", "zones", "shots", "cards", "presets", "stills", "dissolve_s",
            "lateral_direction", "bedside_lamps_lit", "outliner_folder", "sun_label", "scale_cube", "delivery",
            "music")
ZONE_KEYS = {"min_clearance_m", "min_height_m", "max_height_m", "max_speed_m_s", "max_turn_deg_s"}
# What --render <route> makes (S19 step 3, D065). "jobs": "storyboard" is each shot's first and last frame (and an
# eased shot's middle) as one-frame jobs; "shots" is one job per shot over its whole playback range; "stills" is one
# one-frame job at the middle frame of each shot listed under "stills". "size" names the data's picture size.
RENDER_ROUTES = {
    "storyboard": {"preset": "storyboard", "kind": None, "size": "storyboard_px", "jobs": "storyboard",
                   "what": "the first and last frame of each shot (the middle too if eased) at the storyboard size"},
    "draft": {"preset": "draft", "kind": None, "size": "resolution_px", "jobs": "shots",
              "what": "every frame of each shot at full size, one TSR pass a frame (the draft cut)"},
    "final": {"preset": "final", "kind": None, "size": "resolution_px", "jobs": "shots",
              "what": "every frame of each shot at full size with the final settings"},
    "stills": {"preset": "final", "kind": "still", "size": "resolution_px", "jobs": "stills",
               "what": "each listed still: its shot's middle frame at full size with the final still settings"},
}
BYTES_PER_PIXEL_BOUND = 4  # an 8-bit RGBA PNG is at most about its raw size; S11's 1080p frames were about 2 MB
DISK_MARGIN_BYTES = 5 * 1024 ** 3
TYPE_KEYS = {"font", "size", "line_font", "line_size", "shadow"}
FONT_NAME = re.compile(r"^[A-Za-z0-9-]+$")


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
    direction_ok = data["lateral_direction"] in LATERAL
    if not direction_ok:
        problems.append(f"lateral_direction must be one of {LATERAL}")
    if not isinstance(data["bedside_lamps_lit"], bool):
        problems.append("bedside_lamps_lit must be true or false")
    shot_problems = validate_shots(data, looks)
    problems += shot_problems
    if direction_ok and not shot_problems:  # the flow reads the poses, so they must be sound first
        problems += check_flow(data)
    for name in sorted({route["preset"] for route in RENDER_ROUTES.values()}):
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
    problems += validate_cards(data)
    problems += validate_delivery(data)
    for group in ("exterior", "rooms"):  # what still_shots and the stills route read
        if not isinstance(data["stills"].get(group), list):
            problems.append(f"stills needs a list of shot ids under {group!r}")
    for group, listed in data["stills"].items():
        if isinstance(listed, list) and set(listed) - ids:
            problems.append(f"stills {group}: unknown shots {sorted(set(listed) - ids)}")
    return problems


def validate_cards(data: dict) -> list:
    """Each card's fades and lettering (S19 step 3): a fade of 0.1 s or more that fits twice in the card, lines of
    text, and a type style whose fonts are PostScript names and whose sizes are fractions of the picture's height."""
    problems = []
    for card in data["cards"]:
        name = f"card {card.get('id')}"
        fade, seconds = card.get("fade_s"), card.get("seconds")
        if not isinstance(fade, (int, float)) or isinstance(fade, bool) or fade < 0.1 or \
                not isinstance(seconds, (int, float)) or 2 * fade > seconds:
            problems.append(f"{name}: fade_s must be 0.1 s or more and fit twice in its seconds")
        lines = card.get("lines")
        if not isinstance(lines, list) or not lines or not all(isinstance(line, str) and line.strip() for line in lines):
            problems.append(f"{name}: lines must be a list of text")
        style = card.get("type")
        if not isinstance(style, dict) or TYPE_KEYS - set(style):
            problems.append(f"{name}: type needs {sorted(TYPE_KEYS)}")
            continue
        for key in ("font", "line_font"):
            if not isinstance(style[key], str) or not FONT_NAME.match(style[key]):
                problems.append(f"{name}: type {key} must be a font's PostScript name")
        for key in ("size", "line_size"):
            if not isinstance(style[key], (int, float)) or isinstance(style[key], bool) or not 0.01 <= style[key] <= 0.2:
                problems.append(f"{name}: type {key} must be 0.01-0.2 of the picture's height")
        if not isinstance(style["shadow"], bool):
            problems.append(f"{name}: type shadow must be true or false")
    return problems


def validate_delivery(data: dict) -> list:
    """The film's file (D065): an MP4 at the data's frame rate and size with AAC stereo, and a proxy of the same
    shape; the music in ignored work/."""
    problems = []
    delivery, music = data["delivery"], data["music"]
    if delivery.get("container") != "mp4" or delivery.get("audio_codec") != "AAC-LC":
        problems.append("delivery must be an mp4 with AAC-LC audio")
    if delivery.get("audio_channels") != 2 or delivery.get("audio_sample_rate_hz") not in (44100, 48000):
        problems.append("delivery audio must be stereo at 44.1 or 48 kHz")
    if not isinstance(delivery.get("audio_bitrate_bps"), int) or not 96000 <= delivery["audio_bitrate_bps"] <= 320000:
        problems.append("delivery audio_bitrate_bps must be 96000-320000")
    for key, low, high in (("video_bitrate_bps", 5_000_000, 60_000_000), ("proxy_video_bitrate_bps", 500_000, 8_000_000)):
        if not isinstance(delivery.get(key), int) or not low <= delivery[key] <= high:
            problems.append(f"delivery {key} must be {low}-{high}")
    proxy = delivery.get("proxy_px")
    width, height = data["resolution_px"]
    if not (isinstance(proxy, list) and len(proxy) == 2 and all(isinstance(v, int) and v > 0 and v % 2 == 0 for v in proxy)
            and proxy[0] < width and abs(proxy[0] / proxy[1] - width / height) < 1e-3):
        problems.append("delivery proxy_px must be smaller even numbers in the film's shape")
    if not str(music.get("file", "")).startswith("work/") or not str(music["file"]).endswith(".wav"):
        problems.append("music file must be a .wav under work/ (ignored by Git)")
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
        elif (data["zones"].get(shot.get("zone"), {}).get("floor") == "UF" and look["fixtures_on"]
              and not data["bedside_lamps_lit"]):
            problems.append(f"{label}: an upper-floor shot with the lights on needs the bedside lamps lit "
                            "(D050 left them unlit; bedside_lamps_lit)")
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


# ---------------------------------------------------------------- motion and flow

def eased(t: float, easing: str) -> float:
    """How far along a shot is at time fraction t. "linear" moves at one speed from first frame to last, so the
    camera is already moving at every cut (D062); "ease-out" starts at twice the average speed and settles to rest,
    for the last shot only: in Unreal a cubic key pair with tangents 2 and 0 (a Hermite curve), which is
    1 - (1 - t)^2 exactly. (S11's flat-tangent smoothstep starts and stops at rest, which stops the film at every
    cut.)"""
    t = min(max(t, 0.0), 1.0)
    return t if easing == "linear" else 1.0 - (1.0 - t) ** 2


def key_span_seconds(shot: dict, fps: int) -> float:
    """Seconds from the first key to the last: the last rendered frame sits on the end pose, so (frames - 1) / fps."""
    first, last = rs.key_frames(shot, fps)
    return (last - first) / fps


def key_tangents(start_value: float, end_value: float, seconds: float, easing: str) -> tuple:
    """(leave tangent of the first key, arrive tangent of the last key) in value per second over a key span of
    `seconds` (key_span_seconds): linear keys need none (both None); ease-out is a cubic pair with tangents 2 and 0 in
    normalised time, so 2 (end - start) / seconds and 0."""
    if easing == "linear":
        return None, None
    return 2.0 * (end_value - start_value) / seconds, 0.0


def per_tick(tangent_per_second: float, ticks_per_second: float) -> float:
    """A sequence channel stores a cubic key's tangent in value per tick of the sequence's tick resolution: UE 5.8
    MovieSceneCurveChannelImpl.cpp builds the Bezier as P1 = P0 + tangent x DX / 3 with DX the key gap in ticks
    (FCubicBezierInterpolation), and the scripting key's SetLeaveTangent stores the number as given."""
    return tangent_per_second / ticks_per_second


def storyboard_jobs(shot: dict, fps: int) -> list:
    """(job name, frame) of a shot's storyboard: its first and last frame, each rendered as its own one-frame job so
    each gets its own warm-up, and for an eased shot its middle frame too (on a key the curve's shape cannot show;
    halfway through an ease-out the camera is three quarters of the way, not half). Files are named
    "<job>.<4 digits>.png"."""
    first, last = rs.key_frames(shot, fps)
    jobs = [(f"{shot['id']}-first", first), (f"{shot['id']}-last", last)]
    if shot["easing"] != "linear":
        jobs.insert(1, (f"{shot['id']}-mid", (first + last) // 2))
    return jobs


def check_storyboard_frames(folder: Path, shot: dict, fps: int, size) -> dict:
    """The shot's storyboard frames in its folder: one "<job>.<4 digits>.png" per job, PNG, the storyboard size,
    8-bit; nothing else (check_job_frames)."""
    return check_job_frames(folder, [job for job, _ in storyboard_jobs(shot, fps)], size)


# ---------------------------------------------------------------- renders (S19 step 3)

def render_size(data: dict, route: str) -> list:
    return list(data[RENDER_ROUTES[route]["size"]])


def still_shots(data: dict) -> list:
    """The shots the stills are taken from, in the order listed (exterior, then rooms), each once."""
    by_id = {shot["id"]: shot for shot in data["shots"]}
    ids = [shot_id for group in ("exterior", "rooms") for shot_id in data["stills"][group]]
    return [by_id[shot_id] for shot_id in dict.fromkeys(ids)]


def route_shots(data: dict, route: str, ids=None) -> list:
    """The shots a route renders, in order, narrowed to `ids` when given; an id the route does not render is an
    error (a still that is not on the stills list, or a shot that does not exist)."""
    shots = still_shots(data) if RENDER_ROUTES[route]["jobs"] == "stills" else list(data["shots"])
    if ids:
        unknown = sorted(set(ids) - {shot["id"] for shot in shots})
        if unknown:
            raise ValueError(f"--render {route} does not render {unknown}; it renders {[s['id'] for s in shots]}")
        shots = [shot for shot in shots if shot["id"] in ids]
    return shots


def render_jobs(data: dict, route: str, shots: list) -> list:
    """The Movie Render Queue jobs of a route for these shots, in order. Each is a dict: "name" (the job name, which
    starts each file name), "shot" (its id), "range" ([first frame, frame after the last] for a custom playback range,
    or None for the sequence's own playback range [0, frames)), "kind" and "settings" (the preset's settings for it).
    Files are "<name>.<4 digits>.png" in a folder per shot."""
    spec = RENDER_ROUTES[route]
    fps = data["frame_rate"]
    jobs = []
    for shot in shots:
        kind = spec["kind"] or shot["kind"]
        settings = rs.preset_for(data, spec["preset"], kind)
        if spec["jobs"] == "storyboard":
            pairs = [(name, [frame, frame + 1]) for name, frame in storyboard_jobs(shot, fps)]
        elif spec["jobs"] == "shots":
            pairs = [(shot["id"], None)]
        else:
            first, last = rs.key_frames(shot, fps)
            middle = (first + last) // 2
            pairs = [(f"{shot['id']}-still", [middle, middle + 1])]
        jobs += [{"name": name, "shot": shot["id"], "range": frames, "kind": kind, "settings": settings}
                 for name, frames in pairs]
    return jobs


def job_frames(job: dict, shot: dict, fps: int) -> int:
    return rs.frame_count(shot, fps) if job["range"] is None else job["range"][1] - job["range"][0]


def render_bytes_bound(data: dict, route: str, shots: list) -> int:
    """An upper bound of the disk a route's frames take (raw RGBA size), to refuse a render that cannot fit."""
    width, height = render_size(data, route)
    by_id = {shot["id"]: shot for shot in shots}
    frames = sum(job_frames(job, by_id[job["shot"]], data["frame_rate"]) for job in render_jobs(data, route, shots))
    return frames * width * height * BYTES_PER_PIXEL_BOUND


def check_job_frames(folder: Path, jobs: list, size) -> dict:
    """One-frame jobs' frames in a folder: one "<job>.<4 digits>.png" per job (Movie Render Queue's frame number under
    a custom playback range is recorded, not relied on), PNG, the given size, 8-bit; nothing else."""
    folder = Path(folder)
    found = sorted(p.name for p in folder.glob("*.png")) if folder.is_dir() else []
    pattern = re.compile(r"^(.+)\.(\d{%d})\.png$" % rs.FRAME_DIGITS)
    per_job = {job: [] for job in jobs}
    extra, wrong = [], []
    for name in found:
        match = pattern.match(name)
        if match and match.group(1) in per_job:
            per_job[match.group(1)].append(name)
        else:
            extra.append(name)
    for job, names in per_job.items():
        if len(names) > 1:
            extra.extend(names[1:])
        for name in names[:1]:
            try:
                info = rs.png_info(folder / name)
            except ValueError as error:
                wrong.append(f"{name}: {error}")
                continue
            if [info["width"], info["height"]] != list(size) or info["bit_depth"] != 8:
                wrong.append(f"{name}: {info['width']}x{info['height']}, {info['bit_depth']}-bit")
    missing = [job for job, names in per_job.items() if not names]
    return {"expected": len(jobs), "found": len(found), "files": {job: names[:1] for job, names in per_job.items()},
            "missing": missing, "extra": sorted(extra), "wrong": wrong,
            "ok": not missing and not extra and not wrong}


def check_render_frames(folder: Path, data: dict, route: str, shot: dict) -> dict:
    """The frames a route wrote for one shot, in that shot's folder: a whole shot's every frame, numbered from 0 with
    no gaps (render_shots.check_frames), or one file per one-frame job."""
    size, fps = render_size(data, route), data["frame_rate"]
    if RENDER_ROUTES[route]["jobs"] == "shots":
        return rs.check_frames(folder, shot, fps, size)
    return check_job_frames(folder, [job["name"] for job in render_jobs(data, route, [shot])], size)


def pose_at(shot: dict, frame: float, fps: int) -> tuple:
    """(location_cm, rotation_deg) at a frame, as the level sequence will evaluate it with the shot's easing."""
    first, last = rs.key_frames(shot, fps)
    s = eased((frame - first) / (last - first), shot["easing"])
    a, b = rs.pose_rotation(shot["start"]), rs.pose_rotation(shot["end"])
    location = [p + (q - p) * s for p, q in zip(shot["start"]["location_cm"], shot["end"]["location_cm"])]
    return location, [p + (q - p) * s for p, q in zip(a, b)]


def camera_points_cm(shot: dict, fps: int) -> list:
    first, last = rs.key_frames(shot, fps)
    return [pose_at(shot, frame, fps)[0] for frame in range(first, last + 1)]


def motion_profile(shot: dict, fps: int, steps_per_frame: int = SAMPLES_PER_FRAME) -> dict:
    """Path length, total turn, and the fastest move and turn, sampled finer than the frames."""
    first, last = rs.key_frames(shot, fps)
    dt = 1.0 / (fps * steps_per_frame)
    poses = [pose_at(shot, first + i / steps_per_frame, fps) for i in range((last - first) * steps_per_frame + 1)]
    speeds = [math.dist(l0, l1) / 100.0 / dt for (l0, _), (l1, _) in zip(poses, poses[1:])]
    turns = [max(abs(b - a) for a, b in zip(r0, r1)) / dt for (_, r0), (_, r1) in zip(poses, poses[1:])]
    return {"path_m": round(math.dist(poses[0][0], poses[-1][0]) / 100.0, 4),
            "turn_deg": round(max(abs(b - a) for a, b in zip(poses[0][1], poses[-1][1])), 4),
            "seconds": round((last - first) / fps, 4),
            "max_speed_m_s": round(max(speeds), 4), "max_turn_deg_s": round(max(turns), 4)}


def flow(shot: dict) -> dict:
    """The shot's move in the camera's own terms, from its start pose: push (level travel the way it faces, +),
    truck (level travel to its right, +), rise (up +) in metres; pan (turning right +) and tilt (up +) in degrees; and
    its sideways screen direction: "right" when the camera travels (or, with no travel, turns) to its right, so the
    picture slides left. Push is measured level, so a camera tilted down that rises is not pulling back. An arc (travel
    one way, turning the other to hold a subject) takes its travel's direction, as the background does on screen. The
    start pose stands for the shot: the moves are short and slow. Angles are the keyed numbers (validate_shot refuses
    a turn over 180 degrees, so no wrap). Unreal is left-handed: yaw grows from +X toward +Y, which is to the right;
    the right vector is (-sin yaw, cos yaw)."""
    (p0, y0, _), (p1, y1, _) = rs.pose_rotation(shot["start"]), rs.pose_rotation(shot["end"])
    d = [(b - a) / 100.0 for a, b in zip(shot["start"]["location_cm"], shot["end"]["location_cm"])]
    yaw = math.radians(y0)
    push = d[0] * math.cos(yaw) + d[1] * math.sin(yaw)
    truck = -d[0] * math.sin(yaw) + d[1] * math.cos(yaw)
    pan, tilt = y1 - y0, p1 - p0
    if abs(truck) >= MIN_TRUCK_M:
        lateral = "right" if truck > 0 else "left"
    elif abs(pan) >= MIN_PAN_DEG:
        lateral = "right" if pan > 0 else "left"
    else:
        lateral = None
    return {"push_m": round(push, 3), "truck_m": round(truck, 3), "rise_m": round(d[2], 3), "pan_deg": round(pan, 2),
            "tilt_deg": round(tilt, 2), "lateral": lateral}


def check_flow(data: dict) -> list:
    """The film's flow (D062): one easing that keeps the camera moving through every cut, ease-out only to end;
    every sideways move (or, with no travel, pan) the same way across the screen; no pulling back except the closing shot; every shot
    visibly moving."""
    problems = []
    shots = data["shots"]
    for index, shot in enumerate(shots):
        label, last = shot["id"], index == len(shots) - 1
        if shot.get("easing") not in EASINGS:
            problems.append(f"{label}: easing must be one of {EASINGS}")
            continue
        if shot["easing"] == "ease-out" and not last:
            problems.append(f"{label}: only the last shot eases out; the others keep moving through the cut")
        move = flow(shot)
        if move["lateral"] and move["lateral"] != data["lateral_direction"]:
            problems.append(f"{label}: moves {move['lateral']} across the screen; the film moves "
                            f"{data['lateral_direction']} (truck {move['truck_m']} m, pan {move['pan_deg']} deg)")
        if move["push_m"] < -0.3 and not last:
            problems.append(f"{label}: pulls back {-move['push_m']:.2f} m; only the closing shot pulls back")
        path = math.dist(shot["start"]["location_cm"], shot["end"]["location_cm"]) / 100.0
        turn = max(abs(b - a) for a, b in zip(rs.pose_rotation(shot["start"]), rs.pose_rotation(shot["end"])))
        if path < MIN_PATH_M and turn < MIN_TURN_DEG:
            problems.append(f"{label}: barely moves ({path:.2f} m, {turn:.1f} deg); every shot moves")
    return problems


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
    for frame, point_cm in enumerate(camera_points_cm(shot, fps)):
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
    profile = motion_profile(shot, fps)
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
            "flow": flow(shot),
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
            points = [rs.house_m(p) for p in camera_points_cm(shot, fps)]
            colour = {"golden-hour": "#d98a00", "day": "#1f5fbf", "twilight": "#7a3db8"}.get(shot["look"], "black")
            ax.plot([p[0] for p in points], [p[1] for p in points], color=colour, lw=2)
            half = rs.horizontal_fov_deg(shot["focal_length_mm"], width_mm) / 2
            reach = 2.5 if key != "site" else 14.0
            for frame, alpha in ((0, 0.18), (len(points) - 1, 0.35)):
                location, rotation = pose_at(shot, frame, fps)
                px, py, _ = rs.house_m(location)
                yaw = -rotation[1]  # Unreal yaw to a plan angle in house metres (Y negated)
                for side in (-half, half):
                    a = math.radians(yaw + side)
                    ax.plot([px, px + reach * math.cos(a)], [py, py + reach * math.sin(a)], color=colour, alpha=alpha + 0.3, lw=1)
            ax.annotate(str(shot["number"]), rs.house_m(camera_points_cm(shot, fps)[0])[:2], fontsize=11, weight="bold",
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
