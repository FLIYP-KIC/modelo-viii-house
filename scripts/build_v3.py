"""Build the v3 master from the unchanged v2 master (plan session S06a). Run through run_build_v3.py.

Applies the drawing corrections F-01...F-06 and F-14...F-49 from docs/ACCURACY_FINDINGS.md (F-24...F-26: the
stair review of 2026-11-04; F-27...F-31: the S11 reference area; F-32...F-39: the S11 door check; F-40, F-41: the
doors measured against A-1's swings; F-42...F-49: the S12 interior survey and step 2, interior_detail.py; F-50...F-59: the S13
exterior survey and step 2, exterior_detail.py), the owner's design
answers (D022: the carport's glass garage door; D026: the S11 kitchen joinery and backsplash, room_detail.py; D037:
the S12 interior detail; D040: the S13 exterior detail; D051: the S16 appliances, appliance_detail.py), places
the engineer-sheet elements of
evidence/v3/element-positions.json (place_elements.py), rebuilds the
clipped review scenes, optionally renders the floor previews, and saves a new file.
The input file is never saved. Every changed or new object gets a `fix_ref` property, and the
record lists each change with its world bounds before and after.
"""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import place_elements  # noqa: E402  (module beside this script, found once ROOT is known)
import room_detail  # noqa: E402  (pure geometry of the S11 reference room, tested by test_room_detail.py)
import interior_detail as idt  # noqa: E402  (pure geometry of the S12 interiors, tested by test_interior_detail.py)
import exterior_detail as edt  # noqa: E402  (pure geometry of the S13 exterior, tested by test_exterior_detail.py)
import appliance_detail as adt  # noqa: E402  (pure geometry of the S16 appliances, tested by test_appliance_detail.py)
FT = 0.3048
SCENE = "Modelo VIII - Architectural Model"
AXES = {"x": 0, "y": 1, "z": 2}
UF = 8.5 * FT
parser = argparse.ArgumentParser()
parser.add_argument("--output", required=True)
parser.add_argument("--record", required=True)
parser.add_argument("--previews", default="", help="folder for house-<floor>-floor-v3.png; empty skips rendering")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
scene = bpy.data.scenes[SCENE]
bpy.context.window.scene = scene
changes = []


def obj(name):
    found = scene.objects.get(name)
    if found is None:
        raise KeyError(f"object not found: {name}")
    return found


def named(prefix):
    found = [o for o in scene.objects if o.name == prefix or o.name.startswith(prefix + " | ")]
    if not found:
        raise KeyError(f"no objects for: {prefix}")
    return found


def world_bounds(o):
    """Base-mesh bounds in world space; an empty reports its location."""
    if o.type != "MESH":
        point = o.matrix_world.translation
        return point.copy(), point.copy()
    points = [o.matrix_world @ v.co for v in o.data.vertices]
    return (Vector(tuple(min(p[i] for p in points) for i in range(3))),
            Vector(tuple(max(p[i] for p in points) for i in range(3))))


def snapshot(o):
    low, high = world_bounds(o)
    return [[round(v, 4) for v in low], [round(v, 4) for v in high]]


def log(fix, o, action, before):
    refs = [r for r in str(o.get("fix_ref", "")).split(", ") if r]
    o["fix_ref"] = ", ".join(dict.fromkeys(refs + [fix]))
    changes.append({"fix": fix, "object": o.name, "action": action, "before": before, "after": snapshot(o)})


def set_face(fix, name, axis, side, value):
    """Move the base-mesh vertices on one bounding face to a world coordinate."""
    o, i = obj(name), AXES[axis]
    before = snapshot(o)
    low, high = world_bounds(o)
    current = (low if side == "min" else high)[i]
    inverse = o.matrix_world.inverted()
    for vertex in o.data.vertices:
        point = o.matrix_world @ vertex.co
        if abs(point[i] - current) < 1e-4:
            point[i] = value
            vertex.co = inverse @ point
    o.data.update()
    log(fix, o, f"{axis} {side} {current:.4f} -> {value:.4f} m", before)


def translate(fix, objects, delta):
    for o in objects:
        before = snapshot(o)
        o.matrix_world = Matrix.Translation(Vector(delta)) @ o.matrix_world
        log(fix, o, "moved by " + ", ".join(f"{v:+.4f}" for v in delta) + " m", before)


BOX_FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def boxes_mesh(name, inverse, boxes):
    """One mesh of boxes, each between two world-space corners, in the local space given by `inverse`."""
    corners, faces = [], []
    for low, high in boxes:
        faces += [tuple(len(corners) + i for i in face) for face in BOX_FACES]
        corners += [inverse @ Vector((x, y, z)) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)
    mesh.update()
    return mesh


def box_mesh(name, inverse, low, high):
    """A box between two world-space corners, in the local space given by `inverse`."""
    return boxes_mesh(name, inverse, [(low, high)])


def set_boxes(fix, name, boxes, action):
    """Replace an object's mesh with boxes (world corners), keeping its name, materials and modifiers."""
    o = obj(name)
    before = snapshot(o)
    old = o.data
    mesh = boxes_mesh(old.name + " v3", o.matrix_world.inverted(), boxes)
    for material in old.materials:
        mesh.materials.append(material)
    o.data = mesh
    if old.users == 0:
        data_name = old.name
        bpy.data.meshes.remove(old)
        mesh.name = data_name
    log(fix, o, action, before)


def set_box(fix, name, low, high):
    """Replace an object's mesh with a box, keeping its name, materials and modifiers."""
    set_boxes(fix, name, [(low, high)], "rebuilt as a box")


def add_boxes(fix, name, boxes, material, collection):
    """A new object made of boxes, with its origin at the centre of their bounds."""
    low = Vector(tuple(min(box[0][i] for box in boxes) for i in range(3)))
    high = Vector(tuple(max(box[1][i] for box in boxes) for i in range(3)))
    middle = (low + high) / 2
    mesh = boxes_mesh(name, Matrix.Translation(-middle), boxes)
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)  # not .location: matrix_world would stay stale until a depsgraph update
    bpy.data.collections[collection].objects.link(o)
    log(fix, o, "added", None)
    return o


def add_box(fix, name, low, high, material, collection, bevel_like=None):
    """A new box object with its origin at its centre, as the v2 boxes have."""
    middle = (Vector(low) + Vector(high)) / 2
    mesh = box_mesh(name, Matrix.Translation(-middle), low, high)
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)  # not .location: matrix_world would stay stale until a depsgraph update
    bpy.data.collections[collection].objects.link(o)
    if bevel_like:
        template = next(m for m in obj(bevel_like).modifiers if m.type == "BEVEL")
        bevel = o.modifiers.new(template.name, "BEVEL")
        for prop in ("width", "segments", "limit_method", "angle_limit", "harden_normals"):
            setattr(bevel, prop, getattr(template, prop))
    log(fix, o, "added", None)
    return o


def add_prism(fix, name, profile, y_range, material, collection):
    """A new object: a closed x-z profile (world metres, in order around it) extruded across y_range, with its origin
    at the centre of its bounds. Its two end faces are triangulated, so a profile with notches exports cleanly."""
    xs, zs = [p[0] for p in profile], [p[1] for p in profile]
    middle = Vector(((min(xs) + max(xs)) / 2, sum(y_range) / 2, (min(zs) + max(zs)) / 2))
    bm = bmesh.new()
    ends = [[bm.verts.new(Vector((x, y, z)) - middle) for x, z in profile] for y in y_range]
    caps = [bm.faces.new(ends[0]), bm.faces.new(ends[1][::-1])]
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        bm.faces.new((ends[0][j], ends[0][i], ends[1][i], ends[1][j]))
    bmesh.ops.triangulate(bm, faces=caps, quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)  # not .location: matrix_world would stay stale until a depsgraph update
    bpy.data.collections[collection].objects.link(o)
    log(fix, o, "added", None)
    return o


def duplicate(fix, source_name, name, centre, collection=None):
    """Copy an object (own mesh data) so its bounds centre lands on `centre`, in the source's collections unless one is given."""
    src = obj(source_name)
    new = src.copy()
    new.data = src.data.copy()
    new.name = name
    require_name(new, name)
    for target in [bpy.data.collections[collection]] if collection else src.users_collection:
        target.objects.link(new)
    low, high = world_bounds(src)
    new.matrix_world = Matrix.Translation(Vector(centre) - (low + high) / 2) @ src.matrix_world
    log(fix, new, f"added as a copy of {source_name}", None)
    return new


def require_name(o, name):
    """Blender renames a new object whose name the file already uses (v2 keeps unused copies): refuse that."""
    if o.name != name:
        raise RuntimeError(f"{name} is already used in the source file; Blender named the new object {o.name}")


def centre(o):
    low, high = world_bounds(o)
    return (low + high) / 2


# --- F-01 kitchen return wall 4" (A-1); keep the counter top and the stair wall joined to it
def fix_kitchen_return():
    set_face("F-01", "Kitchen sink low return | wall", "x", "max", 4.570)
    set_face("F-01", "Kitchen sink base stone top", "x", "min", 4.570)
    set_face("F-01", "Kitchen stair wall | wall", "x", "min", 4.570)


# --- F-02 storage closet front wall and door 4 back 1'-0", right wall to x 6.781-6.882 m (A-1 vectors)
def fix_storage_closet():
    translate("F-02", [obj("Carport back wall | wall.003")] + named("Door 4 | storage sliding"), (0, 0.305, 0))
    translate("F-02", [obj("Under-stair closet side | wall")], (-0.1016, 0, 0))


# --- F-03 carport front piers 10" deep (A-1); the front face stays 6" behind the slab edge
def fix_piers():
    for name in ("Carport left front column", "Carport right front column"):
        set_face("F-03", name, "y", "max", 0.254)


# --- F-04 display grade at -0'-8" (A-3)
def fix_grade():
    ground = obj("Neutral ground | not surveyed terrain")
    translate("F-04", [ground], (0, 0, -0.2032 - world_bounds(ground)[1].z))


