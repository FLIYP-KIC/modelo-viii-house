"""Read-only room audit. Run through run_room_audit.py, never save the input file.

Measures the model against evidence/v3/room-expectations.json: distances between
object faces or centres, object extents and levels compared with drawing dimension
strings, plus presence of elements the drawings show. Every check reports ok, wrong,
missing or error; a finding is a result, not a script failure.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
AXES = {"x": 0, "y": 1, "z": 2}
FT_IN = re.compile(r"^(-)?(?:(\d+)')?-?(?:(\d+(?:\.\d+)?)\")?$")
parser = argparse.ArgumentParser()
parser.add_argument("--spec", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
spec = json.loads((ROOT / args.spec).read_text(encoding="utf-8"))
source = Path(bpy.data.filepath).resolve()


def metres(text):
    match = FT_IN.match(text.replace(" ", ""))
    if not match or not (match.group(2) or match.group(3)):
        raise ValueError(f"not a feet-inches dimension: {text}")
    feet = float(match.group(2) or 0) + float(match.group(3) or 0) / 12
    return (-feet if match.group(1) else feet) * 0.3048


def feet_inches(value):
    inches = round(abs(value) / 0.0254 * 8) / 8
    feet, rest = divmod(inches, 12)
    sign = "-" if value < 0 else ""
    return f"{sign}{int(feet)}'-{rest:g}\""


def bounds(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        vertices = [evaluated.matrix_world @ vertex.co for vertex in mesh.vertices]
        if not vertices:
            raise ValueError(f"no evaluated vertices: {obj.name}")
        low = Vector(tuple(min(v[i] for v in vertices) for i in range(3)))
        high = Vector(tuple(max(v[i] for v in vertices) for i in range(3)))
        return low, high
    finally:
        evaluated.to_mesh_clear()


def face(scene, depsgraph, name, side, axis):
    obj = scene.objects.get(name)
    if obj is None:
        raise KeyError(f"object not found: {name}")
    if side not in ("min", "max", "center"):
        raise ValueError(f"unknown face side: {side}")
    low, high = bounds(obj, depsgraph)
    if side == "center":
        return (low[AXES[axis]] + high[AXES[axis]]) / 2
    return (low if side == "min" else high)[AXES[axis]]


def measure(scene, depsgraph, rule):
    kind = rule["type"]
    if kind == "distance":
        start = face(scene, depsgraph, rule["from"][0], rule["from"][1], rule["axis"])
        end = face(scene, depsgraph, rule["to"][0], rule["to"][1], rule["axis"])
        return end - start
    if kind == "extent":
        return face(scene, depsgraph, rule["object"], "max", rule["axis"]) - face(scene, depsgraph, rule["object"], "min", rule["axis"])
    if kind == "level":
        return face(scene, depsgraph, rule["object"], rule["side"], "z")
    raise ValueError(f"unknown measure type: {kind}")


def element_positions(scene, rule):
    """Placed engineer-sheet elements against their table: plan distance on each object's checked axes."""
    table = json.loads((ROOT / rule["table"]).read_text(encoding="utf-8"))["elements"]
    ids = [o["element_id"] for o in scene.objects if "element_id" in o.keys()]
    placed = {o["element_id"]: o for o in scene.objects if "element_id" in o.keys()}
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    missing = [r["id"] for r in table if r["id"] not in placed]
    outside, unchecked = [], []
    for r in table:
        o = placed.get(r["id"])
        if o is None:
            continue
        here = o.matrix_world.translation
        axes = str(o.get("position_axes", "xy"))
        moved = "slid_along_wall_m" in o.keys() or "shifted_m" in o.keys()
        if not axes:
            unchecked.append(r["id"])
        delta = max([abs(here[AXES[a]] - r[f"{a}_m"]) for a in axes] or [0.0])
        # Checked axes within tolerance; every item within the placement reach; an unchecked axis must say why it moved.
        if delta > rule["tolerance_m"] or math.hypot(here.x - r["x_m"], here.y - r["y_m"]) > rule["max_offset_m"] or (len(axes) < 2 and not moved and o.get("wall") is None):
            outside.append({"id": r["id"], "delta_cm": round(delta * 100, 1), "offset_m": round(math.hypot(here.x - r["x_m"], here.y - r["y_m"]), 3)})
    status = "missing" if missing else "wrong" if outside or duplicates else "ok"
    return {"actual": len(table) - len(missing), "missing": missing[:20], "missing_count": len(missing), "outside": outside,
            "duplicates": duplicates, "unchecked_axes": unchecked, "status": status}


def run_check(scene, depsgraph, check, tolerance):
    rule = check["measure"]
    row = {key: check[key] for key in ("id", "area", "what", "sheet", "pdf_page", "expected")}
    if "note" in check:
        row["note"] = check["note"]
    try:
        if rule["type"] == "present":
            names = [o.name for o in scene.objects]
            found = [n for n in rule["names"] if n in names or any(m.startswith(n + " | ") for m in names)]
            row.update(actual=len(found), missing=[n for n in rule["names"] if n not in found])
            row["status"] = "ok" if len(found) == len(rule["names"]) else "missing"
        elif rule["type"] == "element_positions":
            row.update(element_positions(scene, rule))
        elif rule["type"] == "keywords":
            hits = sorted(o.name for o in scene.objects if any(k in o.name.lower() for k in rule["keywords"]))
            row.update(actual=len(hits), matches=hits[:20], status="ok" if hits else "missing")
        else:
            expected = metres(check["expected"])
            actual = measure(scene, depsgraph, rule)
            delta = actual - expected
            if "tolerance_m" in check:
                tolerance = row["tolerance_m"] = check["tolerance_m"]
            row.update(expected_m=round(expected, 4), actual_m=round(actual, 4), actual_ft_in=feet_inches(actual),
                       delta_cm=round(delta * 100, 1), status="ok" if abs(delta) <= tolerance else "wrong")
    except (KeyError, ValueError) as error:
        row.update(status="error", error=str(error))
    return row


report = {
    "schema_version": 1,
    "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "blender_version": bpy.app.version_string,
    "input_model": source.relative_to(ROOT).as_posix(),
    "input_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "spec": args.spec,
    "tolerance_m": spec["tolerance_m"],
    "scope": "Read-only comparison with drawing dimension strings and element presence; see the spec's not_checked list",
    "results": [],
}
try:
    scene = bpy.data.scenes.get(spec["model_scene"])
    if scene is None:
        raise KeyError(f"scene not found: {spec['model_scene']}")
    bpy.context.window.scene = scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    report["results"] = [run_check(scene, depsgraph, c, spec["tolerance_m"]) for c in spec["checks"]]
    counts = {}
    for row in report["results"]:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    report["summary"] = counts
    report["not_checked"] = spec.get("not_checked", [])
    report["status"] = "error" if counts.get("error") else "ran"
except Exception as error:
    report["status"] = "error"
    report["error"] = repr(error)
finally:
    output = (ROOT / args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
if report["status"] == "error":
    raise SystemExit(1)
