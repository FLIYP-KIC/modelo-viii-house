"""S16 step 3 (D050, D051): the N.I.C. appliances as generic staging models (D017) at their drawn places.

Pure Python, no Blender: build_v3.py turns these solids into meshes, and test_appliance_detail.py checks them in CI.
Model metres: +x left to right on A-1, +y front (carport) to rear, +z up. A solid is two vertex loops of the same
length (world metres), its two ends; build_v3.py caps the ends and joins them side by side.

- Refrigerator (A-5 plan and elevation 2): a 36" French-door model, counter depth, 0.91 m wide and 1.78 m high,
  centred in the drawn 3'-2" space under the cabinet over it. Its doors stand 8 cm proud of the cabinets' fronts. Its
  case is stainless too, with a black toe grille: its side shows from the family room at the run's end.
- Wall oven and built-in microwave (A-5 elevation 2): the elevation draws the convection oven with the microwave above
  it in the tall cabinet's middle panel, which room_detail.py now leaves open. They fill it: the oven up to 1.16 m, as
  scaled from the elevation, and the microwave in its trim kit above. The step 2 brief's heights (oven 0.66-1.40 m,
  microwave 1.45-1.93 m) fitted neither that panel nor the drawing, so the drawing's are used.
- Cooktop (A-5 plan): a 30" electric glass cooktop on the island at the drawn place, its glass 6 mm proud of the stone
  top. Its four cooking zones are thin rings on the glass, kept in v2's four burner objects.
- Washer and dryer (A-5 laundry plan and elevation 11): a 27" front-load pair on the v2 placeholders' centres, under
  the wire shelf, with the dryer by the right wall (on the left in elevation 11). They stand 25 mm off the wall, clear
  of its tile base.

Finishes: brushed stainless is Blender's "Cabinet hardware" (Unreal shows it as brushed stainless steel, as the kitchen's
handles); black glass is "Appliance dark metal"; white enamel is "White porcelain"; the door rings and knobs are
"Fixture | Chrome". Every part is a generic staging model (D017): no product is named or copied.
"""
from dataclasses import dataclass
import math

import room_detail

STAINLESS, BLACK_GLASS, ENAMEL, CHROME = "Cabinet hardware", "Appliance dark metal", "White porcelain", "Fixture | Chrome"
REVEAL = room_detail.GAP / 2                    # 1.5 mm, as the cabinet fronts' reveals
TALL = "Kitchen tall cabinet | appliance housing"

# Kitchen: the right run faces -x, into the kitchen.
CABINET_FRONT = 6.882                           # the run's front plane: the tall cabinet's low x (room_detail)
BODY_FRONT = CABINET_FRONT + room_detail.FRONT  # the tall cabinet's body, behind its fronts and in its opening
OPENING_Y, OPENING_Z = next(c for c in room_detail.CABINETS if c.name == TALL).openings[0]
OVEN_TOP = 1.160                                # A-5 elevation 2, scaled: the oven's top, the microwave's bottom
FRAME_DEPTH = 0.025                             # the oven's and the microwave's stainless frames, 6 mm proud
MICRO_CONTROLS = 0.1145                         # the microwave's control strip, from its frame's front-side edge
SPACE_Y = (10.668, 11.633)                      # the drawn 3'-2" refrigerator space (A-5, K-12)
FRIDGE_WIDTH, FRIDGE_HEIGHT = 0.91, 1.78
FRIDGE_BACK = 7.4845                            # v2's back, 34 mm off the right wall
DOOR_PROUD = 0.08                               # the refrigerator's doors stand this far in front of the cabinets
DOOR_DEPTH = 0.073
FREEZER_TOP, TOE = 0.530, 0.100                 # the freezer drawer's top; the grille under it
HANDLE_SECTION, POST_SECTION = 0.018, 0.014

