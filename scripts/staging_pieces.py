"""Staging pieces built by script where no suitable CC0 model exists (S11 D028, the family room, STAGE-001; S16 D050-D053,
the bedrooms, baths, laundry and wall art), and the placement maths shared by the Blender build, the Unreal placement
and the offline tests. Pure Python.

- The parts and their materials are in staging_parts.py; S11's pieces are below, S16's furniture in
  staging_furniture.py and its framed paintings in staging_art.py. SETS keeps each session's pieces apart, so each set
  has its own build and record: rebuilding one never changes the other's .glb files already in Unreal.
- scripts/staging_build.py (run in Blender by scripts/run_staging_build.py --set s11|s16) turns a set into meshes and
  exports one .glb per piece to exports/staging/<set>/.
- scripts/unreal/staging_place.py imports those and the Poly Haven models and places them from
  unreal/staging/staging.json, with location_unreal() and yaw_unreal() below.
- scripts/test_staging.py and scripts/test_staging_s16.py check the pieces and the layout against the house's export
  records.

Local axes of every staging model, as in Blender: metres, +X across the piece, +Y away from its front (a seat's back is
at +Y), +Z up, the origin on the floor under the piece (a wall piece: on the wall, at the bottom of its back). Blender's
glTF export writes (x, z, -y) and Unreal's glTF import reads (X, Y, Z) as (X, Z, Y) (GLTFCore ConversionUtilities.h
ConvertVec3), so a model arrives in Unreal with local (x, -y, z) x 100: the same Y flip as the house's FBX groups. A
Poly Haven glTF's own front is its +Z, which is this frame's -Y, so it needs no correction.

`facing_deg` in staging.json is the direction a piece's front looks in plan, in degrees counter-clockwise from the
house's +X (0 = towards +X, 90 = towards the rear, -90 = towards the street).
"""
import math
from pathlib import Path
import sys

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:  # staging_place.py loads this file by path inside Unreal; its siblings must import too
    sys.path.append(_HERE)

import staging_art  # noqa: E402
import staging_furniture  # noqa: E402
from staging_parts import (  # noqa: E402,F401  (re-exported: the build, the placement and the tests use them here)
    ART_PREFIX, COTTON, FABRIC, JUTE, MAT_BOARD, METAL, OAK, SCREEN, Part, Prism, art_material, extent, legs, prism_mesh)

FLOOR_Z = 0.00762          # top of the ground-floor tile (group 01 export record, "Ground floor finish")
UPPER_FLOOR_Z = 2.59842    # top of the upper-floor tile (group 05 export record, "Upper floor finish": slab 2.5908 + 7.62 mm)
FLOOR_TOPS = {"GF": FLOOR_Z, "UF": UPPER_FLOOR_Z}


def sofa():
    """A plain modern three-seat sofa: 2.10 x 0.90 m, seat 0.48 m, back 0.80 m, on short oak legs."""
    w, d = 1.05, 0.45
    parts = list(legs(OAK, (-0.97, 0.97), (-0.37, 0.37), (0.0, 0.10), 0.04))
    parts += [Part("base", FABRIC, (-w, -d, 0.10), (w, d, 0.40), 0.02),
              Part("arm left", FABRIC, (-w, -d, 0.40), (-0.87, d, 0.62), 0.03),
              Part("arm right", FABRIC, (0.87, -d, 0.40), (w, d, 0.62), 0.03),
              Part("back", FABRIC, (-0.87, 0.27, 0.40), (0.87, d, 0.80), 0.03)]
    cushion = 1.74 / 3
    for i in range(3):
        x0 = -0.87 + i * cushion
        parts.append(Part(f"seat cushion {i + 1}", FABRIC, (x0 + 0.003, -0.43, 0.40), (x0 + cushion - 0.003, 0.27, 0.48), 0.035))
        parts.append(Part(f"back cushion {i + 1}", FABRIC, (x0 + 0.003, 0.12, 0.48), (x0 + cushion - 0.003, 0.27, 0.78), 0.04))
    return tuple(parts)


def dining_table():
    """An oak dining table for four: 1.60 x 0.90 x 0.75 m, 30 mm top, apron and square legs."""
    parts = [Part("top", OAK, (-0.80, -0.45, 0.72), (0.80, 0.45, 0.75), 0.004)]
    parts += [Part("apron front", OAK, (-0.69, -0.39, 0.64), (0.69, -0.37, 0.72), 0.002),
              Part("apron back", OAK, (-0.69, 0.37, 0.64), (0.69, 0.39, 0.72), 0.002),
              Part("apron left", OAK, (-0.74, -0.34, 0.64), (-0.72, 0.34, 0.72), 0.002),
              Part("apron right", OAK, (0.72, -0.34, 0.64), (0.74, 0.34, 0.72), 0.002)]
    return tuple(parts) + legs(OAK, (-0.715, 0.715), (-0.365, 0.365), (0.0, 0.72), 0.05, 0.003)


