"""Place the engineer-sheet elements of evidence/v3/element-positions.json in the v3 master (plan S06b).

Imported by build_v3.py inside Blender. Each element becomes a simple generic housing at its drawn
plan position: on the nearest wall face, under the ceiling, on the floor or grade, or on the roof,
found from the model's geometry. Heights the sheets do not give are labelled `proposed`. Every
object carries the element's ID, type, `per <sheet>` label and the plan axes its position is
checked on (wall items only along the wall, since the symbol's offset from the wall is diagrammatic).
"""
import math

import bpy
from mathutils import Matrix, Vector

FLOORS = {"GF": 0.0, "UF": 2.5908}
GRADE = -0.2032
ROOF_CLEAR = (0.1624, 7.5084)  # 1 cm inside the 6" parapets (F-20)
MAIN_ROOF, LOW_ROOF = ("Roof finish",), ("Porch canopy",)  # surfaces roof items may stand on
WET_ROOMS = ("Kitchen", "Half bath", "Bathroom", "Master bathroom", "Laundry")
COLLECTIONS = {
    "lights": "12 Lighting fixtures - E-sheets",
    "plumbing": "13 Plumbing - visible",
    "devices": "14 Electrical devices - E-sheets",
    "mechanical": "15 Mechanical - M-1 generic units",
}
FIX = {"E-1": "F-12", "E-2": "F-12", "P-1": "F-09", "M-1": "F-13", "A-2": "F-11"}
WALL_WORDS = ("| wall", "sill wall", "nib", "column", "pier", "partition", "| jamb return", "| head wall", "backsplash")
MATERIALS = {"Appliance dark metal": ("meter socket", "condensing unit", "solar"), "Concrete": ("splash block", "water meter", "valve in box"),
             "Fixture | Chrome": ("hose bib", "cleanout", "vent riser", "riser to the solar", "roof drain")}
PROPOSED = "proposed: the sheets give no height (E-3 notes not read)"

# type -> (shape, collection, width, depth, height, mount, centre height above the floor or None, height note)
# Width runs along the wall (or x), depth out from it (or y). Mounts: wall, ceiling, floor, roof, inside.
RULES = {
    "light outlet": ("box", "lights", 0.30, 0.30, 0.06, "ceiling", None, "surface fixture under the ceiling; type per RFI-007"),
    "switch": ("box", "devices", 0.07, 0.012, 0.115, "wall", 1.219, PROPOSED + ", 4'-0\" to centre"),
    "duplex receptacle": ("box", "devices", 0.07, 0.012, 0.115, "wall", 0.406, PROPOSED + ", 1'-4\"; 3'-6\" in wet rooms"),
    "low-voltage outlet": ("box", "devices", 0.07, 0.012, 0.115, "wall", 0.406, PROPOSED + ", 1'-4\""),
    "smoke detector (interconnected)": ("cylinder", "devices", 0.13, 0.13, 0.035, "ceiling", None, "on the ceiling at the drawn position"),
    "carport motor junction box": ("box", "devices", 0.12, 0.12, 0.02, "ceiling", None, "ceiling box, location to coordinate (E-1 note A)"),
    "carport motor control junction box": ("box", "devices", 0.12, 0.02, 0.12, "wall", 1.219, PROPOSED + ", beside the control switch"),
    "kitchen hood junction box": ("box", "devices", 0.12, 0.12, 0.02, "ceiling", None, "ceiling box over the island (E-1 note C)"),
    "service junction box": ("box", "devices", 0.15, 0.06, 0.15, "wall", 0.30, PROPOSED + ", near grade at the pier"),
    "range outlet, 50 A": ("box", "devices", 0.10, 0.10, 0.10, "inside", 0.30, "inside the island cabinet, not visible"),
    "water heater outlet, 30 A": ("box", "devices", 0.07, 0.012, 0.115, "wall", 1.981, "6'-6\" AFF, per the E-1 note at the laundry"),
    "dryer outlet": ("box", "devices", 0.11, 0.012, 0.115, "wall", 1.067, PROPOSED + ", 3'-6\""),
    "meter socket with main breaker": ("box", "devices", 0.28, 0.12, 0.38, "wall", 1.524, PROPOSED + ", 5'-0\" to centre"),
    "load centre (PA), 200 A, 40 spaces": ("box", "devices", 0.36, 0.10, 0.75, "wall", 1.524, PROPOSED + ", 5'-0\" to centre"),
    "hose bib": ("box", "plumbing", 0.06, 0.12, 0.10, "wall", 0.457, PROPOSED + ", 1'-6\""),
    "cleanout flush with floor or grade, 3 in": ("cylinder", "plumbing", 0.12, 0.12, 0.005, "floor", None, "flush with the surface"),
    "cleanout flush with wall, 2 in": ("box", "plumbing", 0.12, 0.008, 0.12, "wall", 0.30, PROPOSED + ", 1'-0\""),
    "water meter": ("box", "plumbing", 0.30, 0.50, 0.03, "floor", None, "meter box lid at grade"),
    "ball valve in box, 3/4 in": ("box", "plumbing", 0.25, 0.25, 0.03, "floor", None, "valve box lid at grade"),
    "sanitary vent riser, 2 in, up to roof": ("cylinder", "plumbing", 0.06, 0.06, 0.30, "roof", None, "roof vent pipe above the riser; roof exit inferred"),
    "cold-water riser to the solar water heater, 1/2 in": ("cylinder", "plumbing", 0.025, 0.025, 0.25, "roof", None, "roof stub above the riser; inferred"),
    "water heater P-8": ("box", "plumbing", 0.35, 0.13, 0.55, "wall", 1.45, PROPOSED + ", below its 6'-6\" outlet"),
    "A/C wall-mounted air handler": ("box", "mechanical", 0.991, 0.305, 0.30, "wall", None, "high on the wall, top 6\" below the ceiling; generic per D017"),
    "A/C condensing unit": ("box", "mechanical", 0.305, 0.991, 0.55, "roof", None, "on the roof; 0.55 m high is generic per D017"),
    "roof drain": ("box", "plumbing", 0.15, 0.15, 0.03, "roof", None, "drain body on the roof surface (A-2 detail A)"),
    "splash block 18 x 18 in": ("box", "plumbing", 0.4572, 0.4572, 0.05, "floor", None, "on grade under the leader"),
}
NAMES = {  # object names carry the words the room audit's presence checks look for
    "light outlet": "ceiling light fixture",
    "sanitary vent riser, 2 in, up to roof": "roof vent pipe, 2 in",
    "cold-water riser to the solar water heater, 1/2 in": "solar water heater cold-water stub",
}