# --- F-22 and F-05: central partition to the hall end; bedroom 1 door turned into its opening; bedroom 2 door added (A-1)
def fix_bedroom_doors():
    set_face("F-22", "Bedroom central partition | wall", "y", "min", 11.914)
    old_pivot, new_pivot = Vector((3.4795, 12.32, 0)), Vector((3.9625, 11.9645, 0))
    turn = Matrix.Translation(new_pivot) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Translation(-old_pivot)
    parts = named("Interior door | Bedroom 1")
    for o in parts:
        before = snapshot(o)
        o.matrix_world = turn @ o.matrix_world
        log("F-22", o, "turned 90 degrees into the hall-end opening x 3.556-4.369 m", before)
    for o in parts:
        mirrored = centre(o)
        mirrored.x = 6.960 - mirrored.x  # mirror about the partition centreline; hinge at the partition
        duplicate("F-05", o.name, o.name.replace("Bedroom 1", "Bedroom 2"), mirrored)


# --- F-06 master WC: wall stops at 2'-9" (A-5), door 7 in the 2'-3" opening, hinged at the partition side (A-1)
def fix_master_wc():
    set_face("F-06", "Master bathroom WC wall | wall", "x", "max", 2.260)
    wall = obj("Master bathroom WC wall | wall")
    low, high = world_bounds(wall)
    add_box("F-06", "Master bathroom WC wall | jamb return", (2.946, low.y, low.z), (3.048, high.y, high.z),
            "Warm white plaster", wall.users_collection[0].name)  # the 4" after the 2'-3" opening on A-5
    offset = Vector((2.260 - 2.870, 2.9465 - 7.6705, UF))
    for o in named("Door 7 | powder room"):
        target = centre(o) + offset
        if o.name.endswith("handle"):
            target.x = 2.260 + 2.946 - target.x  # handle on the free end
        duplicate("F-06", o.name, o.name.replace("Door 7 | powder room", "Interior door | Master WC"), target,
                  wall.users_collection[0].name)


# --- F-31 half bath: door 7 belongs in the right wall's 2'-3" opening, after 2'-3" of wall, hinged at the rear and opening
# into the bath; the 4" rear wall is solid across (A-1, A-5). v2 set the door in the rear wall, facing the living room.
# Runs after F-06, which copies door 7 to the master WC from its v2 place.
def fix_powder_door():
    parts = named("Door 7 | powder room")
    frame_low, frame_high = world_bounds(obj("Door 7 | powder room | rail"))
    right_low, right_high = world_bounds(obj("Powder room right | wall"))
    rear_low = world_bounds(obj("Powder room rear | wall"))[0]
    if centre(obj("Door 7 | powder room | handle")).x < (frame_low.x + frame_high.x) / 2:
        raise RuntimeError("door 7's handle is no longer at its high-x end; the hinge end below would be wrong")
    hinge = Vector((frame_low.x, (frame_low.y + frame_high.y) / 2, 0))  # the frame's hinge end, on its centre line
    target = Vector(((right_low.x + right_high.x) / 2, rear_low.y, 0))  # the rear wall's bath face, mid right wall
    turn = Matrix.Translation(target) @ Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Translation(-hinge)
    for o in parts:
        before = snapshot(o)
        o.matrix_world = turn @ o.matrix_world
        log("F-31", o, f"turned 90 degrees into the right wall's opening y {right_high.y:.3f}-{rear_low.y:.3f} m, "
            "hinged at the rear", before)
    frame = obj("Door 7 | powder room | rail")
    low, high = world_bounds(frame)
    fits = abs(low.y - right_high.y) < 1e-3 and abs(high.y - rear_low.y) < 1e-3 and right_low.x < low.x < high.x < right_high.x
    if not fits:
        raise RuntimeError(f"door 7's frame landed at {snapshot(frame)}, not in the opening")
    set_face("F-31", "Powder room rear | wall", "x", "max", right_high.x)


# --- S11 door check (2026-11-11, DOOR-001). F-32...F-38 put seven doors where A-1 draws them; all came from v2. A-1
# draws every door open, its arc centred on the hinge; a model door is closed, hinged at the frame end away from its
# handle. Frames, jambs, leaves and handles are plain boxes, so a door hung from its other jamb only needs its handle
# moved. These run before the engineer elements: E-1 draws the hall's 3-way switch E1-095 on the hall wall F-32 closes.
DOOR_FIT = 1e-3       # metres: a moved frame must land this close to its opening
DOOR_END = 0.01       # metres: tells a frame's two ends apart, 0.6 m or more apart
DOOR_2_8 = 32 * 0.0254


def door_frame(door):
    """A door's frame (its sill rail's bounds), the index of its long axis, and the coordinate of its hinge end."""
    low, high = world_bounds(obj(door + " | rail"))
    i = 0 if high.x - low.x > high.y - low.y else 1
    handle = centre(obj(door + " | handle"))[i]
    return low, high, i, (low[i] if handle > (low[i] + high[i]) / 2 else high[i])


def turn_door(fix, door, target, note):
    """Turn a door hinged at the low-y end of a frame along y by 90 degrees anticlockwise (seen from above) about that
    hinge end, so it lands on `target` (plan x, y) and the frame runs from there toward -x."""
    low, high, i, hinge = door_frame(door)
    if i != 1 or abs(hinge - low.y) > DOOR_END:
        raise RuntimeError(f"{door}: expected a frame along y, hinged at its low-y end")
    pivot = Vector(((low.x + high.x) / 2, low.y, 0))
    turn = Matrix.Translation(Vector((*target, 0))) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(-pivot)
    for o in named(door):
        before = snapshot(o)
        o.matrix_world = turn @ o.matrix_world
        log(fix, o, note, before)


def rehang(fix, door, hinge_at):
    """Hang a door from its other jamb: its handle moves to the mirror place across the frame's middle. The jambs and the
    leaf are boxes centred in the frame, so nothing else changes. `hinge_at` is the frame end A-1 hinges it at."""
    low, high, i, hinge = door_frame(door)
    middle = (low[i] + high[i]) / 2
    leaf = next(o for o in named(door) if o.name.endswith(("| door leaf", "| glass")))
    if abs(centre(leaf)[i] - middle) > DOOR_FIT:
        raise RuntimeError(f"{door}: its leaf is not centred in its frame")
    other = high[i] if abs(hinge - low[i]) < DOOR_END else low[i]
    if abs(other - hinge_at) > DOOR_END:
        raise RuntimeError(f"{door}: hinged at {hinge:.4f} m; its other end, {other:.4f} m, is not {hinge_at:.4f} m")
    handle = obj(door + " | handle")
    delta = [0.0, 0.0, 0.0]
    delta[i] = 2 * (middle - centre(handle)[i])
    translate(fix, [handle], delta)
    if abs(door_frame(door)[3] - hinge_at) > DOOR_END:
        raise RuntimeError(f"{door}: still not hinged at {hinge_at:.4f} m")


def fix_bedroom_3_doors():
    """F-32, F-33: bedroom 3's door and its walk-in closet's door stand in the two rear walls at the hall end, in the
    2'-8" openings x 2.591-3.404 m, hinged by the hall wall; v2 set both in the hall wall (the drawn open leaf, which lies
    along it, taken for a door in it). A-1 draws the hall wall solid from the master bedroom's wall to bedroom 3's rear
    wall. The closet's rear wall stops where its opening starts (chain 3'-8" + 4'-4" + 2'-8" + 6"), and the closet's
    shelves stop as far short of that end as they stopped short of v2's."""
    hall = "Bedroom 3 hall wall | wall"
    hall_low, hall_high = world_bounds(obj(hall))
    rear_low, rear_high = world_bounds(obj("Bedroom 3 rear wall | wall"))
    back_low, back_high = world_bounds(obj("Bedroom 3 wardrobe back | wall"))
    master_high = world_bounds(obj("Master bedroom north partition | wall"))[1]
    shelves = [obj(f"Wardrobe shelf.{n:03d}") for n in (6, 7, 8)]
    if any(not (back_high.x - 0.1 < world_bounds(o)[1].x < back_high.x and world_bounds(o)[1].y < back_low.y) for o in shelves):
        raise RuntimeError("the walk-in closet's shelves are no longer along its rear wall, short of its end")
    for fix, door, (wall_low, wall_high), where in (
            ("F-32", "Interior door | Bedroom 3", (rear_low, rear_high), "bedroom 3's rear wall"),
            ("F-33", "Interior door | Bedroom 3 wardrobe", (back_low, back_high), "the walk-in closet's rear wall")):
        turn_door(fix, door, (hall_low.x, (wall_low.y + wall_high.y) / 2),
                  f"turned 90 degrees into {where}'s opening x {rear_high.x:.3f}-{hall_low.x:.3f} m, hinged by the hall wall")
        low, high, _, hinge = door_frame(door)
        fits = (abs(low.x - rear_high.x) < DOOR_FIT and abs(high.x - hall_low.x) < DOOR_FIT and abs(hinge - high.x) < DOOR_FIT
                and abs(high.x - low.x - DOOR_2_8) < DOOR_FIT and wall_low.y < low.y < high.y < wall_high.y)
        if not fits:
            raise RuntimeError(f"{door}'s frame landed at {snapshot(obj(door + ' | rail'))}, not in its opening")
    set_face("F-33", "Bedroom 3 wardrobe back | wall", "x", "max", rear_high.x)
    for o in shelves:
        set_face("F-33", o.name, "x", "max", world_bounds(o)[1].x - (back_high.x - rear_high.x))
    set_face("F-32", hall, "y", "max", rear_high.y)
    set_face("F-33", hall, "y", "min", master_high.y)


