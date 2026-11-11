"""Camera and render maths for the S11 stills and clip (plan S11 step 6), shared by the Unreal script
(scripts/unreal/render_s11.py) and the offline test (scripts/test_render_s11.py). Standard library only, no Unreal.

Data: unreal/cinematics/s11_renders.json. Unreal centimetres; a rotation is [pitch, yaw, roll] in degrees, and its
forward vector is (cos pitch cos yaw, cos pitch sin yaw, sin pitch) (as in lighting_math). The house's frame is
Blender's in metres, with Y negated relative to Unreal (PIPE-001).

Conventions read in the UE 5.8.4 source:
- A cine camera's horizontal field of view is 2 atan(sensor width / (2 focal length)) (CineCameraComponent.cpp,
  GetHorizontalFieldOfView).
- A level sequence key with cubic interpolation and flat (zero) tangents on both ends evaluates as a Bezier curve whose
  inner control points sit on the end values (MovieSceneDoubleChannel / RichCurve), which is smoothstep:
  v0 + (v1 - v0) (3t^2 - 2t^3). So the camera is fastest half-way, at 1.5 times its average speed.
- Movie Render Queue renders the playback range [start, end) and names files from the output setting's format; this
  project uses "{job_name}.{frame_number}" with four digits, so a shot "clip" writes clip.0000.png ... clip.0287.png.
"""

import json
import math
from pathlib import Path
import re
import struct

ASSET_NAME = re.compile(r"^[A-Za-z0-9_]+$")
SHOT_ID = re.compile(r"^[a-z][a-z0-9-]*$")
KINDS = ("still", "move")
ANTI_ALIASING = ("none", "tsr")
FOCUS = ("none", "look_at")
PRESET_KEYS = {"spatial_samples", "temporal_samples", "anti_aliasing", "warm_up_renders", "warm_up_ticks",
               "cinematic_quality", "fully_load_textures", "lod_zero"}
LIMIT_KEYS = {"min_clearance_m", "min_eye_height_m", "max_eye_height_m", "max_speed_m_s", "max_turn_deg_s"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FRAME_DIGITS = 4
CIRCLE_OF_CONFUSION_MM = 0.03  # full-frame convention for depth of field


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- directions

def forward(pitch_deg: float, yaw_deg: float) -> tuple:
    p, y = math.radians(pitch_deg), math.radians(yaw_deg)
    return (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))


def rotation_to(location_cm, target_cm) -> list:
    """[pitch, yaw, 0] that points a camera at location_cm toward target_cm."""
    dx, dy, dz = (float(t) - float(c) for t, c in zip(target_cm, location_cm))
    flat = math.hypot(dx, dy)
    if flat < 1e-6 and abs(dz) < 1e-6:
        raise ValueError("the camera and its target are at the same place")
    return [math.degrees(math.atan2(dz, flat)), math.degrees(math.atan2(dy, dx)), 0.0]


def pose_rotation(pose: dict) -> list:
    """A pose's [pitch, yaw, roll]: its rotation_deg, or the rotation toward its look_at_cm."""
    if "rotation_deg" in pose:
        return [float(v) for v in pose["rotation_deg"]]
    return rotation_to(pose["location_cm"], pose["look_at_cm"])


def distance_cm(a, b) -> float:
    return math.dist([float(v) for v in a], [float(v) for v in b])


def house_m(location_cm) -> tuple:
    """Unreal centimetres to the house's metres (Y negated)."""
    return (location_cm[0] / 100.0, -location_cm[1] / 100.0, location_cm[2] / 100.0)


def unreal_cm(location_m) -> tuple:
    return (location_m[0] * 100.0, -location_m[1] * 100.0, location_m[2] * 100.0)


# ---------------------------------------------------------------- lens

def horizontal_fov_deg(focal_mm: float, sensor_width_mm: float) -> float:
    return math.degrees(2.0 * math.atan(sensor_width_mm / (2.0 * focal_mm)))