def walls(scene, z):
    """Axis-aligned bounds of the wall-like boxes that span height z."""
    found = []
    for o in scene.objects:
        if o.type != "MESH" or not any(word in o.name for word in WALL_WORDS) or o.get("element_id"):
            continue
        corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
        low = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
        high = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
        if low.z - 0.01 <= z <= high.z + 0.01:
            found.append((o.name, low, high))
    return found


def wall_face(scene, x, y, z, width, reach=0.9):
    """Closest wall piece spanning height z: (point on its long face, outward normal, along-wall axis, name, slide).

    The item goes on the long face on the symbol's side, clamped so it fits on the piece; `slide` is how far
    it moved along the wall to fit (a symbol drawn over glazing or past a wall's end).
    """
    best = None
    for name, low, high in walls(scene, z):
        nearest = (min(max(x, low.x), high.x), min(max(y, low.y), high.y))
        gap = math.hypot(x - nearest[0], y - nearest[1])
        if gap <= reach and (best is None or gap < best[0]):
            best = (gap, name, low, high)
    if best is None:
        return None
    _, name, low, high = best
    along = 0 if high.x - low.x >= high.y - low.y else 1
    across = 1 - along
    p = (x, y)
    sign = 1.0 if p[across] >= (low[across] + high[across]) / 2 else -1.0
    half = min(width / 2, (high[along] - low[along]) / 2)
    point, normal = [0.0, 0.0], [0.0, 0.0]
    point[across] = high[across] if sign > 0 else low[across]
    point[along] = min(max(p[along], low[along] + half), high[along] - half)
    normal[across] = sign
    return Vector((point[0], point[1], z)), Vector((normal[0], normal[1], 0.0)), "xy"[along], name, point[along] - p[along]


def cast(scene, origin, direction, with_object=False):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hit, location, _normal, _index, hit_object, _matrix = scene.ray_cast(depsgraph, Vector(origin), Vector(direction), distance=12.0)
    if with_object:
        return (location, hit_object.name) if hit else (None, None)
    return location if hit else None


def material(kind):
    return next((name for name, words in MATERIALS.items() if any(w in kind for w in words)), "White porcelain")