def fix_master_bedroom_door():
    """F-34: the master bedroom's door 4" to the right, into A-1's opening x 3.658-4.470 m (the chain at the hall's front
    end: 6" + 4" + 2'-8" + 4"), hinged by the walk-in closet's 4" wall and swinging into the hall; the walls each side
    follow it."""
    door = "Interior door | Master bedroom"
    closet_low = world_bounds(obj("Master closet left partition | wall"))[0]
    hall_high = world_bounds(obj("Bedroom 3 hall wall | wall"))[1]
    translate("F-34", named(door), (closet_low.x - door_frame(door)[1].x, 0, 0))
    low, high, _, _ = door_frame(door)
    if abs(low.x - (hall_high.x + 4 * 0.0254)) > DOOR_FIT:
        raise RuntimeError(f"{door}'s frame starts at x {low.x:.4f} m, not 4\" past the hall wall")
    set_face("F-34", "Master bedroom north partition | wall", "x", "max", low.x)
    set_face("F-34", "Master bedroom north partition | wall.001", "x", "min", high.x)
    rehang("F-34", door, high.x)


def fix_door_hands():
    """F-35...F-38: four doors hung from the wrong jamb. A-1 hinges door 3 by the storage closet's 4" wall, the master
    bath's and the laundry's doors at the rear, their leaves opening along the rear walls, and bedroom 2's walk-in
    closet door at its right end."""
    for fix, door, hinge_at in (("F-35", "Door 3 | carport entrance", 4.521), ("F-36", "Interior door | Master bath", 4.623),
                                ("F-37", "Interior door | Laundry", 11.914), ("F-38", "Interior door | Bedroom 2 closet", 1.880)):
        rehang(fix, door, hinge_at)


# --- F-40, F-41: found after F-32...F-38, by measuring every door's drawn swing on A-1 against the model (2026-11-12,
# D036). Each swing is centred 1 1/2" inside its opening (the jamb); two doors were off by more than that.
DOOR_3_0 = 36 * 0.0254


def fix_master_wardrobe_door():
    """F-40: the master walk-in closet's door stands in the partition's rear line, as A-1 draws it. F-14 moved the
    partition's right part 3" back to A-1's line and left this door on the front one; A-1 steps the partition back at
    the closet's 4" wall, so the door goes with the wall on its right."""
    door = "Interior door | Master wardrobe"
    wall_low, wall_high = world_bounds(obj("Master bedroom north partition | wall.002"))
    low, high, _, _ = door_frame(door)
    shift = (wall_low.y + wall_high.y - low.y - high.y) / 2
    if abs(shift - 0.075) > DOOR_FIT:  # F-14's 3" step, which fix_master_partition makes first
        raise RuntimeError(f"{door}: expected to move 0.075 m back with the partition, not {shift:.4f} m")
    translate("F-40", named(door), (0, shift, 0))
    low, high, _, hinge = door_frame(door)
    if not (abs(high.x - wall_low.x) < DOOR_FIT and abs(hinge - low.x) < DOOR_FIT
            and wall_low.y < low.y < high.y < wall_high.y):
        raise RuntimeError(f"{door}'s frame landed at {snapshot(obj(door + ' | rail'))}, not in the partition's rear line")


def fix_laundry_door():
    """F-41: A-1 writes the laundry door's opening 3'-0" from the rear wall and draws a 2'-9" swing in it; v2 has the
    type-6 2'-8". The hinge end stays at the rear (F-37); the latch jamb, the handle and the corridor wall's end move 4"
    toward the front, and the sill, the head and the leaf grow to meet them. A 3'-0" rough opening fits A-6's door 5,
    2'-10" (RFI-011)."""
    door, wall = "Interior door | Laundry", "Laundry and bath corridor wall | wall"
    low, high, i, hinge = door_frame(door)
    if i != 1 or abs(hinge - high.y) > DOOR_FIT or abs(high.y - low.y - DOOR_2_8) > DOOR_FIT:
        raise RuntimeError(f"{door}: expected a 2'-8\" frame along y, hinged at its rear end")
    if abs(world_bounds(obj(wall))[1].y - low.y) > DOOR_FIT:
        raise RuntimeError(f"{wall} no longer ends at the laundry door")
    start = high.y - DOOR_3_0
    delta = start - low.y
    for part in ("rail", "rail.001", "door leaf"):
        name = f"{door} | {part}"
        set_face("F-41", name, "y", "min", world_bounds(obj(name))[0].y + delta)
    latch = min((obj(door + " | jamb"), obj(door + " | jamb.001")), key=lambda o: centre(o).y)
    translate("F-41", [latch, obj(door + " | handle")], (0, delta, 0))
    set_face("F-41", wall, "y", "max", start)
    low, high, _, hinge = door_frame(door)
    leaf = centre(obj(door + " | door leaf")).y
    if abs(high.y - low.y - DOOR_3_0) > DOOR_FIT or abs(hinge - high.y) > DOOR_FIT or abs(leaf - (low.y + high.y) / 2) > DOOR_FIT:
        raise RuntimeError(f"{door}'s frame is {snapshot(obj(door + ' | rail'))}, not a 3'-0\" opening hinged at the rear")


# --- F-39: every door's rough opening is 8'-0" high, up to the slab (A-6 doors schedule); the doors are 7'-10" (door 4:
# 8'-0"), and the 2" over them is the frame's head. v2's heads stop at the doors, which left a 5 cm slit through the
# wall above 15 of the 16: each head now reaches the slab's underside. Runs late: it only fills.
# --- F-60 (S14 step 1, D043): A-6 schedules the glass closet fronts 8 and 9 the same way (8'-0" rough openings, 7'-10"
# doors), but their objects are named "Closet 8 | ..." and "Closet 9 | ...", so the F-39 pass missed them.
DOOR_HEAD_PREFIXES = {"Door ": "F-39", "Interior door | ": "F-39", "Closet 8 | ": "F-60", "Closet 9 | ": "F-60"}


def fix_door_heads():
    ceilings = sorted(world_bounds(obj(name))[0].z for name in SLABS)
    heads = [(o, finding) for o in scene.objects for prefix, finding in DOOR_HEAD_PREFIXES.items()
             if o.name.startswith(prefix) and o.name.endswith(" | rail.001")]
    raised = 0
    for head, finding in heads:
        top = world_bounds(head)[1].z
        ceiling = next((z for z in ceilings if z > top - DOOR_FIT), None)
        if ceiling is None or ceiling - top > 0.06:
            raise RuntimeError(f"{head.name}: no slab within 6 cm above its top at {top:.4f} m")
        if ceiling - top > DOOR_FIT:
            set_face(finding, head.name, "z", "max", ceiling)
            raised += 1
    if (len(heads), raised) != (18, 17):
        raise RuntimeError(f"expected 18 door heads with 17 short of the slab, found {len(heads)} and {raised}")


# --- F-14 master bedroom / walk-in closet partition 3" back (A-1 vectors y 4.698-4.850 m)
def fix_master_partition():
    translate("F-14", [obj("Master bedroom north partition | wall.002")], (0, 0.075, 0))


# --- F-15 and F-16 kitchen right run, wall cabinets, bulkhead and backsplash (A-5 plan, elevations 1 and 2)
def fix_kitchen():
    set_face("F-15", "Kitchen right base", "y", "max", 9.906)
    set_face("F-15", "Kitchen right base stone top", "y", "max", 9.906)
    fridge = obj("Fridge")
    low, high = world_bounds(fridge)
    set_box("F-15", "Fridge", (low.x, 10.668, 0.0), (high.x, 11.633, 1.81))
    kitchen, oak, plaster = "09 Kitchen laundry and bathroom fixtures", "Interior pale oak", "Warm white plaster"
    add_box("F-15", "Kitchen tall cabinet | appliance housing", (6.882, 9.906, 0.0), (7.518, 10.668, 2.286), oak, kitchen, "Kitchen right base")
    add_box("F-16", "Kitchen wall cabinets | sink wall", (4.570, 8.788, 1.524), (7.518, 9.093, 2.286), oak, kitchen, "Kitchen right base")
    add_box("F-16", "Kitchen wall cabinets | right wall", (7.213, 9.093, 1.524), (7.518, 9.906, 2.286), oak, kitchen, "Kitchen right base")
    add_box("F-16", "Kitchen wall cabinet | over refrigerator", (6.882, 10.668, 1.829), (7.518, 11.633, 2.286), oak, kitchen, "Kitchen right base")
    add_box("F-16", "Kitchen bulkhead | sink wall", (4.570, 8.788, 2.286), (7.518, 9.093, 2.438), plaster, kitchen)
    add_box("F-16", "Kitchen bulkhead | right wall", (7.213, 9.093, 2.286), (7.518, 9.906, 2.438), plaster, kitchen)
    add_box("F-16", "Kitchen bulkhead | tall cabinet and refrigerator", (6.882, 9.906, 2.286), (7.518, 11.633, 2.438), plaster, kitchen)
    add_box("F-16", "Kitchen backsplash | sink wall", (4.570, 8.788, 0.914), (7.518, 8.800, 1.524), "Pale stone worktop", kitchen)
    add_box("F-16", "Kitchen backsplash | right wall", (7.506, 8.800, 0.914), (7.518, 9.906, 1.524), "Pale stone worktop", kitchen)


# --- F-17 fixture offsets (A-5 laundry, bathroom and master bathroom blow-ups)
def fix_fixture_offsets():
    toilet = named("UF shared toilet v2")
    translate("F-17", toilet, (-0.0254, 0, 0))
    group = obj("UF shared toilet v2")
    for key in ("back_anchor_ft", "tank_center_ft", "bowl_center_ft"):
        values = list(group[key])
        group[key] = [values[0] - 1 / 12] + values[1:]
    translate("F-17", named("Laundry utility sink v2"), (-0.0762, 0, 0))
    for name in ("Primary vanity v2 | cabinet", "Primary vanity v2 | worktop"):
        set_face("F-17", name, "x", "max", 1.422 + 22 * 0.0254)


# --- F-18 shared-bath mirror (A-5 elevation 9) and laundry wire shelf (elevations 10, 11)
def fix_mirror_and_shelf():
    fixtures = "09 Kitchen laundry and bathroom fixtures"
    half = 21 * 0.0254 / 2
    add_box("F-18", "UF shared bath mirror", (4.953 - half, 10.276, UF + 0.762), (4.953 + half, 10.286, UF + 2.083), "Fixture | Chrome", fixtures)
    add_box("F-18", "Laundry wire shelf", (4.572, 10.388, UF + 1.524), (7.518, 10.693, UF + 1.544), "Fixture | Chrome", fixtures)


