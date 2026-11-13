"""S12 interior detail: the geometry of plan S12 step 2, owner approval 2026-11-12 (D037; findings F-42...F-48).

Pure Python, no Blender: build_v3.py turns these boxes and footprints into meshes, and test_interior_detail.py checks
them in CI. Model metres: +x left to right on A-1, +y front (carport) to rear, +z up. Coordinates are the v3 model's
wall faces (export records, 0.1 mm), checked against A-1, A-5 and A-6 in the S12 survey
(docs/sessions/2026-11-12-claude-s12-survey.md).

- F-29 continued: the 3" tile base in every room A-6 lists that S11 did not do (room_detail.band_footprints draws it),
  a stepped one on the stair, none in the storage closet (A-6: polished concrete, no base).
- F-42: each shower's glass is a 2'-6" fixed panel where A-1 and A-5 draw it, leaving the entry open.
- A-6: ceramic tile on the shower walls to 8'-0" (the ceiling), and, as A-5 elevations 5 and 9 draw (the owner's
  choice), on the wall behind the WC (and the bidet); a generic shower head on an arm 2'-0" below the ceiling, a valve
  and a linear drain where A-5 hatches it.
- A-5 elevations 5, 9 and 12: wall-hung vanities with drawers; F-44 adds the half bath's (2'-3 1/2" wide).
- F-45: the laundry sink as A-5 draws it, a 1'-7 1/4" x 1'-9 5/8" tub on legs, its rim 2'-10" up (elevation 11), and
  brackets under the wire shelf (A-6 closet shelves detail 5).
- F-48: a wire shelf with a hanger rod at 6'-0" (A-6 closet details 3-6) along A-1's dashed outlines in the closets,
  fixed to the walls; shelves in the linen closet (count and heights provisional).
- F-46: the storage closet's left wall reaches the ceiling in front of the stair and the stair above it.
- F-47: the storage closet's and the carport's floors become their own pieces (polished concrete, A-6).
"""
from dataclasses import dataclass

import room_detail

INCH, FOOT = 0.0254, 0.3048
TOL = 1e-4
GF_FLOOR = 0.00762          # top of the ground floor finish
UF_FLOOR = 2.59842          # top of the upper floor finish
UF_CEILING = 5.0292         # underside of the roof slab
UF_SLAB_TOP = 2.5908        # the upper floor level (8'-6"), from which the drawings' heights run
GF_CEILING = 2.4384         # underside of the upper floor slab
BASE_HEIGHT, BASE_PROUD = room_detail.TILE_BASE_HEIGHT, room_detail.TILE_BASE_PROUD
TILE_SKIN = 0.010           # wall tile and its bed, on the plaster face
WINDOW_SILL_E = 4.4196      # top of the master bath's and the shared bath's window sill walls (6'-0" up)

