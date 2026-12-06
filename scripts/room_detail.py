"""S11 reference-room detail: the geometry of plan S11 step 2 (the Blender half of plan task 1), owner approval 2026-11-06 (D026).

Pure Python, no Blender: build_v3.py turns these boxes and footprints into meshes, and test_room_detail.py checks them
in CI. Model metres: +x left to right on A-1, +y front (carport) to rear, +z up.

- F-27 island: the drawn 5'-2" x 3'-4" outline (the v2 cabinet's bounds) becomes the stone top; the cabinet under it is
  5'-0" x 2'-0", 1" in from the aisle edge and both ends, so the top overhangs 1'-3" on the family-room side for stools.
  Scaled from A-5's plan and elevations 3 and 4, which write no dimension for it: `provisional`.
- F-29 tile base: 3" of the floor tile, 12 mm proud of the plaster, along the walls of the living, dining and family
  rooms and the kitchen return (A-6). The other rooms A-6 lists follow in S12.
- D026 kitchen joinery (A-5 elevations 1-3): doors and drawers with 3 mm reveals, a 4" toe kick set back 3", bar
  handles and pulls. Each cabinet keeps its bounds, so the K checks still measure the drawn outline. Positions along
  each run are scaled from the elevations (3/8" = 1'-0"); see the S11 session record.
- D026 backsplash (A-5 elevation 1): a 4" stone band on the worktop, then 1'-8" of linear tile up to the wall cabinets.
- D027 (F-30): the sink base's body is cut away under the two sink bowls, which went down through its top.
- S16 (D051): the tall cabinet's middle panel, where A-5 elevation 2 draws the microwave and convection oven (N.I.C.),
  is left open; appliance_detail.py's oven and microwave fill it.
"""
from dataclasses import dataclass
import math

INCH, FOOT = 0.0254, 0.3048
TOL = 1e-4
SNAP = 0.001                          # v2 cabinets sit up to 0.4 mm off the drawn values: fronts are clamped to the real bounds
FRONT = 0.019                         # door and drawer thickness (3/4")
GAP = 0.003                           # reveal between fronts and at the ends of a run
KICK_HEIGHT, KICK_SETBACK = 4 * INCH, 3 * INCH
EASE = 0.002                          # bevel on rebuilt cabinets; v2's 0.3" bevel would open each 3 mm reveal to 18 mm
BASE_TOP = 0.86868                    # top of the base cabinets, under the 1.8" stone that tops out at 3'-0" (v2)
WALL_LOW, WALL_TOP = 1.524, 2.286     # wall cabinets: bottom 5'-0", 2'-6" high (A-5 elevations 1, 2)
BAND = 4 * INCH                       # backsplash stone band (elevation 1)
BACKSPLASH_HEIGHT = 2 * FOOT          # the 4" band and 1'-8" of tile
TILE_BASE_HEIGHT, TILE_BASE_PROUD = 3 * INCH, 0.012
ISLAND_INSET, ISLAND_DEPTH = 1 * INCH, 2 * FOOT
ISLAND_DOOR = 0.368                   # the island's two end doors; the drawer stack between them (elevation 3)
# Handles: a bar on two posts. Bar or pull length, bar section, post section, reach from the front, bar centre from a
# door's edge, bar end from a door's top or bottom, post from a bar end; pulls from a front's top or bottom.
BAR, SECTION, POST, REACH, EDGE, END, POST_INSET = 0.128, 0.010, 0.008, 0.032, 0.035, 0.030, 0.012
PULL_FROM_TOP, PULL_FROM_BOTTOM = 0.045, 0.035
LONG_PULL_MAX, LONG_PULL_SHARE = 0.60, 0.65   # the lift-up doors' pulls (elevation 1)
DEEP_DRAWER = 0.20                    # a drawer this tall or taller has its pull near the top, a shallower one mid-height
AXIS = {"x": 0, "y": 1}
SINK_CLEARANCE = 0.01                 # D027: the sink base's body is cut back this far around and below its bowls
SINK_BOWLS = {"Kitchen sink base": ("Kitchen sink v2 | bowl 1", "Kitchen sink v2 | bowl 2")}