# --- F-19 window G 1" lower: sill 2'-11" above the floor (A-3 right corner option)
def fix_window_g():
    translate("F-19", named("UF G stair fixed light"), (0, 0, -0.0254))
    set_face("F-19", "UF right side | sill wall.003", "z", "max", UF + 35 * 0.0254)
    add_box("F-19", "UF right side | head wall.003", (7.518, 7.315, UF + 35 * 0.0254 + 5 * FT), (7.671, 7.925, 5.029),
            "Warm white plaster", "02 Upper floor - slab and exterior walls")


# --- F-20 parapets 6" inside the 25'-2" outline (A-2); corners butt instead of overlapping
def fix_parapets():
    t = 0.1524
    outline = {
        "Roof parapet.005": ((0.0, 5.944), (t, 15.978)),
        "Roof parapet": ((t, 15.978 - t), (7.671 - t, 15.978)),
        "Roof parapet.001": ((7.671 - t, -0.152), (7.671, 15.978)),
        "Roof parapet.002": ((1.270 + t, -0.152), (7.671 - t, -0.152 + t)),
        "Roof parapet.003": ((1.270, -0.152), (1.270 + t, 5.944 + t)),
        "Roof parapet.004": ((t, 5.944), (1.270, 5.944 + t)),
    }
    for name, ((x0, y0), (x1, y1)) in outline.items():
        low, high = world_bounds(obj(name))
        set_box("F-20", name, (x0, y0, low.z), (x1, y1, high.z))


# --- F-21 upturned edge beam at the second-floor slab front, top 10" above the slab (S-2 section 3)
def fix_front_edge():
    fascia = obj("Carport white fascia")
    low, high = world_bounds(fascia)
    set_box("F-21", "Carport white fascia", (low.x, -0.152, 2.438), (high.x, 0.0, UF + 10 * 0.0254))


# --- F-23 porch canopy: A-2's low roof over the 4'-2" x 5'-6" porch (drain A2-015), at the band A-3 draws over the open porch
def fix_porch_canopy():
    add_box("F-23", "Porch canopy | A-2 low roof", (-0.046, 4.267, 8 * FT + 0.0254), (1.270, 5.944, 9 * FT + 7 * 0.0254),
            "Warm white plaster", "02 Upper floor - slab and exterior walls")


# --- D022 carport garage door: the owner's glass sectional overhead door (RFI-006), closed, filling the modelled 8'-0"
# opening between the carport front columns (RFI-003 default). Size, header and glass are provisional (RFI-014);
# tracks and opener are not modelled. Four sections, each a frame of rails and stiles around six glass lites.
GARAGE_X = (1.5728, 7.365)    # inner faces of the left and right carport front columns
GARAGE_Y = (0.140, 0.185)     # a 4.5 cm leaf inside the columns' 10" depth, behind the fascia
GARAGE_Z = (0.0076, 2.4384)   # ground floor finish to the upper slab's underside
GARAGE_SECTIONS, GARAGE_LITES, GARAGE_BAR, GARAGE_GLASS = 4, 6, 0.05, 0.006


def fix_garage_door():
    (x0, x1), (y0, y1), (z0, z1) = GARAGE_X, GARAGE_Y, GARAGE_Z
    height = (z1 - z0) / GARAGE_SECTIONS
    lite = (x1 - x0 - (GARAGE_LITES + 1) * GARAGE_BAR) / GARAGE_LITES
    mid = (y0 + y1) / 2
    frame, glass = [], []
    for section in range(GARAGE_SECTIONS):
        bottom, top = z0 + section * height, z0 + (section + 1) * height
        frame += [((x0, y0, bottom), (x1, y1, bottom + GARAGE_BAR)), ((x0, y0, top - GARAGE_BAR), (x1, y1, top))]
        for i in range(GARAGE_LITES + 1):
            left = x0 + i * (lite + GARAGE_BAR)
            frame.append(((left, y0, bottom + GARAGE_BAR), (left + GARAGE_BAR, y1, top - GARAGE_BAR)))
            if i < GARAGE_LITES:
                glass.append(((left + GARAGE_BAR, mid - GARAGE_GLASS / 2, bottom + GARAGE_BAR),
                              (left + GARAGE_BAR + lite, mid + GARAGE_GLASS / 2, top - GARAGE_BAR)))
    collection = "04 Ground floor - windows and doors"
    add_boxes("D022", "Garage door | carport glass sectional | frame", frame, "Dark bronze aluminum", collection)
    add_boxes("D022", "Garage door | carport glass sectional | glass", glass, "Clear blue-green architectural glass", collection)


# --- F-24 stair-closet right wall stops under the landing slab, 3'-7" (A-7 section A); v2 stood it 5'-0" high, so
# 0.315 m of it stood on the landing. The landing itself stays a solid block (RFI-002), which hides the wall entirely.
CLOSET_SIDE_TOP = 43 * 0.0254


def fix_closet_side_wall():
    set_face("F-24", "Under-stair closet side | wall", "z", "max", CLOSET_SIDE_TOP)


# --- F-25 the 3'-2" block piece of the wall between the stair and the walk-in closet (A-1 and A-7: 4" + 3'-2" + 6'-6");
# v2 left it out, a full-height opening. Runs before the engineer elements: the stair 3-way switch E1-098 is drawn on
# this piece (RFI-015), which v2's gap pushed onto the end of the 4" piece.
STAIR_CLOSET_PIECE = 3 * FT + 2 * 0.0254


def fix_stair_closet_wall():
    left, right = obj("Master closet rear partition | wall"), obj("Master closet rear partition | wall.001")
    (_, left_high), (right_low, right_high) = world_bounds(left), world_bounds(right)
    if abs(right_low.x - left_high.x - STAIR_CLOSET_PIECE) > 0.01:
        raise RuntimeError(f"the stair / closet wall gap is {right_low.x - left_high.x:.4f} m, not 3'-2\"")
    add_box("F-25", "Master closet rear partition | block wall at stair", (left_high.x, right_low.y, right_low.z),
            (right_low.x, right_high.y, right_high.z), right.data.materials[0].name, right.users_collection[0].name)


# --- F-26 guard wall between the two flights (A-7 plan and sections A, B): 4", from the landing edge to the hall-end
# rail, its top 3'-0 3/4" above the upper flight's nosings. It rises from the closet rear wall, so it also closes the
# closet under the upper flight from the lower flight, and fills the 4" slot beside the closet left wall's end. The
# hall-end bronze rail stays as modelled (RFI-016). Runs after the engineer elements, as the garage door does.
GUARD_HEIGHT = 3 * FT + 0.75 * 0.0254


def fix_stair_guard():
    (rear_low, rear_high), (left_low, _) = world_bounds(obj("Under-stair closet rear | wall")), world_bounds(obj("Under-stair closet left | wall"))
    slab_low, _ = world_bounds(obj("Upper floor slab | 6 in"))
    _, first = world_bounds(obj("Stair upper flight tread 8"))   # the upper flight rises toward -x: nosings at each tread's +x edge
    _, last = world_bounds(obj("Stair upper flight tread 15"))
    profile = [(first.x, rear_high.z), (first.x, first.z + GUARD_HEIGHT), (last.x, last.z + GUARD_HEIGHT),
               (last.x, slab_low.z), (left_low.x, slab_low.z), (left_low.x, rear_low.z), (rear_low.x, rear_low.z),
               (rear_low.x, rear_high.z)]
    add_prism("F-26", "Stair guard wall | between flights", profile, (rear_low.y, rear_high.y), "Warm white plaster",
              "08 Stairs and guardrails")


# --- S11 step 2 (owner approval 2026-11-06, D026): F-27 island, F-28 ceilings, F-29 tile base, and the kitchen joinery
# and backsplash, from room_detail.py. Runs after the engineer elements, as the garage door does: the fronts, tile base
# and backsplash would otherwise move the wall items that rays place. Two new Blender materials give the backsplash
# tile and the cabinet hardware their own Unreal instances (materials.json); their colours here are stand-ins.
NEW_MATERIALS = {  # name: (colour, roughness, metallic)
    "Kitchen backsplash tile": ((0.72, 0.70, 0.66), 0.15, 0.0),
    "Cabinet hardware": ((0.56, 0.57, 0.58), 0.30, 1.0),
}
SLABS = ("Upper floor slab | 6 in", "Roof slab | 5 in nominal")


def new_material(name, colour, roughness, metallic):
    if bpy.data.materials.get(name) is not None:
        raise RuntimeError(f"material {name} is already used in the source file")
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*colour, 1.0)
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic


def add_prisms(fix, name, footprints, z_range, material, collection):
    """A new object of upright prisms, one per x-y footprint (world metres, in order around it), with its origin at the
    centre of their bounds."""
    points = [p for footprint in footprints for p in footprint]
    middle = Vector(((min(p[0] for p in points) + max(p[0] for p in points)) / 2,
                     (min(p[1] for p in points) + max(p[1] for p in points)) / 2, sum(z_range) / 2))
    bm = bmesh.new()
    for footprint in footprints:
        rings = [[bm.verts.new(Vector((x, y, z)) - middle) for x, y in footprint] for z in z_range]
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[1])
        for i in range(len(footprint)):
            j = (i + 1) % len(footprint)
            bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)  # not .location: matrix_world would stay stale until a depsgraph update
    bpy.data.collections[collection].objects.link(o)
    log(fix, o, "added", None)
    return o


def fix_island():
    """F-27: the top takes the drawn 5'-2" x 3'-4" outline (the v2 cabinet's bounds); the cabinet shrinks inside it."""
    low, high = world_bounds(obj("Kitchen island"))
    (top_low, top_high), cabinet, spec = room_detail.island(tuple(low), tuple(high))
    stone_low, stone_high = world_bounds(obj("Kitchen island stone top"))
    set_box("F-27", "Kitchen island stone top", (*top_low, stone_low.z), (*top_high, stone_high.z))
    set_box("F-27", "Kitchen island", *cabinet)
    return spec