# --- Tile base (F-29 continued): name -> (floor top, polylines), each polyline (points, closed) with the room on the
# left of each segment, as room_detail.TILE_BASE. Each line stops at a door, a tiled wall or the stair.
TILE_BASE = {
    "Tile base | half bath": (GF_FLOOR, (
        (((3.4036, 7.6200), (2.0300, 7.6200), (2.0300, 6.2484), (3.4036, 6.2484), (3.4036, 6.9342)), False),)),
    "Tile base | ground-floor hall": (GF_FLOOR, (       # the passage inside door 3 (D033 left it for S12)
        (((3.5560, 6.9342), (3.5560, 6.2484)), False),
        (((4.5192, 6.2484), (4.5192, 7.5448), (4.4704, 7.5448), (4.4704, 7.6464)), False),)),
    "Tile base | upstairs hall": (UF_FLOOR, (
        (((3.4036, 10.1600), (3.5560, 10.1600), (3.5560, 4.7752), (3.6576, 4.7752)), False),
        (((4.4704, 4.7752), (4.4704, 6.5268)), False),       # to the stair head
        (((4.4704, 8.6450), (4.4704, 8.7620)), False),       # the bathroom stair wall's end, clear of the rail's last baluster
        (((4.4704, 9.5748), (4.4704, 10.9992)), False),      # between the bathroom's and the laundry's doors
        (((4.4704, 11.9136), (4.3688, 11.9136)), False),     # the laundry wall's end by bedroom 1's door
        (((3.5560, 11.9136), (3.4036, 11.9136)), False),)),  # the central partition's end
    "Tile base | bedroom 1": (UF_FLOOR, (
        (((4.3688, 12.0152), (4.3688, 12.6248), (4.4704, 12.6248)), False),
        (((7.5184, 12.5954), (7.5184, 15.6728), (3.5560, 15.6728), (3.5560, 12.0152)), False),)),
    "Tile base | bedroom 2": (UF_FLOOR, (
        (((3.4036, 12.0152), (3.4036, 15.6728), (0.1524, 15.6728), (0.1524, 12.0152), (1.0668, 12.0152)), False),
        (((1.8796, 12.0152), (2.5908, 12.0152)), False),)),
    "Tile base | bedroom 3": (UF_FLOOR, (
        (((2.5908, 10.0584), (0.1524, 10.0584), (0.1524, 6.0960), (1.2700, 6.0960), (1.2700, 6.5532), (2.5908, 6.5532)), False),
        (((3.4036, 6.5532), (3.4036, 10.0584)), False),)),
    "Tile base | master bedroom": (UF_FLOOR, (
        (((3.1496, 3.8100), (3.1496, 0.7620), (7.5184, 0.7620), (7.5184, 4.6978), (5.3848, 4.6978)), False),
        (((4.5720, 4.6228), (4.4704, 4.6228)), False),
        (((3.6576, 4.6228), (3.1496, 4.6228)), False),)),
    "Tile base | walk-in closets": (UF_FLOOR, (
        (((1.0668, 11.9136), (0.1524, 11.9136), (0.1524, 10.1600), (1.8796, 10.1600), (1.8796, 11.9136)), False),  # bedroom 2's
        (((2.5908, 6.4516), (1.4224, 6.4516), (1.4224, 4.7752), (3.4036, 4.7752), (3.4036, 6.4516)), False),      # bedroom 3's
        (((5.3848, 4.8502), (7.5184, 4.8502), (7.5184, 6.3744), (4.5720, 6.3744), (4.5720, 4.8502)), False),)),   # master
    "Tile base | closets": (UF_FLOOR, (
        (((4.4704, 12.5527), (4.4704, 12.0152), (7.5184, 12.0152), (7.5184, 12.5527)), False),  # closet 19, bedroom 1
        (((2.5187, 11.9136), (1.9812, 11.9136), (1.9812, 10.1600), (2.5187, 10.1600)), False),)),  # linen closet 20
    "Tile base | laundry": (UF_FLOOR, (
        (((4.5720, 10.9992), (4.5720, 10.3876), (7.5184, 10.3876), (7.5184, 11.9136), (4.5720, 11.9136)), False),)),
    "Tile base | shared bath": (UF_FLOOR, (   # around the toilet partition and under the vanity; the shower and the wall
        (((5.8928, 10.2760), (5.8928, 9.5748), (5.7912, 9.5748), (5.7912, 10.2860), (4.5720, 10.2860), (4.5720, 9.5748)), False),
        (((4.5720, 8.7620), (6.7032, 8.7620)), False),)),   # behind the WC are tiled; stops at the shower pad
    "Tile base | master bath": (UF_FLOOR, (    # the WC room's partition and wall, and the vanity area; the shower and the
        (((3.0480, 1.2192), (3.0480, 2.8956)), False),       # wall behind the bidet and WC are tiled. F-43: door 7 now
        (((2.3622, 2.8956), (1.4224 + TILE_SKIN, 2.8956)), False),   # reaches the partition, after a 3'-1" WC wall
        (((3.0480, 2.9972), (3.0480, 3.8100)), False),
        (((3.0480, 4.6228), (1.4224, 4.6228), (1.4224, 2.9972), (2.3622, 2.9972)), False),)),
}