def dining_chair():
    """A plain oak dining chair: 0.45 wide, 0.47 deep, seat 0.46 m, back 0.80 m."""
    parts = [Part("seat", OAK, (-0.225, -0.25, 0.43), (0.225, 0.20, 0.46), 0.004),
             Part("backrest", OAK, (-0.172, 0.17, 0.60), (0.172, 0.19, 0.78), 0.003)]
    parts += legs(OAK, (-0.19, 0.19), (-0.215,), (0.0, 0.43), 0.035)
    parts += [Part(f"back post {i + 1}", OAK, (x - 0.0175, 0.165, 0.0), (x + 0.0175, 0.20, 0.80), 0.002)
              for i, x in enumerate((-0.19, 0.19))]
    return tuple(parts)


def counter_stool():
    """A counter stool for the island's 36" top: oak seat 0.40 x 0.40 at 0.65 m on black metal legs with a footrest."""
    parts = [Part("seat", OAK, (-0.20, -0.20, 0.62), (0.20, 0.20, 0.65), 0.006)]
    parts += legs(METAL, (-0.17, 0.17), (-0.17, 0.17), (0.0, 0.62), 0.02, 0.001)
    parts += [Part("footrest front", METAL, (-0.16, -0.18, 0.24), (0.16, -0.16, 0.26)),
              Part("footrest back", METAL, (-0.16, 0.16, 0.24), (0.16, 0.18, 0.26)),
              Part("footrest left", METAL, (-0.18, -0.16, 0.24), (-0.16, 0.16, 0.26)),
              Part("footrest right", METAL, (0.16, -0.16, 0.24), (0.18, 0.16, 0.26))]
    return tuple(parts)


def rug():
    """A flat-woven jute rug, 2.00 x 2.20 m, 8 mm thick (longer would reach the powder room's wall)."""
    return (Part("rug", JUTE, (-1.00, -1.10, 0.0), (1.00, 1.10, 0.008), 0.002),)


def tv():
    """A 65-inch flat TV on a pedestal stand (no free modern TV model exists): a 1.45 x 0.03 x 0.82 m panel (a 16:9
    picture 1.44 x 0.81 m with slim bezels) whose lower edge is 8 cm above the stand's base plate; glossy black
    screen, black metal stand."""
    return (Part("stand base", METAL, (-0.20, -0.12, 0.0), (0.20, 0.12, 0.015), 0.003),
            Part("stand neck", METAL, (-0.04, 0.015, 0.015), (0.04, 0.045, 0.30), 0.002),
            Part("panel", SCREEN, (-0.725, -0.015, 0.08), (0.725, 0.015, 0.90), 0.003))


S11_PIECES = {"sofa": sofa(), "dining_table": dining_table(), "dining_chair": dining_chair(),
              "counter_stool": counter_stool(), "rug": rug(), "tv": tv()}
if set(staging_furniture.PIECES) & set(staging_art.PIECES):
    raise RuntimeError(f"a painting and a piece share a name: {set(staging_furniture.PIECES) & set(staging_art.PIECES)}")
SETS = {"s11": S11_PIECES, "s16": {**staging_furniture.PIECES, **staging_art.PIECES}}
BUILDS = {name: {"output": f"exports/staging/{name}", "record": f"exports/staging/{name}/staging-build-record.json"}
          for name in SETS}
PIECES = {name: parts for pieces in SETS.values() for name, parts in pieces.items()}
if len(PIECES) != sum(len(pieces) for pieces in SETS.values()):
    raise RuntimeError("two staging sets name the same piece")
WALL_PIECES = staging_furniture.WALL_PIECES | set(staging_art.PIECES)


def download_batch(data, spec):
    """{folder, evidence} of the Poly Haven download a model's files came from (staging.json "polyhaven")."""
    batch = data.get("polyhaven", {}).get(spec.get("batch"))
    if not isinstance(batch, dict) or not {"folder", "evidence"} <= set(batch):
        raise RuntimeError(f"{spec.get('file')}: its download batch {spec.get('batch')!r} is not in staging.json's "
                           "\"polyhaven\" list; nothing was changed")
    return batch


def gltf_to_local(low, high):
    """A glTF model's accessor bounds (Y up, front +Z) as this module's local frame (Z up, front -Y)."""
    return (low[0], -high[2], low[1]), (high[0], -low[2], high[1])


def plan_rotation(facing_deg):
    """Counter-clockwise turn (degrees) that brings a model's local front (-Y) to look along facing_deg."""
    return facing_deg + 90.0


def footprint(local_extent, location, facing_deg):
    """The plan box (x0, y0, x1, y1) a piece covers, its local extent turned and moved into house coordinates."""
    (lx0, ly0, _), (lx1, ly1, _) = local_extent
    a = math.radians(plan_rotation(facing_deg))
    corners = [(x * math.cos(a) - y * math.sin(a) + location[0], x * math.sin(a) + y * math.cos(a) + location[1])
               for x in (lx0, lx1) for y in (ly0, ly1)]
    return (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners), max(c[1] for c in corners))


def location_unreal(location):
    """House metres to Unreal centimetres: Y is negated, as for the house's FBX groups."""
    return (location[0] * 100.0, -location[1] * 100.0, location[2] * 100.0)


def yaw_unreal(facing_deg):
    """Unreal actor yaw for a piece facing facing_deg in plan. A model's front is local +Y in Unreal; with Y negated a
    counter-clockwise plan turn is a negative yaw: yaw = -(facing + 90)."""
    yaw = -plan_rotation(facing_deg)
    return (yaw + 180.0) % 360.0 - 180.0