@dataclass(frozen=True)
class Front:
    """A door or drawer front, before the reveals: `run` along the cabinet's run, `z` up. `handle` is
    ("bar", "low" | "high", "top" | "bottom"): a vertical bar by the run's low or high edge, at the top or bottom;
    ("pull", "top" | "middle" | "bottom"): a short horizontal pull, centred; ("long", "bottom"): a long pull; or ()."""
    run: tuple
    z: tuple
    handle: tuple = ()


@dataclass(frozen=True)
class Cabinet:
    """`facing` is the side the fronts face ("+y", "-y", "+x", "-x"). `run` is the fronted stretch along the cabinet; the
    rest is blind (behind a cabinet across the corner) and is filled flush. None: the whole cabinet is fronted.
    `openings` are (run, z) stretches of the front left open for built-in appliances: no front, the body behind."""
    name: str
    facing: str
    run: tuple | None
    kick: bool
    fronts: tuple
    openings: tuple = ()


def drawers(run, cuts):
    """A drawer stack between z cuts, bottom up."""
    return tuple(Front(run, (low, high), ("pull", "top" if high - low >= DEEP_DRAWER else "middle"))
                 for low, high in zip(cuts, cuts[1:]))


K, B, WALL = KICK_HEIGHT, BASE_TOP, (WALL_LOW, WALL_TOP)
CABINETS = (
    # Elevation 1, base: four drawers by the return wall, two doors centred on the sink bowls, two doors to the corner.
    # The stretch behind the right base (x 6.882-7.518) is blind.
    Cabinet("Kitchen sink base", "+y", (4.570, 6.882), True, (
        *drawers((4.570, 5.284), (K, 0.355, 0.529, 0.697, B)),
        Front((5.284, 5.733), (K, B), ("bar", "high", "top")),
        Front((5.733, 6.182), (K, B), ("bar", "low", "top")),
        Front((6.182, 6.526), (K, B), ("bar", "low", "top")),
        Front((6.526, 6.882), (K, B), ("bar", "high", "top")),
    )),
    # Elevation 2: the right base's door has a pull along its top.
    Cabinet("Kitchen right base", "-x", None, True, (Front((9.422, 9.906), (K, B), ("pull", "top")),)),
    # Elevation 2, tall cabinet: a drawer, the convection oven with the microwave above it (N.I.C.: a plain panel until
    # S16; now an opening that appliance_detail.py's staging models fill, D051), two doors.
    Cabinet("Kitchen tall cabinet | appliance housing", "-x", None, True, (
        Front((9.906, 10.668), (K, 0.442), ("pull", "top")),
        Front((9.906, 10.287), (1.626, WALL_TOP), ("pull", "bottom")),
        Front((10.287, 10.668), (1.626, WALL_TOP), ("pull", "bottom")),
    ), openings=(((9.906, 10.668), (0.442, 1.626)),)),
    Cabinet("Kitchen wall cabinet | over refrigerator", "-x", None, False, (
        Front((10.668, 11.633), (1.829, WALL_TOP), ("pull", "bottom")),)),
    Cabinet("Kitchen wall cabinets | right wall", "-x", None, False, (
        Front((9.093, 9.4995), WALL, ("pull", "bottom")),
        Front((9.4995, 9.906), WALL, ("pull", "bottom")),
    )),
    # Elevation 1, wall: door pairs either side of two lift-up doors over the sink. The last door, to the corner, is not
    # drawn (the elevation is cut at the right base's front); the stretch behind the right-wall cabinets is blind.
    Cabinet("Kitchen wall cabinets | sink wall", "+y", (4.570, 7.213), False, (
        Front((4.570, 4.918), WALL, ("bar", "high", "bottom")),
        Front((4.918, 5.266), WALL, ("bar", "low", "bottom")),
        Front((5.266, 6.197), (WALL_LOW, 1.905), ("long", "bottom")),
        Front((5.266, 6.197), (1.905, WALL_TOP), ("long", "bottom")),
        Front((6.197, 6.5395), WALL, ("bar", "high", "bottom")),
        Front((6.5395, 6.882), WALL, ("bar", "low", "bottom")),
        Front((6.882, 7.213), WALL, ("bar", "low", "bottom")),
    )),
)