def tile_base_footprints(polylines):
    """All the mitred band footprints of one tile-base object."""
    return [f for points, closed in polylines for f in room_detail.band_footprints(points, closed, BASE_PROUD)]


# --- Stepped tile base on the stair (A-6 lists the stair). Each run lies along x on a wall face at y `face`, its
# proud side toward `sign` (+1: +y), and covers only `limits` along x, where that wall stands. `steps` are the treads'
# (x low, x high, top). Each tread gets a 3" strip on its top; at each riser a 3"-wide strip climbs the riser's face on
# the lower step, from its strip to the higher step's, so the base reads as a continuous stepped band.
@dataclass(frozen=True)
class StairRun:
    treads: tuple       # tread object names, in order along x
    face: float
    sign: int
    limits: tuple


STAIR_RUNS = (
    StairRun(tuple(f"Stair lower flight tread {n}" for n in range(1, 8)), 8.6360, -1, (4.4704, 6.4262)),  # kitchen wall
    StairRun(tuple(f"Stair lower flight tread {n}" for n in range(1, 8)), 7.6464, 1, (4.4704, 6.4262)),   # guard wall
    StairRun(tuple(f"Stair upper flight tread {n}" for n in range(8, 15)), 7.5448, -1, (4.4704, 6.4262)),  # guard wall
    StairRun(("Stair turn landing",) + tuple(f"Stair upper flight tread {n}" for n in range(8, 12)), 6.5532, 1,
             (5.5352, 7.5184 - BASE_PROUD)),   # the carport's back wall beside the landing and the second flight's foot
)
# The landing's other two walls at its one height: a mitred band, as the rooms have. Its south wall is in the last
# run above, which stops where this band starts.
STAIR_LANDING = (((7.5184, 6.5532), (7.5184, 8.6360), (6.4262, 8.6360)), False)


def stepped_base(steps, face, sign, limits):
    """Boxes (low, high) of a stepped base along x on the wall face y = `face`. `steps` holds (x low, x high, top) for
    each tread; a piece outside `limits` (where the wall stands) is dropped, and a tread strip is clipped to them."""
    y = (face, face + sign * BASE_PROUD)
    y0, y1 = min(y), max(y)
    lo, hi = limits
    ordered = sorted(steps)
    boxes = []
    for x0, x1, top in ordered:
        a, b = max(x0, lo), min(x1, hi)
        if b - a > TOL:
            boxes.append(((a, y0, top), (b, y1, top + BASE_HEIGHT)))
    for (ax0, ax1, atop), (bx0, bx1, btop) in zip(ordered, ordered[1:]):
        if abs(ax1 - bx0) > TOL:
            raise ValueError(f"treads at x {ax0:.4f}-{ax1:.4f} and {bx0:.4f}-{bx1:.4f} do not meet")
        if abs(atop - btop) < TOL:
            continue
        # The riser rises at x = ax1; its strip stands on the lower step, against the riser.
        piece = (ax1 - BASE_HEIGHT, ax1) if atop < btop else (ax1, ax1 + BASE_HEIGHT)
        low_top, high_top = sorted((atop, btop))
        if lo - TOL <= piece[0] and piece[1] <= hi + TOL:
            boxes.append(((piece[0], y0, low_top + BASE_HEIGHT), (piece[1], y1, high_top + BASE_HEIGHT)))
    return boxes