def fix_ceilings():
    """F-28: the slabs' downward faces, the ceilings, take the plaster finish (A-6); nothing moves."""
    plaster = bpy.data.materials["Warm white plaster"]
    for name in SLABS:
        o = obj(name)
        if o.data.users > 1 or any(slot.link != "DATA" for slot in o.material_slots):
            raise RuntimeError(f"{name}: shared mesh or object-linked material slots")
        before = snapshot(o)
        materials = o.data.materials
        slot = next((i for i, m in enumerate(materials) if m is None), None)  # v2 left an empty slot on the upper slab
        if slot is not None and any(face.material_index == slot for face in o.data.polygons):
            raise RuntimeError(f"{name}: faces already use the empty slot {slot}")
        if slot is None:
            materials.append(plaster)
            slot = len(materials) - 1
        else:
            materials[slot] = plaster
        turn = o.matrix_world.to_3x3()
        down = [face for face in o.data.polygons if (turn @ face.normal).normalized().z < -0.99]
        if not down:
            raise RuntimeError(f"{name}: no downward faces")
        for face in down:
            face.material_index = slot
        if any(materials[face.material_index] is None for face in o.data.polygons):
            raise RuntimeError(f"{name}: a face is left on an empty slot")
        log("F-28", o, f"{len(down)} downward faces to Warm white plaster (slot {slot}); geometry unchanged", before)


def fix_tile_base():
    """F-29: the 3" tile base in the floor tile, on the floor finish, in the S11 rooms."""
    floor = obj("Ground floor finish")
    top = world_bounds(floor)[1].z
    for name, (points, closed) in room_detail.TILE_BASE.items():
        add_prisms("F-29", name, room_detail.band_footprints(points, closed, room_detail.TILE_BASE_PROUD),
                   (top, top + room_detail.TILE_BASE_HEIGHT), "Light limestone floor", floor.users_collection[0].name)


def fix_joinery(cabinets):
    """D026: each cabinet rebuilt as body, fronts and toe kick within its own bounds, with its handles as a new object."""
    for spec in cabinets:
        o = obj(spec.name)
        low, high = world_bounds(o)
        bounds = snapshot(o)
        bowls = room_detail.SINK_BOWLS.get(spec.name)  # D027: a sink base is open under its bowls
        cutout = room_detail.sink_cutout([tuple(tuple(v) for v in world_bounds(obj(n))) for n in bowls]) if bowls else None
        carcass, handles = room_detail.cabinet_boxes(spec, tuple(low), tuple(high), cutout)
        bevel = next((m for m in o.modifiers if m.type == "BEVEL"), None)
        if bevel is None:
            raise RuntimeError(f"{spec.name}: no bevel modifier")
        old_width, bevel.width = bevel.width, room_detail.EASE
        set_boxes("D026", spec.name, carcass, f"rebuilt with {len(spec.fronts)} fronts" + (" and a toe kick" if spec.kick else "")
                  + (" and open under its bowls (D027)" if bowls else "")
                  + f"; bevel {old_width * 1000:.1f} to {room_detail.EASE * 1000:.0f} mm")
        if snapshot(o) != bounds:
            raise RuntimeError(f"{spec.name}: bounds changed from {bounds} to {snapshot(o)}")
        if handles:
            add_boxes("D026", spec.name + " | handles", handles, "Cabinet hardware", o.users_collection[0].name)


def fix_backsplash():
    """D026: each backsplash panel becomes the 4" stone band, with the linear tile above it as a new object."""
    for side in ("sink wall", "right wall"):
        name = f"Kitchen backsplash | {side}"
        o = obj(name)
        band, tile = room_detail.backsplash_parts(*(tuple(v) for v in world_bounds(o)))
        set_box("D026", name, *band)
        add_box("D026", f"Kitchen backsplash tile | {side}", *tile, "Kitchen backsplash tile", o.users_collection[0].name)


def fix_reference_room():
    for name, values in NEW_MATERIALS.items():
        new_material(name, *values)
    island = fix_island()
    fix_ceilings()
    fix_tile_base()
    fix_joinery(room_detail.CABINETS + (island,))
    fix_backsplash()


# --- S12 step 2 (owner approval 2026-11-12, D037): F-29 continued and F-42...F-48 in the interiors, from
# interior_detail.py. Runs last, after the engineer elements, as the S11 detail does; the two wall items on changed
# walls (E1-102, P1-013) are moved here. Three new Blender materials give the bathroom wall tile, the polished concrete
# floors and the white wire shelving their own Unreal instances (materials.json); their colours here are stand-ins.
S12_MATERIALS = {
    "Bathroom wall tile": ((0.86, 0.85, 0.82), 0.15, 0.0),
    "Polished concrete floor": ((0.50, 0.49, 0.47), 0.30, 0.0),
    "Wire shelving": ((0.86, 0.86, 0.84), 0.45, 0.0),
}
FIXTURES = "09 Kitchen laundry and bathroom fixtures"


def remove(fix, name):
    """Delete an object (and its mesh if nothing else uses it), recorded as a change with no 'after'."""
    o = obj(name)
    before, data = snapshot(o), o.data
    bpy.data.objects.remove(o)
    if isinstance(data, bpy.types.Mesh) and data.users == 0:
        bpy.data.meshes.remove(data)
    changes.append({"fix": fix, "object": name, "action": "removed", "before": before, "after": None})


def set_material(fix, name, material):
    o = obj(name)
    before = snapshot(o)
    if o.data.users > 1 or len(o.data.materials) != 1:
        raise RuntimeError(f"{name}: expected one material slot on its own mesh")
    old = o.data.materials[0].name
    o.data.materials[0] = bpy.data.materials[material]
    log(fix, o, f"material {old} -> {material}; geometry unchanged", before)


def paint_faces(fix, name, material, select, note):
    """Give the faces `select(world normal, world points)` picks the material, adding its slot if needed."""
    o = obj(name)
    if o.data.users > 1 or any(slot.link != "DATA" for slot in o.material_slots):
        raise RuntimeError(f"{name}: shared mesh or object-linked material slots")
    before = snapshot(o)
    materials = o.data.materials
    slot = next((i for i, m in enumerate(materials) if m is not None and m.name == material), None)
    if slot is None:
        materials.append(bpy.data.materials[material])
        slot = len(materials) - 1
    turn = o.matrix_world.to_3x3()
    chosen = [f for f in o.data.polygons
              if select((turn @ f.normal).normalized(), [o.matrix_world @ o.data.vertices[i].co for i in f.vertices])]
    for face in chosen:
        face.material_index = slot
    log(fix, o, f"{len(chosen)} {note} faces to {material} (slot {slot}); geometry unchanged", before)
    return len(chosen)


def ease_bevel(name):
    """The rebuilt fixture's bevel narrows to room_detail.EASE, so it cannot eat its 3 mm reveals or thin legs."""
    bevel = next((m for m in obj(name).modifiers if m.type == "BEVEL"), None)
    if bevel is not None:
        bevel.width = room_detail.EASE


def fix_interior_floors():
    """F-47: the carport's and the storage closet's floors become their own polished-concrete pieces; the tile floor
    keeps the rest of its outline and its name, which Unreal's ground-floor tile rendering setting is tied to."""
    floor = obj("Ground floor finish")
    low, high = world_bounds(floor)
    if snapshot(floor) != [[0.0, 0.0, 0.0], [7.6708, 15.9776, 0.0076]]:
        raise RuntimeError(f"the ground floor finish is {snapshot(floor)}, not v2's L-shaped slab")
    finish, carport, closet = idt.GF_FINISH, idt.CARPORT_FLOOR, idt.CLOSET_FLOOR
    rest = idt.subtract(list(finish), list(carport + closet))
    if abs(idt.area(rest) + idt.area(carport) + idt.area(closet) - idt.area(finish)) > 1e-6:
        raise RuntimeError("the floor split does not add up to the old outline")
    def boxes(rects):
        return [((a[0], a[1], low.z), (b[0], b[1], high.z)) for a, b in rects]
    set_boxes("F-47", "Ground floor finish", boxes(rest), f"rebuilt as {len(rest)} boxes without the carport and the storage closet")
    collection = floor.users_collection[0].name
    add_boxes("F-47", "Carport floor | polished concrete", boxes(carport), "Polished concrete floor", collection)
    add_boxes("F-47", "Storage closet floor | polished concrete", boxes(closet), "Polished concrete floor", collection)


def fix_closet_wall():
    """F-46: the storage closet's left wall up to the ceiling in front of the stair and to tread 14 under it."""
    wall = obj("Under-stair closet left | wall")
    low, high = world_bounds(wall)
    if abs(low.x - idt.CLOSET_WALL_X[0]) > 1e-4 or abs(high.x - idt.CLOSET_WALL_X[1]) > 1e-4 or abs(high.z - idt.CLOSET_WALL_TOP) > 1e-4:
        raise RuntimeError(f"the closet's left wall is {snapshot(wall)}, not v2's")
    tread = world_bounds(obj("Stair upper flight tread 14"))
    if not tread[0].x < low.x < high.x < tread[1].x:
        raise RuntimeError("tread 14 no longer covers the closet's left wall")
    add_boxes("F-46", "Under-stair closet left | wall above", idt.closet_wall_fill(tread[0].z), "Warm white plaster",
              wall.users_collection[0].name)