# Tile base: wall-face corners in order, the room on the left of each segment (so a free-standing stub is walked
# clockwise), and whether the line closes on itself. Each line stops at a door jamb, a cabinet or the refrigerator.
TILE_BASE = {
    "Tile base | living and dining, left side": (((0.152, 15.041), (0.152, 6.041)), False),  # rear door 2 to front door 1
    "Tile base | living, front and powder room": (   # door 1's jamb, around the entrance wall's end and the powder room
        ((1.268, 6.041), (1.268, 6.096), (1.420, 6.096), (1.420, 6.248), (1.878, 6.248), (1.878, 7.722), (3.556, 7.722),
         (3.556, 7.620)), False),                       # to door 7's opening in its right wall (F-31)
    "Tile base | living, wall stub by the kitchen": (((3.404, 8.636), (3.404, 9.550), (3.556, 9.550), (3.556, 8.636)), True),
    "Tile base | kitchen return": (((4.468, 8.636), (4.468, 9.422), (4.570, 9.422)), False),  # stops at the sink base
    "Tile base | family room and dining divider": (   # the refrigerator's end, the right and rear walls, around the stub to door 2
        ((7.518, 11.633), (7.518, 14.986), (3.556, 14.986), (3.556, 13.987), (3.404, 13.987), (3.404, 15.041)), False),
}


def box(normal_axis, n, u, z):
    """World corners (low, high) of a box from ranges across the front (n), along the run (u) and up (z)."""
    (n0, n1), (u0, u1), (z0, z1) = sorted(n), sorted(u), sorted(z)
    if normal_axis == "y":
        return (u0, n0, z0), (u1, n1, z1)
    return (n0, u0, z0), (n1, u1, z1)


def check_fronts(spec, run, low_z, high_z):
    """Fronts and openings lie inside the fronted run and the cabinet's height, and no two overlap."""
    fronts = spec.fronts + tuple(Front(*opening) for opening in spec.openings)
    for front in fronts:
        inside = run[0] - SNAP <= front.run[0] < front.run[1] <= run[1] + SNAP and low_z - SNAP <= front.z[0] < front.z[1] <= high_z + SNAP
        if not inside:
            raise ValueError(f"{spec.name}: front {front.run} x {front.z} is outside {run} x {(low_z, high_z)}")
    for i, a in enumerate(fronts):
        for b in fronts[i + 1:]:
            if min(a.run[1], b.run[1]) - max(a.run[0], b.run[0]) > TOL and min(a.z[1], b.z[1]) - max(a.z[0], b.z[0]) > TOL:
                raise ValueError(f"{spec.name}: fronts {a.run} x {a.z} and {b.run} x {b.z} overlap")


def handle_boxes(normal_axis, sign, plane, u, z, handle):
    """Boxes of one handle: a bar REACH proud of the front plane, on two posts."""
    if not handle:
        return []
    bar_n, post_n = (plane + sign * (REACH - SECTION), plane + sign * REACH), (plane, plane + sign * (REACH - SECTION))
    kind = handle[0]
    if kind == "bar":
        _, edge, end = handle
        centre = u[0] + EDGE if edge == "low" else u[1] - EDGE
        bottom = z[1] - END - BAR if end == "top" else z[0] + END
        span = (bottom, bottom + BAR)
        bar = box(normal_axis, bar_n, (centre - SECTION / 2, centre + SECTION / 2), span)
        posts = [box(normal_axis, post_n, (centre - POST / 2, centre + POST / 2), (p - POST / 2, p + POST / 2))
                 for p in (span[0] + POST_INSET, span[1] - POST_INSET)]
    elif kind in ("pull", "long"):
        length = BAR if kind == "pull" else min(LONG_PULL_MAX, LONG_PULL_SHARE * (u[1] - u[0]))
        height = {"top": z[1] - PULL_FROM_TOP, "middle": (z[0] + z[1]) / 2, "bottom": z[0] + PULL_FROM_BOTTOM}[handle[1]]
        middle = (u[0] + u[1]) / 2
        span = (middle - length / 2, middle + length / 2)
        bar = box(normal_axis, bar_n, span, (height - SECTION / 2, height + SECTION / 2))
        posts = [box(normal_axis, post_n, (p - POST / 2, p + POST / 2), (height - POST / 2, height + POST / 2))
                 for p in (span[0] + POST_INSET, span[1] - POST_INSET)]
    else:
        raise ValueError(f"unknown handle {handle}")
    return [bar, *posts]