# --- Showers (F-42, A-6, A-5): the glass panels, the wall tile, heads, valves and drains.
PANEL = 2 * FOOT + 6 * INCH
SCREENS = {  # name: (low, high) of the 2'-6" fixed panel, as A-1's vectors draw it (y 1.205-1.219 m; x 6.756-6.769 m)
    "Master shower screen": ((1.4224, 1.2107, UF_SLAB_TOP), (1.4224 + PANEL, 1.2277, 4.4196)),
    "Shared shower screen": ((6.7479, 10.2860 - PANEL, UF_SLAB_TOP), (6.7649, 10.2860, 4.4196)),
}
Z_TILE, Z_TOP = UF_FLOOR, UF_CEILING
WALL_TILE = {
    # The shared bath: the rear wall from the toilet partition to the right wall (elevation 9), the shower's front wall
    # and its right wall, cut for window F (sill wall to 6'-0", y 9.2212-9.8308 m).
    "Shared shower wall tile": (
        ((5.8928, 10.2860 - TILE_SKIN, Z_TILE), (7.5184, 10.2860, Z_TOP)),
        ((6.7649, 8.7620, Z_TILE), (7.5184 - TILE_SKIN, 8.7620 + TILE_SKIN, Z_TOP)),
        ((7.5184 - TILE_SKIN, 8.7620, Z_TILE), (7.5184, 9.2212, Z_TOP)),
        ((7.5184 - TILE_SKIN, 9.2212, Z_TILE), (7.5184, 9.8308, WINDOW_SILL_E)),
        ((7.5184 - TILE_SKIN, 9.8308, Z_TILE), (7.5184, 10.2860 - TILE_SKIN, Z_TOP)),
    ),
    # The master bath: the shower's three walls, and the exterior wall behind the bidet and WC up to the WC wall
    # (elevation 5), cut for window E (sill wall to 6'-0", y 1.6256-2.8448 m).
    "Master shower wall tile": (
        ((1.4224, 0.4572, Z_TILE), (3.0480, 0.4572 + TILE_SKIN, Z_TOP)),
        ((1.4224, 0.4572 + TILE_SKIN, Z_TILE), (1.4224 + TILE_SKIN, 1.6256, Z_TOP)),
        ((1.4224, 1.6256, Z_TILE), (1.4224 + TILE_SKIN, 2.8448, WINDOW_SILL_E)),
        ((1.4224, 2.8448, Z_TILE), (1.4224 + TILE_SKIN, 2.8956, Z_TOP)),
        ((3.0480 - TILE_SKIN, 0.4572 + TILE_SKIN, Z_TILE), (3.0480, 1.2192, Z_TOP)),
    ),
}
HEAD_SIZE, HEAD_THICK, ARM, ARM_REACH = 0.20, 0.015, 0.02, 0.30
HEAD_BOTTOM = UF_CEILING - 2 * FOOT          # A-5: the head 2'-0" below the ceiling
VALVE_PLATE, VALVE_THICK, VALVE_CENTRE = 0.16, 0.012, UF_FLOOR + 4 * FOOT
DRAIN_WIDTH, DRAIN_THICK, SHOWER_FLOOR_TOP = 0.06, 0.0015, 2.6213


@dataclass(frozen=True)
class Shower:
    """A shower's wet wall: its tiled face along `axis` ("x": a face at x = `face`, the shower toward +x), the head's
    and valve's position along it, and the drain's run along that wall."""
    name: str
    axis: str
    face: float
    sign: int
    along: float
    drain: tuple


SHOWERS = (
    # Master: on the exterior wall at the shower's middle, 1'-3" from its front wall (A-5 plan and elevation 5).
    Shower("Master", "x", 1.4224 + TILE_SKIN, 1, 0.4572 + 15 * INCH, (0.4572 + TILE_SKIN, 1.1684)),
    # Shared: on the rear (laundry) wall, 1'-3" from the right wall (A-5 plan and elevations 8, 9).
    Shower("Shared", "y", 10.2860 - TILE_SKIN, -1, 7.5184 - 15 * INCH, (6.7649, 7.5184 - TILE_SKIN)),
)


def _wall_box(shower, out, along, z):
    """A box from the wet wall's face `out` (near, far) metres into the shower, `along` the wall and `z` up."""
    n = sorted((shower.face + shower.sign * out[0], shower.face + shower.sign * out[1]))
    if shower.axis == "x":
        return (n[0], along[0], z[0]), (n[1], along[1], z[1])
    return (along[0], n[0], z[0]), (along[1], n[1], z[1])