def fix_master_wc_wall():
    """F-43: the master bath's undrawn 4" wall and the jamb return go; door 7 moves to the partition after a 3'-1" WC
    wall, and the switch E1-102, which stood on that wall, moves to the partition."""
    for name in idt.MASTER_WC_REMOVED:
        remove("F-43", name)
    door = "Interior door | Master WC"
    low, high, _, hinge = door_frame(door)
    shift = idt.MASTER_PARTITION - high.x
    if abs(shift - 0.102) > DOOR_FIT or abs(hinge - high.x) > DOOR_FIT:
        raise RuntimeError(f"{door}: expected a frame hinged at its partition end, 0.102 m short of it, not {shift:.4f} m")
    translate("F-43", named(door), (shift, 0, 0))
    set_face("F-43", "Master bathroom WC wall | wall", "x", "max", low.x + shift)
    switch = obj("E1-102 | switch | Master bathroom (16)")
    if switch.get("wall") != "Master WC privacy wall | wall":
        raise RuntimeError("E1-102 no longer stands on the master WC's extra wall")
    translate("F-43", [switch], (idt.MASTER_PARTITION - world_bounds(switch)[1].x, 0, 0))
    switch["wall"] = "Master bathroom partition | wall"


def fix_showers():
    """F-42 panels; A-6 wall tile; A-5 heads, valves and drains. The cleanout P1-013 in the shared shower moves onto
    the tile's face."""
    for name, (low, high) in idt.SCREENS.items():
        set_box("F-42", name, low, high)
    for name, boxes in idt.WALL_TILE.items():
        add_boxes("D037", name, list(boxes), "Bathroom wall tile", FIXTURES)
    for shower in idt.SHOWERS:
        for name, boxes in idt.shower_fittings(shower).items():
            add_boxes("D037", name, boxes, "Fixture | Chrome", FIXTURES)
    cleanout = obj("P1-013 | cleanout flush with wall, 2 in | Bathroom (15)")
    if abs(world_bounds(cleanout)[1].y - 10.2860) > 1e-4:
        raise RuntimeError("P1-013 no longer sits on the laundry partition's face")
    translate("D037", [cleanout], (0, -idt.TILE_SKIN, 0))


def fix_vanities():
    """A-5 elevations 5, 9, 12: wall-hung vanities with drawers; F-44 adds the half bath's, its basin raised onto it."""
    for vanity in idt.VANITIES:
        name = vanity.spec.name
        carcass, handles = room_detail.cabinet_boxes(vanity.spec, vanity.low, vanity.high)
        if scene.objects.get(name):
            low, high = world_bounds(obj(name))
            plan = (low.x, low.y, high.x, high.y, high.z)
            if any(abs(a - b) > DOOR_FIT for a, b in zip(plan, (*vanity.low[:2], *vanity.high[:2], vanity.high[2]))):
                raise RuntimeError(f"{name}: its plan bounds or top moved since the survey: {snapshot(obj(name))}")
            ease_bevel(name)
            set_boxes("D037", name, carcass, f"wall-hung, its bottom at {vanity.low[2]:.4f} m, with {len(vanity.spec.fronts)} drawer fronts")
        else:
            add_boxes("F-44", name, carcass, "Interior pale oak", FIXTURES)
        add_boxes("D037", name.replace(" | cabinet", "") + " | handles", handles, "Cabinet hardware", FIXTURES)
    add_box("F-44", "GF powder vanity | top", *idt.POWDER_STONE_TOP, "Pale stone worktop", FIXTURES)
    basin = [obj("GF powder lavatory v2"), obj("GF powder lavatory v2 | faucet")]
    if abs(world_bounds(basin[0])[0].z - (idt.POWDER_TOP - idt.POWDER_BASIN_LIFT)) > 1e-3:
        raise RuntimeError("the half bath's basin is no longer at v2's height")
    translate("F-44", basin, (0, 0, idt.POWDER_BASIN_LIFT))
    remove("F-44", idt.POWDER_TRAP)


def fix_laundry():
    """F-45: the tub on legs; the tap on its back ledge; the stone rim goes. The wire shelf gets brackets (D037)."""
    tub = "Laundry utility sink v2 | tub"
    if abs(centre(obj(tub)).x - sum(idt.TUB_X) / 2) > 1e-3:
        raise RuntimeError(f"{tub} is no longer centred where B-08 measures it")
    basin, legs = idt.laundry_tub()
    set_boxes("F-45", tub, basin, "rebuilt as a 1'-7 1/4\" x 1'-9 5/8\" basin with a back ledge, its rim 2'-10\" up")
    ease_bevel("Laundry utility sink v2 | base")
    set_boxes("F-45", "Laundry utility sink v2 | base", legs, "rebuilt as the tub's four legs")
    set_material("F-45", "Laundry utility sink v2 | base", "Fixture | Chrome")
    remove("F-45", "Laundry utility sink v2 | rim")
    tap = obj("Laundry utility sink v2 | tap")   # a curve: world_bounds would give its origin, so use its bound box
    if abs(min((tap.matrix_world @ Vector(c)).z for c in tap.bound_box) - idt.OLD_TUB_TOP) > 2e-3:
        raise RuntimeError("the laundry tap no longer stands on v2's rim")
    translate("F-45", [tap], (0, 0, idt.TUB_TOP - idt.OLD_TUB_TOP))
    set_material("D037", "Laundry wire shelf", "Wire shelving")
    add_boxes("D037", "Laundry wire shelf | brackets", idt.shelf_brackets(), "Wire shelving", FIXTURES)


def fix_closets():
    """F-48: v2's floating oak shelves go; a wire shelf and rod on A-1's outlines in each closet; linen shelves."""
    for name in idt.OLD_SHELVES:
        remove("F-48", name)
    for closet, runs in idt.CLOSETS.items():
        shelves, rods = idt.closet_parts(runs)
        add_boxes("F-48", f"Closet shelf | {closet}", shelves, "Wire shelving", FIXTURES)
        add_boxes("F-48", f"Closet hanger rod | {closet}", rods, "Wire shelving", FIXTURES)
    add_boxes("F-48", "Linen closet shelves", idt.linen_shelves(), "Wire shelving", FIXTURES)


def fix_interior_bases():
    """F-29 continued: the rooms' tile bases, and the stepped base on the stair."""
    height = room_detail.TILE_BASE_HEIGHT
    for name, (top, polylines) in idt.TILE_BASE.items():
        floor = obj("Ground floor finish" if top < 1 else "Upper floor finish")
        if abs(world_bounds(floor)[1].z - top) > 1e-4:
            raise RuntimeError(f"{name}: the floor's top is not at {top} m")
        add_prisms("F-29", name, idt.tile_base_footprints(polylines), (top, top + height), "Light limestone floor",
                   floor.users_collection[0].name)
    stairs = obj("Stair turn landing").users_collection[0].name
    boxes = []
    for run in idt.STAIR_RUNS:
        steps = [(low.x, high.x, high.z) for low, high in (world_bounds(obj(n)) for n in run.treads)]
        boxes += idt.stepped_base(steps, run.face, run.sign, run.limits)
    add_boxes("F-29", "Tile base | stair", boxes, "Light limestone floor", stairs)
    top = world_bounds(obj("Stair turn landing"))[1].z
    points, closed = idt.STAIR_LANDING
    add_prisms("F-29", "Tile base | stair landing", room_detail.band_footprints(points, closed, idt.BASE_PROUD),
               (top, top + height), "Light limestone floor", stairs)


def fix_stair_finishes():
    """D026 and A-6: the second flight's undersides, seen from the passage and the closet, and the upper slab's
    stair-well edges take the plaster; nothing moves."""
    for n in range(8, 16):
        paint_faces("D037", f"Stair upper flight tread {n}", "Warm white plaster", lambda normal, points: normal.z < -0.99, "downward")
    (x0, y0), (x1, y1) = ((v - 1e-3 for v in idt.STAIR_WELL[0]), (v + 1e-3 for v in idt.STAIR_WELL[1]))
    edges = paint_faces("D037", "Upper floor slab | 6 in", "Warm white plaster",
                        lambda normal, points: abs(normal.z) < 0.1 and all(x0 <= p.x <= x1 and y0 <= p.y <= y1 for p in points),
                        "stair-well edge")
    if edges != 4:
        raise RuntimeError(f"expected the stair well's 4 slab edges, painted {edges}")


def fix_bath_facade_frame():
    """F-49 (D038): the front facade's frame no longer runs through the master shower."""
    if snapshot(obj(idt.FRAME_FASCIA)) != [[round(v, 4) for v in corner] for corner in idt.FRAME_FASCIA_BOUNDS]:
        raise RuntimeError(f"{idt.FRAME_FASCIA} is {snapshot(obj(idt.FRAME_FASCIA))}, not v2's")
    set_boxes("F-49", idt.FRAME_FASCIA, list(idt.FRAME_FASCIA_KEEP), "its ledge in the master bath and a zero-width box removed")
    remove("F-49", idt.FRAME_RETURN)


def fix_interiors():
    for name, values in S12_MATERIALS.items():
        new_material(name, *values)
    for step in (fix_interior_floors, fix_closet_wall, fix_master_wc_wall, fix_showers, fix_vanities, fix_laundry,
                 fix_closets, fix_interior_bases, fix_stair_finishes, fix_bath_facade_frame):
        step()


