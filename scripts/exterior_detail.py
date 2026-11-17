"""S13 exterior detail: the geometry of plan S13 step 2, owner approval 2026-11-17 (D040; findings F-50...F-58).

Pure Python, no Blender: build_v3.py reads the current boxes from the model, asks these functions for the new ones and
turns them into meshes; test_exterior_detail.py checks them in CI. Model metres: +x left to right on A-1, +y front
(carport) to rear, +z up. Coordinates are the v3 model's (0.1 mm), read in the S13 survey
(docs/sessions/2026-11-17-claude-s13-survey.md) and checked against A-3's vectors.

- F-50: the frame around window A. A-3's right corner option draws its top band as a box 2'-6" deep from the front
  plane (the slab edges, y -0.1524) to the 19'-6" volume's face, 16'-6"-18'-0"; its front elevation draws a 1'-8" left
  member from the bottom band to the top band, flush with the bath's left side (A-3 vectors 436.16-466.16 pt).
- F-51: A-3's 1'-0" deep exposed-concrete face at the right front, 9'-6"-16'-6", in front of the 19'-6" volume. The
  model's 6" right side wall (`UF right side | wall.005`) already runs there from y 0, so that stretch of it becomes its
  own piece with the concrete on its outer face; A-1 does not draw it, so nothing stands proud of the facade.
- F-52: the slabs' outward edges in plaster (build_v3.py paints the faces; nothing here).
- F-53: window and door frames at A-6 detail 1's written sightlines (head 3 13/16", sill and jambs 3 5/8", 5 5/16"
  where a sash meets a fixed light or another sash), profiles 3 3/4" deep set 1" in from the wall's outer face
  (scaled from details 1 and 2, not to scale), 1/4" glass; a sloped exterior sill in the 1" reveal and a 1/2" drip
  at the head (detail 2). Doors 1-3 take the same frame, no sill.
- F-54: window D's two equal sashes (A-6 elevation, A-3) with a 2 1/2" meeting rail (detail 2, scaled).
- F-55: door 1's pull bar, 3'-0" long from 2'-6" to 5'-6" above the floor (A-3 and A-6 vectors agree).
- F-57: a 3" leader outlet 2" above each of the 8 splash blocks (A-2 detail A).
- F-58: two splash blocks (A2-003, A2-008) float above the ground; they go down to it.
- F-59: surfaces that lay on top of each other on the facades (they flicker in Unreal): the tiled 19'-6" volume ran
  through the right wall, the roof slab and the parapet, and behind it into the master bedroom's front wall; its right
  return ran through the parapet; the floor finishes' edges lay on the walls' outer faces. Nothing moves; on the right
  side, the 6 5/8" strip where tile and plaster lay together below the parapet now shows the wall's plaster.
"""
from dataclasses import dataclass

INCH, FOOT = 0.0254, 0.3048
TOL = 1e-4

# --- F-50, F-51: the front frame (v3 coordinates)
FRONT = -0.1524             # the front plane: the slabs' edges, the carport fascia, the frame's face (A-3)
VOLUME_FACE = 0.59436       # the 19'-6" volume's face (`Tall front facade`, y min)
BATH_FACE = 0.3048          # the master bath's front wall (UF-31: 1'-0" in front of the bedroom's)
FRAME_X = (1.2700, 4.9784)  # the bath's left side to the 19'-6" volume (A-1: 1'-6" + 4'-8" + 6'-0")
FRAME_LEFT_WIDTH = 20 * INCH          # A-3 front elevation: 436.16-466.16 pt, 1'-8"
ROOF_SLAB = (5.0292, 5.1562)          # underside and top of the roof slab (16'-6", 16'-11")
FRAME_TOP = 18 * FOOT                 # T.O.P.-2
FASCIA_TOP = 2.8448                   # the carport fascia (S-2's upturned edge, 9'-4", F-21; A-3's 9'-6" is RFI-003)
UF_SLAB_TOP = 2.5908
RIGHT_FACE = 7.6708
RIGHT_WALL = "UF right side | wall.005"                 # the frame's right side and the master bedroom's right wall
RIGHT_WALL_BOUNDS = ((7.5184, 0.0, UF_SLAB_TOP), (RIGHT_FACE, 3.936, ROOF_SLAB[0]))
PANEL_DEPTH = 1 * FOOT                # A-3 right corner option: 434.84-452.84 pt
PANEL_BOTTOM = 9.5 * FOOT             # 825.4 pt: the bottom band's top on A-3