def shower_fittings(shower):
    """{object name: boxes} for one shower's head (an arm and a plate), valve (a trim plate and a lever) and drain."""
    c = shower.along
    head_at = ARM_REACH - HEAD_SIZE / 2
    head = [_wall_box(shower, (0, ARM_REACH), (c - ARM / 2, c + ARM / 2), (HEAD_BOTTOM + HEAD_THICK, HEAD_BOTTOM + HEAD_THICK + ARM)),
            _wall_box(shower, (head_at - HEAD_SIZE / 2, head_at + HEAD_SIZE / 2), (c - HEAD_SIZE / 2, c + HEAD_SIZE / 2),
                      (HEAD_BOTTOM, HEAD_BOTTOM + HEAD_THICK))]
    valve = [_wall_box(shower, (0, VALVE_THICK), (c - VALVE_PLATE / 2, c + VALVE_PLATE / 2),
                       (VALVE_CENTRE - VALVE_PLATE / 2, VALVE_CENTRE + VALVE_PLATE / 2)),
             _wall_box(shower, (VALVE_THICK, VALVE_THICK + 0.02), (c - 0.005, c + 0.095), (VALVE_CENTRE - 0.005, VALVE_CENTRE + 0.005))]
    drain = [_wall_box(shower, (0, DRAIN_WIDTH), shower.drain, (SHOWER_FLOOR_TOP, SHOWER_FLOOR_TOP + DRAIN_THICK))]
    return {f"{shower.name} shower head": head, f"{shower.name} shower valve": valve, f"{shower.name} shower drain": drain}


# --- Vanities (A-5 elevations 5, 9, 12): wall-hung, drawer fronts with pulls, no toe kick. Each keeps its plan bounds
# and top; only its bottom rises off the floor (scaled from the elevations).
@dataclass(frozen=True)
class Vanity:
    spec: room_detail.Cabinet
    low: tuple
    high: tuple


def _two_rows(run, bottom, top, share):
    """A stack of two drawers in `run`, the lower `share` of the height deep."""
    return room_detail.drawers(run, (bottom, bottom + share * (top - bottom), top))


SHARED_LOW, SHARED_HIGH = (4.5720, 9.6765, UF_FLOOR + 9 * INCH), (5.7912, 10.2861, 3.3376)
PRIMARY_LOW, PRIMARY_HIGH = (1.4224, 2.9972, UF_FLOOR + 11 * INCH), (1.9808, 4.6228, 3.3376)
POWDER_WIDTH, POWDER_DEPTH = 2 * FOOT + 3.5 * INCH, 1 * FOOT + 9 * INCH
POWDER_TOP, POWDER_STONE = 2 * FOOT + 6 * INCH, 0.0152
POWDER_LOW = (3.4036 - POWDER_WIDTH, 6.2484, GF_FLOOR + 10.75 * INCH)
POWDER_HIGH = (3.4036, 6.2484 + POWDER_DEPTH, POWDER_TOP - POWDER_STONE)
VANITIES = (
    Vanity(room_detail.Cabinet("UF shared vanity v2 | cabinet", "-y", None, False, (
        *_two_rows((4.5720, 5.1816), SHARED_LOW[2], SHARED_HIGH[2], 0.62),
        *_two_rows((5.1816, 5.7912), SHARED_LOW[2], SHARED_HIGH[2], 0.62))), SHARED_LOW, SHARED_HIGH),
    Vanity(room_detail.Cabinet("Primary vanity v2 | cabinet", "+x", None, False, (
        *_two_rows((2.9972, 3.8100), PRIMARY_LOW[2], PRIMARY_HIGH[2], 0.60),
        *_two_rows((3.8100, 4.6228), PRIMARY_LOW[2], PRIMARY_HIGH[2], 0.60))), PRIMARY_LOW, PRIMARY_HIGH),
    Vanity(room_detail.Cabinet("GF powder vanity", "+y", None, False, (
        *_two_rows((POWDER_LOW[0], POWDER_HIGH[0]), POWDER_LOW[2], POWDER_HIGH[2], 0.55),)), POWDER_LOW, POWDER_HIGH),
)
POWDER_STONE_TOP = ((POWDER_LOW[0], POWDER_LOW[1], POWDER_HIGH[2]), (POWDER_HIGH[0], POWDER_HIGH[1], POWDER_TOP))
POWDER_BASIN_LIFT = POWDER_TOP - 0.6035      # the basin now sits on the vanity, as the other two do (elevation 12)
POWDER_TRAP = "GF powder lavatory v2 | waste trap"   # v2's exposed trap would be buried in the vanity: removed