def focus_distance_cm(shot: dict):
    """The manual focus distance of a still that focuses on its look_at point, else None (focus off)."""
    if shot.get("focus") != "look_at":
        return None
    return distance_cm(shot["location_cm"], shot["look_at_cm"])


def depth_of_field_cm(focal_mm: float, f_number: float, distance: float, coc_mm: float = CIRCLE_OF_CONFUSION_MM):
    """(near, far) limits of acceptable sharpness in cm, by the thin-lens hyperfocal formulas; far is inf past the
    hyperfocal distance."""
    hyperfocal = (focal_mm * focal_mm / (f_number * coc_mm) + focal_mm) / 10.0
    near = distance * (hyperfocal - focal_mm / 10.0) / (hyperfocal + distance - 2 * focal_mm / 10.0)
    far = math.inf if distance >= hyperfocal else distance * (hyperfocal - focal_mm / 10.0) / (hyperfocal - distance)
    return near, far


# ---------------------------------------------------------------- motion

def frame_count(shot: dict, fps: int) -> int:
    """Frames the shot renders: one for a still, seconds x fps for a move."""
    if shot["kind"] == "still":
        return 1
    frames = shot["seconds"] * fps
    if abs(frames - round(frames)) > 1e-9:
        raise ValueError(f"{shot['id']}: {shot['seconds']} s is not a whole number of frames at {fps} fps")
    return int(round(frames))


def key_frames(shot: dict, fps: int) -> tuple:
    """(first, last) frame of a move's two keys: the last rendered frame lands exactly on the end pose."""
    return 0, frame_count(shot, fps) - 1