def frame_top_band():
    """The new box of `White frame upper fascia`: on the roof slab, from the front plane to the volume's face."""
    return ((FRAME_X[0], FRONT, ROOF_SLAB[1]), (FRAME_X[1], VOLUME_FACE, FRAME_TOP))


def frame_left_member():
    """Two boxes: above the carport fascia in the fascia's 6", and from the slab behind it to the bath's front wall."""
    x0, x1 = FRAME_X[0], FRAME_X[0] + FRAME_LEFT_WIDTH
    return [((x0, FRONT, FASCIA_TOP), (x1, 0.0, ROOF_SLAB[0])),
            ((x0, 0.0, UF_SLAB_TOP), (x1, BATH_FACE, ROOF_SLAB[0]))]


def concrete_panel():
    """F-51: (the right wall's remaining boxes, the exposed-concrete panel). The panel is the wall's stretch in front of
    the volume's face, 1'-0" deep, 9'-6" up to the roof slab; the wall keeps the rest, below the panel included."""
    (x0, y0, z0), (x1, y1, z1) = RIGHT_WALL_BOUNDS
    p0 = VOLUME_FACE - PANEL_DEPTH
    wall = [((x0, y0, z0), (x1, p0, z1)), ((x0, p0, z0), (x1, VOLUME_FACE, PANEL_BOTTOM)), ((x0, VOLUME_FACE, z0), (x1, y1, z1))]
    return wall, ((x0, p0, PANEL_BOTTOM), (x1, VOLUME_FACE, z1))


# --- F-53, F-54, F-55: windows and glass doors
@dataclass(frozen=True)
class Profile:
    head: float = 3.8125 * INCH       # A-6 detail 1, written
    sill: float = 3.625 * INCH        # written
    jamb: float = 3.625 * INCH        # as the sill (not written for jambs)
    mullion: float = 5.3125 * INCH    # written: where two sashes, or a sash and a fixed light, meet
    meeting: float = 2.5 * INCH       # single hung: detail 2, scaled
    depth: float = 3.75 * INCH        # details 1 and 2, scaled (3 5/8"-3 7/8")
    reveal: float = 1 * INCH          # from the wall's outer face to the frame, scaled
    glass: float = 0.25 * INCH
    wall: float = 6 * INCH            # exterior block walls (A-1 legend)
    sill_rise: float = 0.5 * INCH     # the exterior sill's slope across the reveal
    drip: float = 0.5 * INCH


PROFILE = Profile()
V2_FRAME_DEPTH = 0.0428               # v2's frames: 4.3 cm deep, centred in the wall


@dataclass(frozen=True)
class Assembly:
    normal: str                       # the wall's normal axis, "x" or "y"
    outward: int                      # -1 or +1 along it
    door: bool = False
    single_hung: bool = False
    mullion_above_divider: bool = False
    head_limit: float | None = None   # a slab's underside below the frame's top: the head shows from there down


ASSEMBLIES = {
    "GF D paired side window": Assembly("x", -1, single_hung=True),
    "GF D rear window": Assembly("y", +1, single_hung=True),
    "Window F | powder room": Assembly("y", -1),             # in the carport's back wall, seen from the carport
    "Door 1 | main entrance": Assembly("y", -1, door=True),
    "Door 2 | rear four-panel glazing": Assembly("y", +1, door=True),
    "Door 3 | carport entrance": Assembly("y", -1, door=True),
    # A and B: A-3 puts their heads 1" and 2" above the roof slab's underside (EL-10, DRAW-003): the frames keep
    # their drawn tops, hidden in the slab, and the visible head rail and drip hang below the slab.
    "UF A master front glazing": Assembly("y", -1, mullion_above_divider=True, head_limit=5.0292),  # one fixed light below
    "UF B entry bay glazing": Assembly("y", -1, head_limit=5.0292),
    "UF C master side window": Assembly("x", +1),
    "UF D left window": Assembly("x", -1, single_hung=True),
    "UF D paired rear window": Assembly("y", +1, single_hung=True),
    "UF D right window": Assembly("x", +1, single_hung=True),
    "UF E bathroom high window": Assembly("x", -1),
    "UF F service window": Assembly("x", +1),
    "UF G stair fixed light": Assembly("x", +1),
}
FRAME_KINDS = ("jamb", "rail", "mullion", "fixed-light divider")
PULL_BAR = "Door 1 | main entrance | handle"
GF_FLOOR = 0.00762                    # top of the ground floor finish
PULL_Z = (GF_FLOOR + 30 * INCH, GF_FLOOR + 66 * INCH)   # 2'-6" to 5'-6" above the floor
PULL_WIDTH, PULL_CLEAR, PULL_REACH = 1.25 * INCH, 1.25 * INCH, 0.038