def surface_under(scene, x, y, width, depth, top, surfaces=None):
    """Heights hit straight down at the footprint's centre and four corners; None where a cast misses or hits another object."""
    heights = []
    for sx, sy in ((0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        surface, name = cast(scene, (x + sx * (width / 2 - 0.001), y + sy * (depth / 2 - 0.001), top), (0, 0, -1), with_object=True)
        ok = surface is not None and (surfaces is None or name.startswith(surfaces))
        heights.append(surface.z if ok else None)
    return heights


def overlaps(box, others, clearance=0.02):
    x0, y0, x1, y1 = box
    return any(x0 < b[2] + clearance and b[0] - clearance < x1 and y0 < b[3] + clearance and b[1] - clearance < y1 for b in others)


def roof_spot(scene, x, y, width, depth, surfaces, occupied):
    """Nearest spot within 0.4 m whose whole footprint sits on one of `surfaces`, clear of other roof items."""
    low, high = ROOF_CLEAR
    x0 = min(max(x, low + width / 2), high - width / 2)
    steps = [round(0.05 * k, 2) for k in range(-8, 9)]
    for dx, dy in sorted(((dx, dy) for dx in steps for dy in steps), key=lambda d: (math.hypot(*d), d)):
        cx, cy = x0 + dx, y + dy
        box = (cx - width / 2, cy - depth / 2, cx + width / 2, cy + depth / 2)
        heights = surface_under(scene, cx, cy, width, depth, 12.0, surfaces)
        if None in heights or max(heights) - min(heights) > 0.01 or overlaps(box, occupied):
            continue
        occupied.append(box)
        return cx, cy, heights[0], (round(cx - x, 4), round(dy, 4))
    raise RuntimeError(f"no clear roof surface within 0.4 m of {x:.2f}, {y:.2f}")


def gang(plans):
    """Spread wall items that would overlap on one face side by side along the wall, centred where they were."""
    faces = {}
    for p in plans:
        if p["mount"] == "wall":
            faces.setdefault((p["wall"], round(p["normal"].x), round(p["normal"].y)), []).append(p)
    for items in faces.values():
        items.sort(key=lambda p: p["centre"][p["along"]])
        clusters = []
        for p in items:
            last = clusters[-1][-1] if clusters else None
            touching = last is not None and abs(p["centre"][p["along"]] - last["centre"][last["along"]]) < (p["size"][0] + last["size"][0]) / 2 + 0.01 \
                and abs(p["centre"].z - last["centre"].z) < (p["size"][2] + last["size"][2]) / 2
            if touching:
                clusters[-1].append(p)
            else:
                clusters.append([p])
        for cluster in (c for c in clusters if len(c) > 1):
            along = cluster[0]["along"]
            total = sum(p["size"][0] for p in cluster) + 0.01 * (len(cluster) - 1)
            cursor = sum(p["centre"][along] for p in cluster) / len(cluster) - total / 2
            for p in sorted(cluster, key=lambda p: p["row"]["id"]):
                new = cursor + p["size"][0] / 2
                p["extra"]["ganged_along_wall_m"] = round(new - p["centre"][along], 4)
                p["centre"][along] = new
                cursor += p["size"][0] + 0.01


def make(name, shape, size, centre, normal, material, collection):
    width, depth, height = size
    if shape == "cylinder":
        segments = 16
        verts = [(math.cos(2 * math.pi * k / segments) * width / 2, math.sin(2 * math.pi * k / segments) * depth / 2, dz)
                 for dz in (-height / 2, height / 2) for k in range(segments)]
        faces = [tuple(range(segments))[::-1], tuple(range(segments, 2 * segments))]
        faces += [(k, (k + 1) % segments, segments + (k + 1) % segments, segments + k) for k in range(segments)]
    else:
        verts = [(sx * width / 2, sy * depth / 2, sz * height / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(bpy.data.materials[material])
    o = bpy.data.objects.new(name, mesh)
    # Local +y (depth) points out of the wall along `normal`.
    angle = math.atan2(-normal.x, normal.y) if normal is not None else 0.0
    o.matrix_world = Matrix.Translation(centre) @ Matrix.Rotation(angle, 4, "Z")
    bpy.data.collections[collection].objects.link(o)
    return o


def place(scene, rows, log):
    """Create one object per table row (and the proposed solar heater); returns the number placed."""
    for name in COLLECTIONS.values():
        if name not in bpy.data.collections:
            scene.collection.children.link(bpy.data.collections.new(name))
    plans, occupied = [], []
    for row in rows:
        shape, group, width, depth, height, mount, centre_height, note = RULES[row["type"]]
        floor = FLOORS.get(row["floor"], FLOORS["UF"])
        x, y, normal, axes, along, extra = row["x_m"], row["y_m"], None, "xy", None, {}
        if row["type"] == "light outlet" and row["mount"] == "wall":
            width, depth, height, mount, centre_height = 0.20, 0.10, 0.15, "wall", 2.2
            note = "wall light above 6'-0\" AFF (E-1 note E); 7'-2\" (2.2 m) proposed, clear of the 6'-10\" mirror top"
        if row["type"] == "duplex receptacle" and row["room"].startswith(WET_ROOMS):
            centre_height = 1.067
        if mount == "wall":
            if row["type"] == "A/C wall-mounted air handler":
                top = cast(scene, (x, y, floor + 1.2), (0, 0, 1))
                centre_height = (top.z if top else floor + 2.438) - floor - 0.1524 - height / 2
            z = floor + centre_height
            face = wall_face(scene, x, y, z, width)
            if face is None:
                raise RuntimeError(f"{row['id']}: no wall within 0.9 m of {x:.2f}, {y:.2f}")
            point, normal, axes, wall, slide = face
            centre, along, extra = point + normal * (depth / 2), "xy".index(axes), {"wall": wall}
            if abs(slide) > 0.05:  # moved along the wall to fit: that axis is no longer the drawn position
                axes, extra["slid_along_wall_m"] = "", round(slide, 4)
        else:
            if mount == "roof":
                surfaces = LOW_ROOF if "low roof" in row.get("note", "") else MAIN_ROOF  # A2-015 drains the porch canopy
                x, y, surface_z, shift = roof_spot(scene, x, y, width, depth, surfaces, occupied)
                z = surface_z + height / 2
                if any(shift):  # moved inside or off a parapet, or clear of another roof item
                    axes = "".join(a for a, d in zip("xy", shift) if abs(d) < 0.045)
                    extra = {"shifted_m": list(shift)}
            elif mount == "ceiling":
                surface = cast(scene, (x, y, floor + 1.2), (0, 0, 1))
                if surface is None:
                    raise RuntimeError(f"{row['id']}: no ceiling above {x:.2f}, {y:.2f}")
                z = surface.z - height / 2
            elif mount == "floor":  # rest on the highest surface under the footprint (it may overhang a small step)
                heights = [h for h in surface_under(scene, x, y, width, depth, floor + 1.0) if h is not None]
                z = (max(heights) if heights else GRADE) + height / 2
            else:
                z = floor + centre_height
            centre = Vector((x, y, z))
        plans.append({"row": row, "shape": shape, "group": group, "size": (width, depth, height), "mount": mount,
                      "centre": centre, "normal": normal, "axes": axes, "along": along, "note": note, "extra": extra,
                      "wall": extra.get("wall")})
    gang(plans)
    for p in plans:
        row = p["row"]
        label = NAMES.get(row["type"], row["type"])
        if row["type"] == "light outlet" and row["mount"] == "wall":
            label = "wall light fixture (sconce)"
        o = make(f"{row['id']} | {label} | {row['room']}", p["shape"], p["size"], p["centre"], p["normal"], material(row["type"]),
                 COLLECTIONS[p["group"]])
        o["element_id"], o["element_type"], o["label"] = row["id"], row["type"], row["label"]
        o["drawn_xy_m"], o["position_axes"], o["mount_note"] = [row["x_m"], row["y_m"]], p["axes"], p["note"]
        o["tolerance_m"] = 0.05
        for key, value in p["extra"].items():
            o[key] = value
        if row["type"] == "light outlet":
            o["ies_profile"], o["lumens"], o["cct"] = "", "", ""  # filled in S14
        log(FIX[row["sheet"]] if row["type"] != "water heater P-8" else "F-07", o, f"placed {row['label']}", None)
    sx, sy, sz, _ = roof_spot(scene, 5.6, 11.6, 2.0, 1.2, MAIN_ROOF, occupied)
    solar = make("SOL-01 | solar water heater (proposed, RFI-010) | Roof", "box", (2.0, 1.2, 0.35), Vector((sx, sy, sz + 0.175)),
                 None, "Appliance dark metal", COLLECTIONS["plumbing"])
    solar["label"], solar["mount_note"] = "proposed (RFI-010 default)", "collector and tank not drawn; placed clear of drains, swales and units"
    log("F-10", solar, "placed proposed", None)
    return len(plans) + 1