# --- Laundry tub (F-45; A-5 laundry plan and elevation 11): a basin with a back ledge for the tap, on four legs.
TUB_X = (4.9530 - 0.2445, 4.9530 + 0.2445)    # 1'-7 1/4", centred 1'-3" from the corridor wall (B-08)
TUB_Y = (10.3876, 10.3876 + 0.5490)           # 1'-9 5/8" from the partition
TUB_BOTTOM, TUB_TOP = UF_FLOOR + 0.5203, UF_FLOOR + 0.8636   # legs 1'-8 1/2", rim 2'-10"
TUB_WALL, TUB_FLOOR, TUB_LEDGE, LEG = 0.025, 0.030, 0.080, 0.020
OLD_TUB_TOP = 3.3528                          # the v2 rim the tap stands on


def laundry_tub():
    """(basin boxes, leg boxes)."""
    (x0, x1), (y0, y1), z0, z1 = TUB_X, TUB_Y, TUB_BOTTOM, TUB_TOP
    inner = z0 + TUB_FLOOR
    basin = [((x0, y0, z0), (x1, y1, inner)),
             ((x0, y1 - TUB_WALL, inner), (x1, y1, z1)),
             ((x0, y0, inner), (x1, y0 + TUB_LEDGE, z1)),
             ((x0, y0 + TUB_LEDGE, inner), (x0 + TUB_WALL, y1 - TUB_WALL, z1)),
             ((x1 - TUB_WALL, y0 + TUB_LEDGE, inner), (x1, y1 - TUB_WALL, z1))]
    legs = [((x, y, UF_FLOOR), (x + LEG, y + LEG, z0))
            for x in (x0 + 0.005, x1 - 0.005 - LEG) for y in (y0 + 0.005, y1 - 0.005 - LEG)]
    return basin, legs


# Brackets under the laundry's wire shelf (A-6 closet shelves detail 5; elevation 11 draws four): an arm under the
# shelf and a leg down the wall.
SHELF_Y, SHELF_BOTTOM = (10.3876, 10.6930), 4.1148
BRACKETS_X = (4.872, 5.653, 6.437, 7.218)


def shelf_brackets():
    y0, y1 = SHELF_Y
    boxes = []
    for x in BRACKETS_X:
        boxes += [((x - 0.006, y0, SHELF_BOTTOM - 0.02), (x + 0.006, y1 - 0.025, SHELF_BOTTOM)),
                  ((x - 0.006, y0, SHELF_BOTTOM - 0.20), (x + 0.006, y0 + 0.015, SHELF_BOTTOM - 0.02))]
    return boxes


# --- Closets (F-48): a wire shelf at 6'-0" with a hanger rod under its front (A-6 closet details 3-6), 12" deep, along
# A-1's dashed outlines and fixed to the walls; the linen closet's shelves. v2's floating oak shelves go.
SHELF_DEPTH, SHELF_THICK, SHELF_TOP = 1 * FOOT, 0.020, UF_FLOOR + 6 * FOOT
ROD, ROD_FROM_WALL, ROD_DROP = 0.020, 10 * INCH, 0.0     # the rod hangs on the shelf's underside, as shelf-and-rod wire shelving does
OLD_SHELVES = ("Wardrobe shelf",) + tuple(f"Wardrobe shelf.{n:03d}" for n in range(1, 12))