def kind(name):
    """'jamb', 'rail', 'mullion', 'fixed-light divider', 'glass' or 'handle' from a part's name."""
    last = name.split(" | ")[-1]
    return last.split(".")[0]


def local(normal, box):
    """((u0, u1), (n0, n1), (z0, z1)): u along the wall, n across it."""
    (a, b) = box
    if normal == "x":
        return (a[1], b[1]), (a[0], b[0]), (a[2], b[2])
    return (a[0], b[0]), (a[1], b[1]), (a[2], b[2])


def world(normal, u, n, z):
    if normal == "x":
        return ((n[0], u[0], z[0]), (n[1], u[1], z[1]))
    return ((u[0], n[0], z[0]), (u[1], n[1], z[1]))


def touch(a, b, gap=2e-3):
    return all(a[0][i] <= b[1][i] + gap and b[0][i] <= a[1][i] + gap for i in range(3))


def openings(parts):
    """Group part names into openings: parts whose boxes touch belong together (rails span each opening)."""
    names, groups = sorted(parts), []
    for name in names:
        joined = [g for g in groups if any(touch(parts[name], parts[other]) for other in g)]
        merged = [name] + [n for g in joined for n in g]
        groups = [g for g in groups if g not in joined] + [sorted(merged)]
    return sorted(groups, key=lambda g: min(local("x", parts[n])[0][0] + local("y", parts[n])[0][0] for n in g))