def sink_cutout(bowls):
    """D027: the box (low, high) cut from a sink base's body: the bowls' combined bounds, SINK_CLEARANCE wider on every
    side, below and above. `bowls` holds each bowl's world (low, high)."""
    if not bowls:
        raise ValueError("a sink cut-out needs at least one bowl")
    low = tuple(min(b[0][i] for b in bowls) - SINK_CLEARANCE for i in range(3))
    high = tuple(max(b[1][i] for b in bowls) + SINK_CLEARANCE for i in range(3))
    return low, high


def body_boxes(normal_axis, n, u, z, cut):
    """The body box (ranges across the front, along the run, up) with the cut box (world low, high) taken out: the parts
    either side of it along the run, the strips behind and in front of it, and what is left under it. The cut must lie
    inside the body across and along it and reach up through the body's top, as a sink's does; otherwise ValueError."""
    (n0, n1), (u0, u1), (z0, z1) = sorted(n), sorted(u), sorted(z)
    a = AXIS[normal_axis]
    (cn0, cn1), (cu0, cu1), cz0 = (cut[0][a], cut[1][a]), (cut[0][1 - a], cut[1][1 - a]), cut[0][2]
    for what, fits in (("across the body", n0 + TOL < cn0 < cn1 < n1 - TOL), ("along the run", u0 + TOL < cu0 < cu1 < u1 - TOL),
                       ("in height (it must start above the body's bottom and reach through its top)", z0 + TOL < cz0 < z1 <= cut[1][2])):
        if not fits:
            raise ValueError(f"the cut-out {cut} does not fit the body {what}")
    parts = (((n0, n1), (u0, cu0), (z0, z1)), ((n0, n1), (cu1, u1), (z0, z1)),
             ((n0, cn0), (cu0, cu1), (z0, z1)), ((cn1, n1), (cu0, cu1), (z0, z1)), ((cn0, cn1), (cu0, cu1), (z0, cz0)))
    return [box(normal_axis, *part) for part in parts]


def cabinet_boxes(spec, low, high, cutout=None):
    """(carcass boxes, handle boxes) for a cabinet whose bounds are `low`, `high`. The carcass keeps those bounds: a body
    behind the fronts, the fronts flush with the old front plane, a toe kick set back, and blind stretches filled flush.
    `cutout` (world low, high), from sink_cutout(), is taken out of the body (D027)."""
    normal_axis, sign = spec.facing[1], 1.0 if spec.facing[0] == "+" else -1.0
    a = AXIS[normal_axis]
    plane, back = (high[a], low[a]) if sign > 0 else (low[a], high[a])
    u_low, u_high = low[1 - a], high[1 - a]
    run = (max(spec.run[0], u_low), min(spec.run[1], u_high)) if spec.run else (u_low, u_high)
    if not u_low - SNAP <= run[0] < run[1] <= u_high + SNAP:
        raise ValueError(f"{spec.name}: run {run} is outside the cabinet ({u_low:.4f}, {u_high:.4f})")
    body_low = KICK_HEIGHT if spec.kick else low[2]
    check_fronts(spec, run, body_low, high[2])
    behind = plane - sign * FRONT
    body = ((back, behind), (u_low, u_high), (body_low, high[2]))
    boxes = body_boxes(normal_axis, *body, cutout) if cutout else [box(normal_axis, *body)]
    boxes += [box(normal_axis, (behind, plane), part, (body_low, high[2]))
              for part in ((u_low, run[0]), (run[1], u_high)) if part[1] - part[0] > TOL]
    if spec.kick:
        kick = plane - sign * KICK_SETBACK
        boxes.append(box(normal_axis, (back, kick), (u_low, u_high), (low[2], KICK_HEIGHT)))
        # Under a blind stretch the kick comes forward to the front plane, but only from KICK_SETBACK past the run,
        # where the kick of the cabinet across the corner runs.
        boxes += [box(normal_axis, (kick, plane), part, (low[2], KICK_HEIGHT))
                  for part in ((u_low, run[0] - KICK_SETBACK), (run[1] + KICK_SETBACK, u_high)) if part[1] - part[0] > TOL]
    handles = []
    for front in spec.fronts:  # clamped to the fronted run and the body's height, then the reveals taken off
        u = (max(front.run[0], run[0]) + GAP / 2, min(front.run[1], run[1]) - GAP / 2)
        z = (max(front.z[0], body_low) + GAP / 2, min(front.z[1], high[2]) - GAP / 2)
        boxes.append(box(normal_axis, (behind, plane), u, z))
        handles += handle_boxes(normal_axis, sign, plane, u, z, front.handle)
    return boxes, handles