# Island cooktop.
ISLAND_TOP = 0.9144                             # the island's stone top (3'-0")
COOKTOP_X = (4.722368, 5.484368)                # v2's cooktop, 30" wide
COOKTOP_DEPTH, GLASS = 0.533, 0.006             # 21"; the glass's height above the stone
ZONE_LINE, ZONE_HEIGHT = 0.006, 0.0005          # the rings marking the four zones
# v2's burner objects: name -> (zone centre x, y, diameter). Front is -y, the aisle the cook stands in.
ZONES = {
    "Kitchen cooktop v2 | burner": (4.9059, 10.5995, 0.20),      # front left
    "Kitchen cooktop v2 | burner.001": (4.9059, 10.8645, 0.16),  # back left
    "Kitchen cooktop v2 | burner.002": (5.3009, 10.5995, 0.16),  # front right
    "Kitchen cooktop v2 | burner.003": (5.3009, 10.8645, 0.20),  # back right
}

# Laundry: the pair faces +y, from the partition with the bathroom.
UF_TOP = 2.59842                                # the upper floor finish's top
WALL_FACE = 10.3876                             # the laundry face of the laundry and bathroom partition
UNIT_BACK = WALL_FACE + 0.025
UNIT_WIDTH, UNIT_DEPTH, UNIT_HEIGHT = 0.686, 0.76, 0.99   # 27" wide; the doors add 5 cm
DOOR_Z = 3.048                                  # v2's door centres' height
RING = (0.17, 0.24, 0.05)                       # the door ring's inner and outer radius, and its depth
WINDOW_RADIUS, WINDOW_DEPTH = 0.175, 0.035
UNITS = {"Washing machine": ("Laundry circular door", 6.232821), "Dryer": ("Laundry circular door.001", 7.045621)}

# The bounds that build_v3.py finds before it reshapes a v2 object (export record of group 09).
BEFORE = {
    "Fridge": ((6.882384, 10.668, 0.0), (7.484533, 11.633, 1.81)),
    "Kitchen cooktop v2": ((4.722368, 10.440416, 0.920496), (5.484368, 11.023601, 0.935736)),
    "Kitchen cooktop v2 | burner": ((4.826, 10.522713, 0.93726), (4.954016, 10.650728, 0.94488)),
    "Kitchen cooktop v2 | burner.001": ((4.826, 10.813289, 0.93726), (4.954016, 10.941304, 0.94488)),
    "Kitchen cooktop v2 | burner.002": ((5.25272, 10.522713, 0.93726), (5.380735, 10.650728, 0.94488)),
    "Kitchen cooktop v2 | burner.003": ((5.25272, 10.813289, 0.93726), (5.380735, 10.941304, 0.94488)),
    "Washing machine": ((5.860288, 10.393003, 2.5908), (6.605355, 11.036469, 3.45948)),
    "Dryer": ((6.673088, 10.393003, 2.5908), (7.418155, 11.036469, 3.45948)),
    "Laundry circular door": ((6.028605, 11.039326, 2.843784), (6.437037, 11.057613, 3.252216)),
    "Laundry circular door.001": ((6.841405, 11.039326, 2.843784), (7.249837, 11.057613, 3.252216)),
}


@dataclass(frozen=True)
class Part:
    """One Blender object. A part named in BEFORE reshapes that v2 object, keeping its name; its one material becomes
    `material`. Any other part is a new object. `bevel`: the cabinets' 2 mm edge (room_detail.EASE), added to a new
    object or narrowing a reshaped one's."""
    name: str
    material: str
    solids: tuple
    bevel: bool = False


def box(low, high):
    """A box between two corners, as a solid: its bottom and top loops."""
    (x0, y0, z0), (x1, y1, z1) = low, high
    if not (x0 < x1 and y0 < y1 and z0 < z1):
        raise ValueError(f"empty box {low} {high}")
    return tuple(((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)) for z in (z0, z1))


def _point(axis, u, v, w):
    """A world point from a cross-section point (u, v) and a position w along `axis`: (x, z) and y, or (x, y) and z."""
    return (u, w, v) if axis == "y" else (u, v, w)


def _angles(segments):
    return [2 * math.pi * i / segments for i in range(segments)]