def span(boxes, normal):
    us, ns, zs = zip(*(local(normal, b) for b in boxes))
    return ((min(u[0] for u in us), max(u[1] for u in us)), (min(n[0] for n in ns), max(n[1] for n in ns)),
            (min(z[0] for z in zs), max(z[1] for z in zs)))


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def layout(assembly, parts, profile=PROFILE):
    """New boxes for one assembly's parts (name -> world box); handles are moved, not rebuilt.

    Returns {"parts": name -> [boxes], "meeting rail": [boxes], "exterior sill": [wedges], "head drip": [boxes],
    "moves": handle name -> (dx, dy, dz)}. A wedge is six world points: the triangle at u0, then at u1."""
    p, nrm = profile, assembly.normal
    out = {"parts": {}, "meeting rail": [], "exterior sill": [], "head drip": [], "moves": {}}
    for group in openings(parts):
        frame = [n for n in group if kind(n) in FRAME_KINDS]
        glass = [n for n in group if kind(n) == "glass"]
        handles = [n for n in group if kind(n) == "handle"]
        if not frame or not glass:
            raise ValueError(f"an opening without frame or glass: {group}")
        (u0, u1), (n0, n1), (z0, z1) = span([parts[n] for n in frame], nrm)
        if abs((n1 - n0) - V2_FRAME_DEPTH) > 2e-3:
            raise ValueError(f"{group[0]}: frame {n1 - n0:.4f} m deep, not v2's {V2_FRAME_DEPTH} m")
        centre = (n0 + n1) / 2
        outer = centre + assembly.outward * p.wall / 2            # the wall's outer face
        a, b = outer - assembly.outward * p.reveal, outer - assembly.outward * (p.reveal + p.depth)
        band = (min(a, b), max(a, b))
        glass_n = ((band[0] + band[1]) / 2 - p.glass / 2, (band[0] + band[1]) / 2 + p.glass / 2)
        top = min(z1, assembly.head_limit) if assembly.head_limit is not None else z1   # the head's visible underside
        clear_u, clear_z = (u0 + p.jamb, u1 - p.jamb), (z0 + p.sill, top - p.head)
        verticals, horizontals = [], []          # (low, high, z range) and (low, high)
        for name in sorted(frame):
            (pu0, pu1), _, (pz0, pz1) = local(nrm, parts[name])
            k = kind(name)
            if k == "jamb":
                left = (pu0 + pu1) / 2 < (u0 + u1) / 2
                u = (u0, u0 + p.jamb) if left else (u1 - p.jamb, u1)
                z = (z0, z1)
            elif k == "mullion":
                c = (pu0 + pu1) / 2
                u, z = (c - p.mullion / 2, c + p.mullion / 2), clear_z
                verticals.append((u[0], u[1], z))
            elif k == "rail":
                bottom = (pz0 + pz1) / 2 < (z0 + z1) / 2
                u, z = clear_u, ((z0, z0 + p.sill) if bottom else (top - p.head, z1))
            else:                                # fixed-light divider
                c = (pz0 + pz1) / 2
                u, z = clear_u, (c - p.mullion / 2, c + p.mullion / 2)
                horizontals.append(z)
            out["parts"][name] = [world(nrm, u, band, z)]
        if assembly.mullion_above_divider:
            if len(horizontals) != 1:
                raise ValueError(f"{group[0]}: expected one fixed-light divider")
            divider_top = horizontals[0][1]
            verticals = [(lo, hi, (divider_top, z[1])) for lo, hi, z in verticals]
            for name in frame:
                if kind(name) == "mullion":
                    (mu, _, _) = local(nrm, out["parts"][name][0])
                    out["parts"][name] = [world(nrm, mu, band, (divider_top, clear_z[1]))]
        columns = cuts(clear_u, [(lo, hi) for lo, hi, _ in verticals])
        if assembly.single_hung:
            if horizontals:
                raise ValueError(f"{group[0]}: a single-hung window with a divider")
            mid = (clear_z[0] + clear_z[1]) / 2
            rail = (mid - p.meeting / 2, mid + p.meeting / 2)
            horizontals.append(rail)
            out["meeting rail"] += [world(nrm, c, band, rail) for c in columns]
        cells = []
        for row in cuts(clear_z, horizontals):
            middle = (row[0] + row[1]) / 2
            dividers = [(lo, hi) for lo, hi, z in verticals if z[0] <= middle <= z[1]]
            cells += [(c, row) for c in cuts(clear_u, dividers)]
        old = {n: local(nrm, parts[n]) for n in glass}
        for n in glass:
            out["parts"][n] = []
        order = sorted(glass)
        for cu, cz in cells:   # the pane goes to the old glass it overlaps most; a tie to the first by name
            best = max(order, key=lambda n: (round(overlap(cu, old[n][0]) * overlap(cz, old[n][2]), 6), -order.index(n)))
            out["parts"][best].append(world(nrm, cu, glass_n, cz))
        empty = [n for n in glass if not out["parts"][n]]
        if empty:
            raise ValueError(f"glass with no pane: {empty}")
        old_glass_centre = sum((v[1][0] + v[1][1]) / 2 for v in old.values()) / len(old)
        for name in handles:
            out["moves"][name] = handle_move(nrm, parts, frame, out["parts"], name,
                                             (glass_n[0] + glass_n[1]) / 2 - old_glass_centre)
        if not assembly.door:
            out["exterior sill"].append(sill_wedge(nrm, (u0, u1), outer, a, z0, p))
            drip_n = (outer, outer - assembly.outward * p.drip)
            out["head drip"].append(world(nrm, (u0, u1), (min(drip_n), max(drip_n)), (top - p.drip, top)))
    return out


def cuts(extent, dividers):
    """The pieces of `extent` left between `dividers` (each (low, high)), in order."""
    pieces, start = [], extent[0]
    for low, high in sorted(dividers):
        if low - start > TOL:
            pieces.append((start, low))
        start = max(start, high)
    if extent[1] - start > TOL:
        pieces.append((start, extent[1]))
    return pieces


def handle_move(normal, parts, frame, new, name, glass_shift):
    """A handle keeps its distance from the frame member beside it and moves with the glass across the wall."""
    (hu0, hu1), _, _ = local(normal, parts[name])
    hc = (hu0 + hu1) / 2
    members = [n for n in frame if kind(n) in ("jamb", "mullion")]
    nearest = min(members, key=lambda n: min(abs(hc - local(normal, parts[n])[0][0]), abs(hc - local(normal, parts[n])[0][1])))
    (ou0, ou1), _, _ = local(normal, parts[nearest])
    (nu0, nu1), _, _ = local(normal, new[nearest][0])
    du = (nu0 - ou0) if hc < (ou0 + ou1) / 2 else (nu1 - ou1)
    return (glass_shift, du, 0.0) if normal == "x" else (du, glass_shift, 0.0)