@dataclass(frozen=True)
class Run:
    """A shelf run on a wall: `axis` "x" for a wall face at x = `face` (the closet toward `sign`), else at y = `face`;
    `along` is its extent along the wall; `rod` its rod's extent (None: as the shelf)."""
    axis: str
    face: float
    sign: int
    along: tuple
    rod: tuple | None = None


CLOSETS = {
    "bedroom 1 closet": (Run("y", 12.0152, 1, (4.4704, 7.5184)),),
    "bedroom 2 walk-in closet": (Run("x", 0.1524, 1, (10.1600, 11.9136), (10.1600 + SHELF_DEPTH, 11.9136)),
                                 Run("y", 10.1600, 1, (0.1524 + SHELF_DEPTH, 1.8796))),
    "bedroom 3 walk-in closet": (Run("x", 1.4224, 1, (4.7752, 6.4516), (4.7752 + SHELF_DEPTH, 6.4516)),
                                 Run("y", 4.7752, 1, (1.4224 + SHELF_DEPTH, 3.4036))),
    "master walk-in closet": (Run("y", 6.3744, -1, (4.5720, 7.5184), (4.5720, 7.5184 - SHELF_DEPTH)),
                              Run("x", 7.5184, -1, (4.8502, 6.3744 - SHELF_DEPTH))),
}
LINEN = ((1.9812, 10.1600), (2.4632, 11.9136))     # A-1's dashed line at x 2.463 m
LINEN_TOPS = tuple(UF_FLOOR + h * FOOT for h in (1.5, 3.0, 4.5, 6.0))   # provisional: not drawn


def _run_box(run, out, along, z):
    n = sorted((run.face + run.sign * out[0], run.face + run.sign * out[1]))
    if run.axis == "x":
        return (n[0], along[0], z[0]), (n[1], along[1], z[1])
    return (along[0], n[0], z[0]), (along[1], n[1], z[1])


def closet_parts(runs):
    """(shelf boxes, rod boxes) for one closet."""
    shelves, rods = [], []
    rod_z = (SHELF_TOP - SHELF_THICK - ROD_DROP - ROD, SHELF_TOP - SHELF_THICK - ROD_DROP)
    for run in runs:
        shelves.append(_run_box(run, (0, SHELF_DEPTH), run.along, (SHELF_TOP - SHELF_THICK, SHELF_TOP)))
        rods.append(_run_box(run, (ROD_FROM_WALL - ROD / 2, ROD_FROM_WALL + ROD / 2), run.rod or run.along, rod_z))
    return shelves, rods


def linen_shelves():
    (x0, y0), (x1, y1) = LINEN
    return [((x0, y0, top - SHELF_THICK), (x1, y1, top)) for top in LINEN_TOPS]


# --- F-46: the storage closet's left wall (x 4.5192-4.6208 m) up to the ceiling in front of the stair, and up to the
# second flight's tread 14 under it. v2's wall stops at 2.0726 m along its whole length.
CLOSET_WALL_X, CLOSET_WALL_TOP = (4.5192, 4.6208), 2.0726


def closet_wall_fill(tread_14_bottom):
    x0, x1 = CLOSET_WALL_X
    return [((x0, 6.0960, CLOSET_WALL_TOP), (4.5212, 6.2484, GF_CEILING)),    # its 2 mm skin over the carport pier
            ((x0, 6.2484, CLOSET_WALL_TOP), (x1, 6.5532, GF_CEILING)),        # in front of the stair
            ((x0, 6.5532, CLOSET_WALL_TOP), (x1, 7.5448, tread_14_bottom))]   # the slit under tread 14


# --- F-47: the storage closet's and the carport's floors as their own pieces (A-6: polished concrete, no base); the
# house's tile floor keeps the rest of its L-shaped outline, under the same name.
GF_FINISH = (((0.0, 5.9436), (1.2700, 15.9776)), ((1.2700, 0.0), (7.6708, 15.9776)))
CARPORT_FLOOR = (((1.2700, 0.0), (7.6708, 6.0960)),
                 ((4.6208, 6.0960), (5.5352, 6.4772)),      # the alcove at door 4, to its leaf's line
                 ((5.5352, 6.0960), (7.6708, 6.4010)))      # in front of the closet's wall