def disc(axis, centre, radius, span, segments=48):
    """A cylinder along `axis` ("y" or "z") through `centre` (x, z for "y"; x, y for "z") across `span`."""
    if axis not in ("y", "z") or radius <= 0 or not span[0] < span[1]:
        raise ValueError(f"bad disc {axis} {radius} {span}")
    section = [(centre[0] + radius * math.cos(a), centre[1] + radius * math.sin(a)) for a in _angles(segments)]
    return tuple(tuple(_point(axis, u, v, w) for u, v in section) for w in span)


def ring(axis, centre, inner, outer, span, segments=48):
    """An annulus along `axis` as `segments` four-sided solids, each a sector of it."""
    if axis not in ("y", "z") or not 0 < inner < outer or not span[0] < span[1]:
        raise ValueError(f"bad ring {axis} {inner} {outer} {span}")
    angles = _angles(segments)
    solids = []
    for a, b in zip(angles, angles[1:] + [2 * math.pi]):
        quad = [(r * math.cos(t) + centre[0], r * math.sin(t) + centre[1]) for r, t in ((inner, a), (outer, a), (outer, b), (inner, b))]
        solids.append(tuple(tuple(_point(axis, u, v, w) for u, v in quad) for w in span))
    return tuple(solids)


def bounds(solids):
    points = [p for solid in solids for loop in solid for p in loop]
    return tuple(min(p[i] for p in points) for i in range(3)), tuple(max(p[i] for p in points) for i in range(3))


def handle_x(face, reach, y, z):
    """A bar on two posts standing `reach` proud of a front that faces -x at x = `face`. One of `y`, `z` is a range
    (the bar's length), the other a number (its centre line)."""
    bar_x, post_x = (face - reach, face - reach + HANDLE_SECTION), (face - reach + HANDLE_SECTION, face)
    h, p = HANDLE_SECTION / 2, POST_SECTION / 2
    if isinstance(y, tuple):
        posts = (y[0] + 0.02, y[1] - 0.02)
        return (box((bar_x[0], y[0], z - h), (bar_x[1], y[1], z + h)),
                *(box((post_x[0], c - p, z - p), (post_x[1], c + p, z + p)) for c in posts))
    posts = (z[0] + 0.02, z[1] - 0.02)
    return (box((bar_x[0], y - h, z[0]), (bar_x[1], y + h, z[1])),
            *(box((post_x[0], y - p, c - p), (post_x[1], y + p, c + p)) for c in posts))


def refrigerator():
    middle = sum(SPACE_Y) / 2
    y0, y1 = middle - FRIDGE_WIDTH / 2, middle + FRIDGE_WIDTH / 2
    face, case_front = CABINET_FRONT - DOOR_PROUD, CABINET_FRONT - DOOR_PROUD + DOOR_DEPTH
    fronts = (face, case_front)
    doors = (box((fronts[0], y0, FREEZER_TOP + REVEAL), (fronts[1], middle - REVEAL, FRIDGE_HEIGHT)),
             box((fronts[0], middle + REVEAL, FREEZER_TOP + REVEAL), (fronts[1], y1, FRIDGE_HEIGHT)))
    handles = (*handle_x(face, 0.055, middle - 0.045, (0.88, 1.52)), *handle_x(face, 0.055, middle + 0.045, (0.88, 1.52)),
               *handle_x(face, 0.055, (y0 + 0.10, y1 - 0.10), FREEZER_TOP - 0.06))
    grille = box((case_front - 0.004, y0 + 0.02, 0.012), (case_front, y1 - 0.02, TOE - 0.008))
    return (Part("Fridge", STAINLESS, (box((case_front, y0, 0.0), (FRIDGE_BACK, y1, FRIDGE_HEIGHT)),), bevel=True),
            Part("Fridge | toe grille", BLACK_GLASS, (grille,)),
            Part("Fridge | doors", STAINLESS, doors, bevel=True),
            Part("Fridge | freezer drawer", STAINLESS, (box((fronts[0], y0, TOE), (fronts[1], y1, FREEZER_TOP - REVEAL)),), bevel=True),
            Part("Fridge | handles", STAINLESS, handles))