def sill_wedge(normal, u, outer, frame_face, z0, p):
    """The exterior sill: a wedge in the reveal, 1/2" high at the frame's outer face, falling to the wall's face."""
    triangle = [(frame_face, z0), (frame_face, z0 + p.sill_rise), (outer, z0)]

    def point(uu, nn, zz):
        return (nn, uu, zz) if normal == "x" else (uu, nn, zz)
    return [point(u[0], n, z) for n, z in triangle] + [point(u[1], n, z) for n, z in triangle]


def pull_bar(normal, door_box, latch_jamb_new, glass_centre, profile=PROFILE):
    """F-55: door 1's pull, a 1 1/4" bar 3'-0" long, 1 1/4" clear of the latch jamb, through the glass."""
    (u0, u1), _, _ = local(normal, door_box)
    (ju0, ju1), _, _ = local(normal, latch_jamb_new)
    latch_high = (ju0 + ju1) / 2 > (u0 + u1) / 2
    edge = ju0 - PULL_CLEAR if latch_high else ju1 + PULL_CLEAR
    u = (edge - PULL_WIDTH, edge) if latch_high else (edge, edge + PULL_WIDTH)
    return world(normal, u, (glass_centre - PULL_REACH, glass_centre + PULL_REACH), PULL_Z)


# --- F-57, F-58: leader outlets over the splash blocks; two blocks down to the ground
GRADE = -0.2032                       # the illustrative ground's top (-0'-8", A-3)
WALKWAY_TOP = -0.17374                # `Entrance walkway | indicative extension`
OUTLET_SIZE, OUTLET_REACH, OUTLET_GAP = 3 * INCH, 4 * INCH, 2 * INCH
# splash block -> (wall's normal axis, its outer face, outward)
OUTLET_WALLS = {
    "A2-001": ("x", 0.0, -1), "A2-003": ("x", 0.0, -1), "A2-005": ("x", 0.0, -1),
    "A2-002": ("x", RIGHT_FACE, +1), "A2-004": ("x", RIGHT_FACE, +1), "A2-006": ("x", RIGHT_FACE, +1),
    "A2-007": ("x", RIGHT_FACE, +1),
    "A2-008": ("x", 1.26797, -1),     # the carport's left front pier, under drain A2-017
}
FLOATING_BLOCKS = {"A2-003": GRADE, "A2-008": WALKWAY_TOP}     # block -> the surface it should sit on
PIER_FACE = 1.26797


def outlet(block_box, wall):
    """A 3" leader outlet from the wall's face, 4" out, its underside 2" above the splash block's top."""
    normal, face, outward = wall
    (u0, u1), _, (bz0, bz1) = local(normal, block_box)
    c = (u0 + u1) / 2
    n = (face, face + outward * OUTLET_REACH)
    return world(normal, (c - OUTLET_SIZE / 2, c + OUTLET_SIZE / 2), (min(n), max(n)),
                 (bz1 + OUTLET_GAP, bz1 + OUTLET_GAP + OUTLET_SIZE))

# --- F-59: overlapping surfaces on the facades
TALL_FACADE = "Tall front facade | top 19 ft 6 in"
TALL_FACADE_BOUNDS = ((FRAME_X[1], VOLUME_FACE, 3.048), (RIGHT_FACE, 0.762, 5.9436))
BEDROOM_FACE = 0.6096                 # `UF bedroom front | wall`, y min
PARAPET_TOP = 5.3594                  # T.O.P. 17'-7"
RETURN = "Facade return right"
FINISH_INSET = 0.001                  # a floor finish's outer edge 1 mm inside the wall's face


def tall_facade():
    """The tiled volume's boxes: a skin in front of the bedroom wall below the roof slab, the full depth above the slab, and
    its right end only above the parapet (the right wall, the slab's edge and the parapet face the right side below)."""
    (x0, y0, z0), (x1, y1, z1) = TALL_FACADE_BOUNDS
    inner = RIGHT_WALL_BOUNDS[0][0]
    return [((x0, y0, z0), (inner, BEDROOM_FACE, ROOF_SLAB[0])), ((x0, y0, ROOF_SLAB[1]), (inner, y1, z1)),
            ((inner, y0, PARAPET_TOP), (x1, y1, z1))]