# --- S13 step 2 (D040): the exterior, F-50...F-59; the geometry is exterior_detail.py's
def add_wedges(fix, name, wedges, material, collection):
    """A new object of triangular prisms, each six world points (the triangle at one end, then at the other)."""
    points = [Vector(q) for wedge in wedges for q in wedge]
    middle = Vector(tuple((min(q[i] for q in points) + max(q[i] for q in points)) / 2 for i in range(3)))
    bm = bmesh.new()
    for wedge in wedges:
        v = [bm.verts.new(Vector(q) - middle) for q in wedge]
        for face in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
            bm.faces.new([v[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)
    bpy.data.collections[collection].objects.link(o)
    log(fix, o, "added", None)
    return o


def expect_bounds(name, low, high):
    found = world_bounds(obj(name))
    if any(abs(a - b) > 1e-3 for a, b in zip((*found[0], *found[1]), (*low, *high))):
        raise RuntimeError(f"{name} is {snapshot(obj(name))}, not where the S13 survey measured it")


def fix_front_frame():
    """F-50: the frame's top band as a 2'-6" box on the front plane, and its 1'-8" left member; F-51: the right
    wall's exposed-concrete panel in front of the 19'-6" volume."""
    band = "White frame upper fascia"
    expect_bounds(band, (edt.FRAME_X[0], 0.50292, edt.ROOF_SLAB[0]), (edt.FRAME_X[1], 0.762, edt.FRAME_TOP))
    expect_bounds("Tall front facade | top 19 ft 6 in", (edt.FRAME_X[1], edt.VOLUME_FACE, 3.048), (7.6708, 0.762, 5.9436))
    expect_bounds("Roof parapet.002", (1.4224, -0.152, edt.ROOF_SLAB[1]), (7.5186, 0.0004, 5.3594))
    expect_bounds("Roof parapet.003", (1.27, -0.152, edt.ROOF_SLAB[1]), (1.4224, 6.0964, 5.3594))
    expect_bounds("UF bathroom left return | wall.002", (1.27, edt.BATH_FACE, edt.UF_SLAB_TOP), (1.4224, 1.6256, edt.ROOF_SLAB[0]))
    expect_bounds("Carport white fascia", (1.27, -0.152, 2.438), (7.6708, 0.0, edt.FASCIA_TOP))
    collection = obj(band).users_collection[0].name
    set_boxes("F-50", band, [edt.frame_top_band()], "the frame's top band: 2'-6\" deep on the front plane, on the roof slab")
    set_face("F-50", "Roof parapet.002", "x", "min", edt.FRAME_X[1])      # the band takes its place in front of window A
    set_face("F-50", "Roof parapet.003", "y", "min", edt.VOLUME_FACE)     # and of the bath
    add_boxes("F-50", "Front frame | left member", edt.frame_left_member(), "Warm white plaster", collection)
    expect_bounds(edt.RIGHT_WALL, *edt.RIGHT_WALL_BOUNDS)
    wall, panel = edt.concrete_panel()
    set_boxes("F-51", edt.RIGHT_WALL, wall, "its stretch in front of the 19'-6\" volume, 9'-6\" up, became the concrete panel")
    add_box("F-51", "Exposed concrete panel | right front", *panel, "Concrete", obj(edt.RIGHT_WALL).users_collection[0].name)
    paint_faces("F-51", "Exposed concrete panel | right front", "Warm white plaster", lambda normal, points: normal.x < 0.9,
                "inner, end and edge")             # only the facade's face is exposed concrete


def fix_slab_edges():
    """F-52: the three slabs' edges, the facades' only outward concrete, take the plaster; tops and undersides keep
    their materials. The upper slab's stair-well edges are plaster already (D037)."""
    for name in ("Ground slab | footprint A-1", "Upper floor slab | 6 in", "Roof slab | 5 in nominal"):
        if paint_faces("F-52", name, "Warm white plaster", lambda normal, points: abs(normal.z) < 0.1, "vertical edge") < 4:
            raise RuntimeError(f"{name}: fewer than four edges painted")


def fix_openings():
    """F-53: frames, glass, sills and drips; F-54: window D's meeting rails; F-55: door 1's pull bar."""
    for prefix, assembly in edt.ASSEMBLIES.items():
        objects = [o for o in scene.objects if o.name.startswith(prefix + " | ")]
        unknown = [o.name for o in objects if edt.kind(o.name) not in edt.FRAME_KINDS + ("glass", "handle")]
        if unknown or not objects:
            raise RuntimeError(f"{prefix}: unexpected parts {unknown} or none")
        parts = {o.name: tuple(tuple(v) for v in world_bounds(o)) for o in objects}
        out = edt.layout(assembly, parts)
        fix = "F-54" if assembly.single_hung else "F-53"
        for name, boxes in out["parts"].items():
            what = "glass" if edt.kind(name) == "glass" else "frame"
            set_boxes("F-53", name, boxes, f"{what} at A-6's profile: {len(boxes)} box(es)")
        collection = objects[0].users_collection[0].name
        if out["meeting rail"]:
            add_boxes(fix, f"{prefix} | meeting rail", out["meeting rail"], "Dark bronze aluminum", collection)
        if out["exterior sill"]:
            add_wedges("F-53", f"{prefix} | exterior sill", out["exterior sill"], "Warm white plaster", collection)
            add_boxes("F-53", f"{prefix} | head drip", out["head drip"], "Warm white plaster", collection)
        for name, move in out["moves"].items():
            if name == edt.PULL_BAR:
                frame = [parts[n] for n in parts if edt.kind(n) in edt.FRAME_KINDS]
                door = (tuple(min(b[0][i] for b in frame) for i in range(3)), tuple(max(b[1][i] for b in frame) for i in range(3)))
                glass = out["parts"][prefix + " | glass"][0]
                def u_centre(n):
                    u = edt.local(assembly.normal, parts[n])[0]
                    return (u[0] + u[1]) / 2
                latch = min((n for n in parts if edt.kind(n) == "jamb"), key=lambda n: abs(u_centre(n) - u_centre(name)))
                set_box("F-55", name, *edt.pull_bar(assembly.normal, door, out["parts"][latch][0], (glass[0][1] + glass[1][1]) / 2))
            else:
                translate("F-53", [obj(name)], move)


def fix_drains():
    """F-58: two splash blocks down to the ground; F-57: a leader outlet over each block."""
    for block, wall in edt.OUTLET_WALLS.items():
        o = next(o for o in scene.objects if o.name.startswith(block + " | "))
        low, high = world_bounds(o)
        if block in edt.FLOATING_BLOCKS:
            if abs(low.z - 0.00762) > 1e-3:
                raise RuntimeError(f"{o.name} no longer floats at the floor's level: {snapshot(o)}")
            dx = edt.PIER_FACE - high.x if block == "A2-008" and high.x > edt.PIER_FACE else 0.0
            translate("F-58", [o], (dx, 0, edt.FLOATING_BLOCKS[block] - low.z))
            low, high = world_bounds(o)
        add_box("F-57", f"Drain outlet | {block}", *edt.outlet((tuple(low), tuple(high)), wall), "White porcelain",
                o.users_collection[0].name)


def fix_overlaps():
    """F-59: the tiled volume and its return clear the right wall, the slab and the parapet; the floor finishes' outer
    edges move 1 mm inside the walls' faces."""
    expect_bounds(edt.TALL_FACADE, *edt.TALL_FACADE_BOUNDS)
    set_boxes("F-59", edt.TALL_FACADE, edt.tall_facade(), "clear of the right wall, the roof slab, the parapet and the bedroom wall")
    expect_bounds(edt.RETURN, (7.5184, 0.762, edt.ROOF_SLAB[1]), (edt.RIGHT_FACE, 2.286, 5.9436))
    set_face("F-59", edt.RETURN, "z", "min", edt.PARAPET_TOP)
    faces = {"Upper floor finish": (("x", "min"), ("x", "max"), ("y", "min"), ("y", "max")),
             "Ground floor finish": (("x", "min"), ("x", "max"), ("y", "max")),
             "Carport floor | polished concrete": (("x", "max"),)}
    for name, sides in faces.items():
        for axis, side in sides:
            low, high = world_bounds(obj(name))
            value = (low if side == "min" else high)[AXES[axis]]
            set_face("F-59", name, axis, side, value + (edt.FINISH_INSET if side == "min" else -edt.FINISH_INSET))


def fix_exteriors():
    for step in (fix_front_frame, fix_slab_edges, fix_openings, fix_drains, fix_overlaps):
        step()


# --- S16 step 3 (D050, D051): the N.I.C. appliances as generic staging models (D017); the geometry is
# appliance_detail.py's. Runs last, after the engineer elements were placed against v2's placeholders: the reshaped
# refrigerator, washer and dryer are deeper than those, so fix_appliances checks that no placed element meets a part.
STAGING_LABEL = "staging: generic N.I.C. appliance (D017), S16 step 3 (D051)"


def solids_mesh(name, inverse, solids):
    """One mesh of solids (two vertex loops each, world metres), capped at both ends, in the local space given by
    `inverse`. Caps of more than four corners are triangulated, as add_prism's are."""
    bm = bmesh.new()
    caps = []
    for solid in solids:
        ends = [[bm.verts.new(inverse @ Vector(p)) for p in loop] for loop in solid]
        caps += [bm.faces.new(ends[0]), bm.faces.new(ends[1][::-1])]
        for i in range(len(ends[0])):
            j = (i + 1) % len(ends[0])
            bm.faces.new((ends[0][j], ends[0][i], ends[1][i], ends[1][j]))
    bmesh.ops.triangulate(bm, faces=[c for c in caps if len(c.verts) > 4], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def set_solids(fix, name, solids, action):
    """Replace an object's mesh with solids, keeping its name, transform, materials and modifiers (as set_boxes)."""
    o = obj(name)
    before = snapshot(o)
    old = o.data
    mesh = solids_mesh(old.name + " s16", o.matrix_world.inverted(), solids)
    for material in old.materials:
        mesh.materials.append(material)
    o.data = mesh
    if old.users == 0:
        data_name = old.name
        bpy.data.meshes.remove(old)
        mesh.name = data_name
    log(fix, o, action, before)
    return o


def add_solids(fix, name, solids, material, collection):
    """A new object made of solids, with its origin at the centre of their bounds."""
    low, high = (Vector(v) for v in adt.bounds(solids))
    middle = (low + high) / 2
    mesh = solids_mesh(name, Matrix.Translation(-middle), solids)
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    require_name(o, name)
    o.matrix_world = Matrix.Translation(middle)  # not .location: matrix_world would stay stale until a depsgraph update
    bpy.data.collections[collection].objects.link(o)
    log(fix, o, "added", None)
    return o


def fix_appliances():
    """D051: the refrigerator, the wall oven and the microwave in the tall cabinet's opening, the island cooktop, and the
    washer and dryer. v2's appliance objects are reshaped under their names (the refrigerator's case turns stainless);
    the other parts are new objects."""
    template = next(m for m in obj(adt.TALL).modifiers if m.type == "BEVEL")
    for name, value, found in (("the cabinets' bevel", room_detail.EASE, template.width),
                               ("the upper floor finish's top", adt.UF_TOP, world_bounds(obj("Upper floor finish"))[1].z),
                               ("the island's stone top", adt.ISLAND_TOP, world_bounds(obj("Kitchen island stone top"))[1].z),
                               ("the tall cabinet's front", adt.CABINET_FRONT, world_bounds(obj(adt.TALL))[0].x),
                               ("the laundry wall's face", adt.WALL_FACE, world_bounds(obj("Laundry bathroom partition | wall"))[1].y)):
        if abs(found - value) > 1e-4:
            raise RuntimeError(f"{name} is {found:.5f} m, not {value} m as appliance_detail.py assumes")
    for part in adt.parts():
        if part.name in adt.BEFORE:
            o = obj(part.name)
            found = world_bounds(o)
            if any(abs(a - b) > 1e-3 for a, b in zip((*found[0], *found[1]), (*adt.BEFORE[part.name][0], *adt.BEFORE[part.name][1]))):
                raise RuntimeError(f"{part.name} is {snapshot(o)}, not where appliance_detail.py expects it")
            if len(o.data.materials) != 1 or o.data.users > 1 or o.material_slots[0].link != "DATA":
                raise RuntimeError(f"{part.name}: expected one material slot, linked to its own mesh")
            bevelled = any(m.type == "BEVEL" for m in o.modifiers)
            if part.bevel and not bevelled:
                raise RuntimeError(f"{part.name}: no bevel to ease; its modifiers are {[m.type for m in o.modifiers]}")
            if bevelled and not part.bevel and len(part.solids) > 1:
                raise RuntimeError(f"{part.name}: a bevel would round the seams between its {len(part.solids)} solids")
            set_solids("D051", part.name, part.solids, f"reshaped as the S16 staging model ({len(part.solids)} solids)")
            if o.data.materials[0].name != part.material:
                set_material("D051", part.name, part.material)
            if part.bevel:
                ease_bevel(part.name)
        else:
            o = add_solids("D051", part.name, part.solids, part.material, FIXTURES)
            if part.bevel:
                bevel = o.modifiers.new(template.name, "BEVEL")
                for prop in ("width", "segments", "limit_method", "angle_limit", "harden_normals", "offset_type", "affect",
                             "miter_outer", "use_clamp_overlap"):
                    setattr(bevel, prop, getattr(template, prop))
        o["staging"] = STAGING_LABEL
    clear_of_elements([obj(part.name) for part in adt.parts()])


def clear_of_elements(parts):
    """Raise if a placed engineer-sheet element (S06b) overlaps an appliance part by more than 1 mm on every axis."""
    ids = {row["id"] for row in json.loads((ROOT / "evidence/v3/element-positions.json").read_text(encoding="utf-8"))["elements"]}
    elements = [(e, world_bounds(e)) for e in scene.objects if e.type == "MESH" and e.name.split(" | ")[0] in ids]
    if not elements:
        raise RuntimeError("no placed engineer elements found to check the appliances against")
    for o in parts:
        low, high = world_bounds(o)
        for e, (e_low, e_high) in elements:
            if all(min(high[i], e_high[i]) - max(low[i], e_low[i]) > 1e-3 for i in range(3)):
                raise RuntimeError(f"{o.name} meets the placed element {e.name}")


# --- F-07, F-09...F-13: engineer-sheet elements at their tabulated positions (S06b)
def fix_engineer_elements():
    table = json.loads((ROOT / "evidence/v3/element-positions.json").read_text(encoding="utf-8"))
    record["elements_table"] = {"path": "evidence/v3/element-positions.json", "rows": len(table["elements"])}
    record["elements_placed"] = place_elements.place(scene, table["elements"], log)


def rebuild_review(stage):
    """Port of archive/session-scripts/audit/render_review_v2.py: copies clipped at sill height."""
    title = "Review - Ground floor" if stage == "ground" else "Review - Upper floor"
    previous = bpy.data.scenes.get(title)
    if previous:
        for collection in list(previous.collection.children):
            for o in list(collection.all_objects):
                data = o.data
                bpy.data.objects.remove(o)
                if data is not None and data.users == 0 and isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
            bpy.data.collections.remove(collection)
        bpy.data.scenes.remove(previous)
    floor = 0 if stage == "ground" else 8.5
    cut = (floor + 3.3) * FT
    geometry = bpy.data.collections.new(title + " geometry")
    copies = 0
    for o in list(scene.objects):
        if o.type not in {"MESH", "CURVE"}:
            continue
        points = [o.matrix_world @ Vector(v) for v in o.bound_box]
        low, high = min(p.z for p in points), max(p.z for p in points)
        if low > cut or (high < (floor - 0.6) * FT and not (stage == "upper" and o.name.startswith("Stair"))):
            continue
        copy = o.copy()
        copy.data = o.data.copy()
        geometry.objects.link(copy)
        copy.hide_render = False
        copies += 1
        if high > cut and copy.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(copy.data)
            plane = copy.matrix_world.inverted() @ Vector((0, 0, cut))
            normal = copy.matrix_world.to_3x3().transposed() @ Vector((0, 0, 1))
            result = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=plane,
                                            plane_no=normal, clear_outer=True, clear_inner=False, dist=0.00001)
            edges = [e for e in result["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if edges:
                bmesh.ops.holes_fill(bm, edges=edges, sides=0)
            bm.to_mesh(copy.data)
            bm.free()
    labels = ([("CARPORT", 14, 10), ("LIVING", 5.5, 27), ("DINING", 5.5, 42), ("FAMILY", 18.5, 43), ("KITCHEN", 19, 32),
               ("PORCH", 2, 18), ("WC", 8.8, 23)] if stage == "ground" else
              [("MASTER", 18.4, 7), ("BATH", 7.5, 7), ("W.I.C.", 19, 17.3), ("BEDROOM 3", 5.5, 27), ("BEDROOM 2", 5.5, 45),
               ("BEDROOM 1", 18.5, 45), ("LAUNDRY", 20, 37.4), ("BATH", 20, 30.7), ("HALL", 13.1, 30)])
    ink = bpy.data.materials.get("Dark bronze aluminum")
    for text, x, y in labels:
        data = bpy.data.curves.new("Plan label", "FONT")
        data.body, data.align_x, data.size = text, "CENTER", 0.45 * FT
        data.materials.append(ink)
        label = bpy.data.objects.new("Plan label " + text, data)
        label.location = (x * FT, y * FT, (floor + 0.08) * FT)
        geometry.objects.link(label)
    review = bpy.data.scenes.new(title)
    review.collection.children.link(geometry)
    camera = bpy.data.objects["Camera - Ground floor plan" if stage == "ground" else "Camera - Upper floor plan"]
    for o in scene.objects:
        if o.type == "LIGHT":
            review.collection.objects.link(o)
    review.collection.objects.link(camera)
    camera.data.ortho_scale = 60 * FT
    review.camera, review.world = camera, scene.world
    review.render.engine = scene.render.engine
    if hasattr(review, "cycles"):
        review.cycles.samples, review.cycles.use_denoising = 32, True
    review.view_settings.view_transform = scene.view_settings.view_transform
    review.render.resolution_x, review.render.resolution_y, review.render.resolution_percentage = 950, 1500, 100
    review.unit_settings.system, review.unit_settings.scale_length = "IMPERIAL", 1
    review["Purpose"] = "Cutaway review view, rebuilt by scripts/build_v3.py. Edit the main architectural scene for full-height components."
    rendered = None
    if args.previews:
        rendered = (ROOT / args.previews / f"house-{stage}-floor-v3.png").resolve()
        review.render.filepath = str(rendered)
        bpy.context.window.scene = review
        bpy.ops.render.render(write_still=True)
        bpy.context.window.scene = scene
    return {"scene": title, "cut_height_m": round(cut, 4), "copies": copies,
            "preview": rendered.relative_to(ROOT).as_posix() if rendered else None}


record = {
    "schema_version": 1,
    "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "blender_version": bpy.app.version_string,
    "input_model": source.relative_to(ROOT).as_posix(),
    "output_model": args.output,
    "scope": "Plans S06a, S06b, S09, S11, S12, S13 and S16 and the 2026-11-04 stair review: architectural corrections F-01...F-06 and F-14...F-59, the owner's carport garage door (D022), S11 kitchen joinery (D026), S12 interior detail (D037), S13 exterior detail (D040) and the S16 appliances (D051), and the engineer-sheet elements F-07 and F-09...F-13",
    "status": "failed",
}
try:
    for step in (fix_kitchen_return, fix_storage_closet, fix_closet_side_wall, fix_piers, fix_grade, fix_bedroom_doors,
                 fix_master_wc, fix_powder_door, fix_master_partition, fix_bedroom_3_doors, fix_master_bedroom_door,
                 fix_door_hands, fix_master_wardrobe_door, fix_laundry_door, fix_kitchen, fix_fixture_offsets, fix_mirror_and_shelf, fix_window_g,
                 fix_parapets, fix_front_edge, fix_porch_canopy, fix_stair_closet_wall, fix_engineer_elements,
                 fix_garage_door, fix_stair_guard, fix_door_heads, fix_reference_room, fix_interiors, fix_exteriors,
                 fix_appliances):  # these last: element placement casts rays
        step()
    record["review_scenes"] = [rebuild_review("ground"), rebuild_review("upper")]
    scene["model_revision"] = "v3"
    bpy.context.window.scene = scene
    # v2 carries data no scene uses (objects, meshes, curves); drop it rather than save it into v3.
    blocks = sum(len(c) for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials))
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    record["orphans_purged"] = {"objects_meshes_curves_materials": blocks - sum(len(c) for c in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials))}
    output = (ROOT / args.output).resolve()
    if output == source:
        raise RuntimeError("refusing to save over the input model")
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backup beside the registered model
    bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False, compress=True)
    record["changes"] = changes
    record["status"] = "built"
except Exception as error:
    record["error"] = repr(error)
    record["changes"] = changes
finally:
    path = (ROOT / args.record).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
if record["status"] != "built":
    raise SystemExit(1)