def island(outline_low, outline_high):
    """F-27: ((top low, top high) in x-y, (cabinet low, cabinet high), Cabinet) from the v2 island, whose bounds are the
    drawn 5'-2" x 3'-4" outline. The aisle is on the -y side: elevation 3 looks at it from the sink run."""
    (lx, ly, lz), (hx, hy, hz) = outline_low, outline_high
    if abs(hx - lx - (5 * FOOT + 2 * INCH)) > 0.002 or abs(hy - ly - (3 * FOOT + 4 * INCH)) > 0.002:
        raise ValueError(f"the island outline is {hx - lx:.4f} x {hy - ly:.4f} m, not 5'-2\" x 3'-4\"")
    cabinet = ((lx + ISLAND_INSET, ly + ISLAND_INSET, lz), (hx - ISLAND_INSET, ly + ISLAND_INSET + ISLAND_DEPTH, hz))
    x0, x1 = cabinet[0][0], cabinet[1][0]
    spec = Cabinet("Kitchen island", "-y", None, True, (
        Front((x0, x0 + ISLAND_DOOR), (K, B), ("bar", "high", "top")),
        *drawers((x0 + ISLAND_DOOR, x1 - ISLAND_DOOR), (K, 0.430, 0.731, B)),
        Front((x1 - ISLAND_DOOR, x1), (K, B), ("bar", "low", "top")),
    ))
    return ((lx, ly), (hx, hy)), cabinet, spec


def backsplash_parts(low, high):
    """(band, tile) boxes from a v3 backsplash panel: the 4" stone band on the worktop, the tile above it. Both keep the
    panel's thickness, so the receptacles placed on its face stay flush."""
    if abs(high[2] - low[2] - BACKSPLASH_HEIGHT) > 0.002:
        raise ValueError(f"the backsplash is {high[2] - low[2]:.4f} m high, not 2'-0\"")
    split = low[2] + BAND
    return (tuple(low), (high[0], high[1], split)), ((low[0], low[1], split), tuple(high))


def band_footprints(points, closed, proud):
    """One x-y quadrilateral per wall segment, from the wall face to `proud` in front of it, mitred at each corner.
    Segments are axis-aligned, corners square, and the room is on the left of each segment."""
    count = len(points) if closed else len(points) - 1
    if count < 1:
        raise ValueError("a band needs at least one segment")
    normals = []
    for i in range(count):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % len(points)]
        length = math.hypot(x1 - x0, y1 - y0)
        if length < TOL or min(abs(x1 - x0), abs(y1 - y0)) > TOL:
            raise ValueError(f"segment {points[i]} -> {points[(i + 1) % len(points)]} is empty or not axis-aligned")
        normals.append((-(y1 - y0) / length, (x1 - x0) / length))
    offsets = []
    for i, (x, y) in enumerate(points):
        before = normals[i - 1] if closed or i > 0 else None
        after = normals[i] if closed or i < count else None
        if before and after:
            dot = before[0] * after[0] + before[1] * after[1]
            if abs(dot) < TOL:
                direction = (before[0] + after[0], before[1] + after[1])  # square corner: mitre
            elif dot > 1 - TOL:
                direction = before                                         # straight on
            else:
                raise ValueError(f"the band turns back on itself at {points[i]}")
        else:
            direction = before or after
        offsets.append((x + proud * direction[0], y + proud * direction[1]))
    return [(points[i], points[(i + 1) % len(points)], offsets[(i + 1) % len(points)], offsets[i]) for i in range(count)]