def oven_and_microwave():
    y0, y1 = OPENING_Y[0] + REVEAL, OPENING_Y[1] - REVEAL
    frame = (BODY_FRONT - FRAME_DEPTH, BODY_FRONT)
    oven_z, micro_z = (OPENING_Z[0] + REVEAL, OVEN_TOP - REVEAL), (OVEN_TOP + REVEAL, OPENING_Z[1] - REVEAL)
    glass_y = (y0 + 0.008, y1 - 0.008)
    door_face, micro_face = frame[0] - 0.020, frame[0] - 0.014
    controls_end = y0 + MICRO_CONTROLS              # the microwave's door starts 10 mm past its controls
    return (Part("Wall oven", STAINLESS, (box((frame[0], y0, oven_z[0]), (frame[1], y1, oven_z[1])),), bevel=True),
            Part("Wall oven | door", BLACK_GLASS, (box((door_face, glass_y[0], oven_z[0] + 0.010), (frame[0], glass_y[1], 1.000)),), bevel=True),
            Part("Wall oven | control panel", BLACK_GLASS,
                 (box((frame[0] - 0.008, glass_y[0], 1.012), (frame[0], glass_y[1], oven_z[1] - 0.010)),), bevel=True),
            Part("Wall oven | handle", STAINLESS, handle_x(door_face, 0.045, (y0 + 0.07, y1 - 0.07), 0.965)),
            Part("Built-in microwave", STAINLESS, (box((frame[0], y0, micro_z[0]), (frame[1], y1, micro_z[1])),), bevel=True),
            Part("Built-in microwave | door", BLACK_GLASS,
                 (box((micro_face, controls_end + 0.010, micro_z[0] + 0.028), (frame[0], y1 - 0.010, micro_z[1] - 0.028)),), bevel=True),
            Part("Built-in microwave | controls", BLACK_GLASS,
                 (box((frame[0] - 0.006, y0 + 0.010, micro_z[0] + 0.028), (frame[0], controls_end, micro_z[1] - 0.028)),), bevel=True),
            Part("Built-in microwave | handle", STAINLESS, handle_x(micro_face, 0.040, controls_end + 0.030, (micro_z[0] + 0.07, micro_z[1] - 0.07))))


def cooktop():
    old_low, old_high = BEFORE["Kitchen cooktop v2"]
    middle = (old_low[1] + old_high[1]) / 2
    glass = box((COOKTOP_X[0], middle - COOKTOP_DEPTH / 2, ISLAND_TOP), (COOKTOP_X[1], middle + COOKTOP_DEPTH / 2, ISLAND_TOP + GLASS))
    top = ISLAND_TOP + GLASS
    zones = tuple(Part(name, CHROME, ring("z", (x, y), d / 2 - ZONE_LINE, d / 2, (top, top + ZONE_HEIGHT), 40))
                  for name, (x, y, d) in ZONES.items())
    return (Part("Kitchen cooktop v2", BLACK_GLASS, (glass,), bevel=True), *zones)


def laundry_unit(name):
    window, cx = UNITS[name]
    front = UNIT_BACK + UNIT_DEPTH
    top = UF_TOP + UNIT_HEIGHT
    inner, outer, depth = RING
    return (Part(name, ENAMEL, (box((cx - UNIT_WIDTH / 2, UNIT_BACK, UF_TOP), (cx + UNIT_WIDTH / 2, front, top)),)),
            Part(f"{name} | door ring", CHROME, ring("y", (cx, DOOR_Z), inner, outer, (front, front + depth))),
            Part(window, BLACK_GLASS, (disc("y", (cx, DOOR_Z), WINDOW_RADIUS, (front, front + WINDOW_DEPTH)),)),
            Part(f"{name} | control panel", BLACK_GLASS,
                 (box((cx - UNIT_WIDTH / 2 + 0.010, front, top - 0.115), (cx + UNIT_WIDTH / 2 - 0.010, front + 0.006, top - 0.012)),)),
            Part(f"{name} | knob", CHROME, (disc("y", (cx + 0.24, top - 0.0635), 0.032, (front + 0.006, front + 0.034), 32),)))


def parts():
    """Every appliance part, in build order."""
    return (*refrigerator(), *oven_and_microwave(), *cooktop(), *laundry_unit("Washing machine"), *laundry_unit("Dryer"))