def smoothstep(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def pose_at(shot: dict, frame: float, fps: int) -> tuple:
    """(location_cm, rotation_deg) of a move at a frame, as the level sequence evaluates it."""
    first, last = key_frames(shot, fps)
    s = smoothstep((frame - first) / (last - first))
    start, end = shot["start"], shot["end"]
    a, b = pose_rotation(start), pose_rotation(end)
    location = [p + (q - p) * s for p, q in zip(start["location_cm"], end["location_cm"])]
    rotation = [p + (q - p) * s for p, q in zip(a, b)]
    return location, rotation


def motion_profile(shot: dict, fps: int, steps_per_frame: int = 4) -> dict:
    """Path length, total turn, and the fastest move and turn of a move, sampled finer than its frames."""
    first, last = key_frames(shot, fps)
    samples = (last - first) * steps_per_frame
    dt = 1.0 / (fps * steps_per_frame)
    poses = [pose_at(shot, first + i / steps_per_frame, fps) for i in range(samples + 1)]
    speeds, turns = [], []
    for (l0, r0), (l1, r1) in zip(poses, poses[1:]):
        speeds.append(math.dist(l0, l1) / 100.0 / dt)
        turns.append(max(abs(b - a) for a, b in zip(r0, r1)) / dt)
    start, end = poses[0], poses[-1]
    return {"path_m": round(math.dist(start[0], end[0]) / 100.0, 4),
            "turn_deg": round(max(abs(b - a) for a, b in zip(start[1], end[1])), 4),
            "seconds": round((last - first) / fps, 4),
            "max_speed_m_s": round(max(speeds), 4), "max_turn_deg_s": round(max(turns), 4)}


def camera_points_cm(shot: dict, fps: int) -> list:
    """Every place the camera is during the shot: one for a still, each frame for a move."""
    if shot["kind"] == "still":
        return [list(shot["location_cm"])]
    first, last = key_frames(shot, fps)
    return [pose_at(shot, frame, fps)[0] for frame in range(first, last + 1)]


# ---------------------------------------------------------------- clearance

def box_gap_m(point_m, box) -> float:
    """Distance from a point to an axis-aligned box ((x0, y0, z0), (x1, y1, z1)); 0 inside it."""
    low, high = box
    return math.sqrt(sum(max(lo - p, 0.0, p - hi) ** 2 for p, lo, hi in zip(point_m, low, high)))


def nearest(point_m, boxes) -> tuple:
    """(gap, name) of the closest named box [(name, box)]."""
    return min(((box_gap_m(point_m, box), name) for name, box in boxes), default=(math.inf, None))


# ---------------------------------------------------------------- outputs

def preset_for(data: dict, preset: str, kind: str) -> dict:
    if preset not in data["presets"]:
        raise ValueError(f"unknown preset {preset!r}; known: {sorted(data['presets'])}")
    return data["presets"][preset][kind]


def frame_name(shot_id: str, frame: int) -> str:
    return f"{shot_id}.{frame:0{FRAME_DIGITS}d}.png"


def expected_files(shot: dict, fps: int) -> list:
    return [frame_name(shot["id"], frame) for frame in range(frame_count(shot, fps))]


def png_info(path: Path) -> dict:
    """Width, height, bit depth and colour type from a PNG's header chunk; raises ValueError if it is not a PNG."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        raise ValueError(f"{Path(path).name} is not a PNG")
    width, height, depth, colour = struct.unpack(">IIBB", head[16:26])
    return {"width": width, "height": height, "bit_depth": depth, "colour_type": colour}


def check_frames(folder: Path, shot: dict, fps: int, size) -> dict:
    """Compare a shot's output folder with the frames it should hold: names, PNG header, size and bit depth."""
    want = expected_files(shot, fps)
    found = sorted(p.name for p in Path(folder).glob(f"{shot['id']}.*.png")) if Path(folder).is_dir() else []
    missing = sorted(set(want) - set(found))
    extra = sorted(set(found) - set(want))
    wrong = []
    total = 0
    for name in sorted(set(want) & set(found)):
        path = Path(folder) / name
        total += path.stat().st_size
        try:
            info = png_info(path)
        except ValueError as error:
            wrong.append(f"{name}: {error}")
            continue
        if [info["width"], info["height"]] != list(size) or info["bit_depth"] != 8:
            wrong.append(f"{name}: {info['width']}x{info['height']}, {info['bit_depth']}-bit")
    return {"expected": len(want), "found": len(found), "missing": missing[:10], "missing_count": len(missing),
            "extra": extra[:10], "wrong": wrong[:10], "wrong_count": len(wrong), "bytes": total,
            "ok": not missing and not extra and not wrong}


# ---------------------------------------------------------------- validation

def validate(data: dict) -> list:
    """Problems with the data's shape and values; an empty list when it is usable."""
    problems = []
    for key in ("map", "sublevel", "content"):
        if not str(data.get(key, "")).startswith("/Game/House/"):
            problems.append(f"{key} must be under /Game/House/")
    if not data.get("label_prefix", "").endswith(" "):
        problems.append("label_prefix must end with a space")
    if data.get("frame_rate") not in (24, 25, 30):
        problems.append("frame_rate must be 24, 25 or 30")
    width, height = data.get("resolution_px", (0, 0))
    sensor_w, sensor_h = data.get("filmback_mm", (0, 0))
    if not (width and height and sensor_h) or abs(width / height - sensor_w / sensor_h) > 1e-3:
        problems.append("resolution_px and filmback_mm must have the same aspect ratio")
    ids = [shot.get("id", "") for shot in data.get("shots", [])]
    if not ids or len(set(ids)) != len(ids) or not all(SHOT_ID.match(i) for i in ids):
        problems.append(f"shots need unique ids of lower-case letters, digits and hyphens; found {ids}")
    sequences = [shot.get("sequence", "") for shot in data.get("shots", [])]
    if len(set(sequences)) != len(sequences) or not all(ASSET_NAME.match(s) for s in sequences):
        problems.append(f"shots need unique sequence names of letters, digits and underscores; found {sequences}")
    for shot in data.get("shots", []):
        problems += validate_shot(shot, data.get("frame_rate", 24))
    presets = data.get("presets", {})
    if not {"draft", "final"} <= set(presets):
        problems.append("presets needs draft and final")
    for name, preset in presets.items():
        for kind in KINDS:
            problems += [f"preset {name} {kind}: {p}" for p in validate_preset(preset.get(kind, {}))]
    limits = data.get("limits", {})
    if not LIMIT_KEYS <= set(limits) or not all(isinstance(limits[k], (int, float)) and limits[k] > 0 for k in LIMIT_KEYS):
        problems.append(f"limits needs positive numbers for {sorted(LIMIT_KEYS)}")
    return problems


def validate_pose(pose: dict) -> list:
    if len(pose.get("location_cm", [])) != 3:
        return ["location_cm needs 3 values"]
    if ("rotation_deg" in pose) == ("look_at_cm" in pose):
        return ["give exactly one of rotation_deg and look_at_cm"]
    if "rotation_deg" in pose and len(pose["rotation_deg"]) != 3:
        return ["rotation_deg needs [pitch, yaw, roll]"]
    if "look_at_cm" in pose and len(pose["look_at_cm"]) != 3:
        return ["look_at_cm needs 3 values"]
    return []


def validate_shot(shot: dict, fps: int) -> list:
    label = shot.get("id", "?")
    problems = []
    if shot.get("kind") not in KINDS:
        return [f"{label}: kind must be one of {KINDS}"]
    poses = [shot] if shot["kind"] == "still" else [shot.get("start", {}), shot.get("end", {})]
    for pose in poses:
        problems += [f"{label}: {p}" for p in validate_pose(pose)]
    if shot["kind"] == "move":
        try:
            if frame_count(shot, fps) < 2:
                problems.append(f"{label}: a move needs at least two frames")
        except (KeyError, TypeError, ValueError) as error:
            problems.append(f"{label}: {error}")
        if shot.get("focus") == "look_at":
            problems.append(f"{label}: a move keeps focus off (no focus pulls)")
        if not problems:
            turns = [abs(b - a) for a, b in zip(pose_rotation(shot["start"]), pose_rotation(shot["end"]))]
            if max(turns) > 180:
                problems.append(f"{label}: start and end angles differ by over 180 degrees; the keys are interpolated "
                                "as numbers, so write the end angle on the same side (for example 190, not -170)")
    if shot.get("focus") not in FOCUS:
        problems.append(f"{label}: focus must be one of {FOCUS}")
    if shot.get("focus") == "look_at" and "look_at_cm" not in shot:
        problems.append(f"{label}: focus on look_at needs look_at_cm")
    if not 4 <= shot.get("focal_length_mm", 0) <= 1000 or not 1.2 <= shot.get("aperture_f", 0) <= 22:
        problems.append(f"{label}: focal length 4-1000 mm and aperture f/1.2-22 (the cine camera's default lens)")
    return problems


def validate_preset(preset: dict) -> list:
    problems = []
    if set(preset) != PRESET_KEYS:
        return [f"keys must be {sorted(PRESET_KEYS)}"]
    for key in ("spatial_samples", "temporal_samples"):
        if not isinstance(preset[key], int) or not 1 <= preset[key] <= 256:
            problems.append(f"{key} must be a whole number 1-256")
    for key in ("warm_up_renders", "warm_up_ticks"):
        if not isinstance(preset[key], int) or not 0 <= preset[key] <= 600:
            problems.append(f"{key} must be a whole number 0-600")
    if preset["anti_aliasing"] not in ANTI_ALIASING:
        problems.append(f"anti_aliasing must be one of {ANTI_ALIASING}")
    for key in ("cinematic_quality", "fully_load_textures", "lod_zero"):
        if not isinstance(preset[key], bool):
            problems.append(f"{key} must be true or false")
    return problems