CLOSET_FLOOR = (((4.6208, 6.5532), (6.7808, 7.5448)),
                ((4.6208, 6.4772), (5.5352, 6.5532)))       # door 4's threshold, inside its leaf


def subtract(rects, holes):
    """The x-y rectangles of `rects` minus `holes`, as rectangles (merged into rows); none overlap."""
    xs = sorted({v for r in rects + holes for v in (r[0][0], r[1][0])})
    ys = sorted({v for r in rects + holes for v in (r[0][1], r[1][1])})

    def inside(r, x, y):
        return r[0][0] - TOL <= x <= r[1][0] + TOL and r[0][1] - TOL <= y <= r[1][1] + TOL

    rows = []
    for y0, y1 in zip(ys, ys[1:]):
        ym, run = (y0 + y1) / 2, None
        for x0, x1 in zip(xs, xs[1:]):
            xm = (x0 + x1) / 2
            filled = any(inside(r, xm, ym) for r in rects) and not any(inside(h, xm, ym) for h in holes)
            if filled and run and abs(run[1] - x0) < TOL:
                run = (run[0], x1)
            else:
                if run:
                    rows.append(((run[0], y0), (run[1], y1)))
                run = (x0, x1) if filled else None
        if run:
            rows.append(((run[0], y0), (run[1], y1)))
    merged = []   # stack rows of equal x extent
    for (x0, y0), (x1, y1) in sorted(rows, key=lambda r: (r[0][0], r[1][0], r[0][1])):
        last = merged[-1] if merged else None
        if last and abs(last[0][0] - x0) < TOL and abs(last[1][0] - x1) < TOL and abs(last[1][1] - y0) < TOL:
            merged[-1] = (last[0], (x1, y1))
        else:
            merged.append(((x0, y0), (x1, y1)))
    return merged


def area(rects):
    return sum((r[1][0] - r[0][0]) * (r[1][1] - r[0][1]) for r in rects)


# --- F-43: the master bath's undrawn 4" wall and S06a's jamb return go; door 7 moves 4" to the partition, after a
# 3'-1" WC wall (5'-4" less A-6's 2'-3" rough opening; A-1 and A-5 draw 3'-2 1/2" and 2'-1 1/2", RFI-017).
MASTER_WC_REMOVED = ("Master WC privacy wall | wall", "Master WC privacy wall | wall.001", "Master bathroom WC wall | jamb return")
MASTER_PARTITION = 3.0480

# --- F-49 (D038): v2's front-facade frame ran through the master bath. Its lower fascia is five boxes: keep the three on
# the bedroom's facade, drop the 1'-1" ledge across the shower's floor (x 1.4224-3.1496 m) and a zero-width box at
# x 1.27 m; its left return, a 4" x 10" column in the shower's corner, goes. Both are hidden from outside, behind the
# bath's front wall, which projects 1'-0" (A-1, UF-31). The frame's facade design stays S13's.
FRAME_FASCIA = "White frame lower fascia"
FRAME_FASCIA_BOUNDS = ((1.2700, 0.5029, 2.5908), (7.5184, 0.7620, 2.9261))
FRAME_FASCIA_KEEP = (((3.1496, 0.5029, 2.5908), (4.9784, 0.6096, 2.9261)),   # in front of window A's sill wall
                     ((3.1496, 0.6096, 2.9210), (4.9784, 0.7620, 2.9261)),   # its cap on that sill wall
                     ((4.9784, 0.5029, 2.5908), (7.5184, 0.6096, 2.9261)))   # in front of the bedroom's front wall
FRAME_RETURN = "White frame left return"
BATH_PARTITION_OUTER = 3.1496

# The upper slab's stair opening (v3 mesh): its four edge faces take the plaster (D026, A-6).
STAIR_WELL = ((4.4704, 6.5268), (7.5184, 8.6096))
