"""S16 furnishing (D050 step 4): the bedrooms', baths' and laundry's pieces built by script, sized to the approved
brief (evidence/v3/s16-step2/layout-proposal.json: w across the front, d front to back, h). Pure Python.

Frame and origin as in staging_pieces.py: +X across, the front at -Y, origin on the floor (or the support) under the
piece's middle. A wall piece (towel hooks, the hand towel's ring) has its back on the wall at local y = 0 and its
origin at the bottom of that back. Cases keep their handles inside the brief's depth.
"""
from staging_parts import COTTON, FABRIC, JUTE, METAL, OAK, SCREEN, Part, Prism, circle, legs

HANDLE_DEPTH, FRONT_DEPTH = 0.015, 0.02    # a case's handles and drawer fronts stand this far in front of its body
DRAWER_GAP = 0.004


def bed(w, d, mattress_w):
    """A bed on a pale oak platform with a panel headboard (1.0 m) at the back; a white mattress and pillows and a
    linen duvet turned back below the pillows. w x d is the whole bed, headboard included."""
    headboard = 0.06
    foot, head = -d / 2, d / 2 - headboard
    parts = [Part("headboard", OAK, (-w / 2, head, 0.0), (w / 2, d / 2, 1.0), 0.008),
             Part("platform", OAK, (-w / 2, foot, 0.12), (w / 2, head, 0.30), 0.006)]
    parts += legs(OAK, (-w / 2 + 0.06, w / 2 - 0.06), (foot + 0.06, head - 0.06), (0.0, 0.12), 0.06, 0.003)
    m = mattress_w / 2
    parts += [Part("mattress", COTTON, (-m, foot + 0.04, 0.30), (m, head - 0.02, 0.56), 0.04),
              Part("duvet", FABRIC, (-m - 0.03, foot + 0.015, 0.40), (m + 0.03, head - 0.58, 0.60), 0.04)]
    pillow_w = (mattress_w - 0.10) / 2 - 0.01
    for i, x0 in enumerate((-m + 0.05, 0.01)):
        parts.append(Part(f"pillow {i + 1}", COTTON, (x0, head - 0.52, 0.54), (x0 + pillow_w, head - 0.04, 0.68), 0.06))
    return tuple(parts)


def case(w, d, h, columns, rows, leg_h):
    """A pale oak case of drawers on short legs: a body, drawer fronts in columns x rows with small gaps, and a black
    metal bar handle near the top of each front."""
    front = -d / 2
    parts = [Part("body", OAK, (-w / 2, front + HANDLE_DEPTH + FRONT_DEPTH, leg_h), (w / 2, d / 2, h), 0.004)]
    parts += legs(OAK, (-w / 2 + 0.04, w / 2 - 0.04), (front + 0.07, d / 2 - 0.04), (0.0, leg_h), 0.045, 0.003)
    x0, x1, z0, z1 = -w / 2 + 0.02, w / 2 - 0.02, leg_h + 0.02, h - 0.02
    cell_w, cell_h = (x1 - x0) / columns, (z1 - z0) / rows
    y_front = (front + HANDLE_DEPTH, front + HANDLE_DEPTH + FRONT_DEPTH)
    for row in range(rows):
        for col in range(columns):
            fx0, fz0 = x0 + col * cell_w + DRAWER_GAP / 2, z0 + row * cell_h + DRAWER_GAP / 2
            fx1, fz1 = fx0 + cell_w - DRAWER_GAP, fz0 + cell_h - DRAWER_GAP
            label = f"{row + 1}.{col + 1}"
            parts.append(Part(f"drawer {label}", OAK, (fx0, y_front[0], fz0), (fx1, y_front[1], fz1), 0.003))
            cx, hz = (fx0 + fx1) / 2, fz1 - min(0.06, cell_h / 3)
            half = min(0.06, cell_w / 4)
            parts.append(Part(f"handle {label}", METAL, (cx - half, front, hz - 0.006), (cx + half, y_front[0], hz + 0.006), 0.002))
    return tuple(parts)


def table_lamp():
    """A bedside lamp 0.55 m tall: a black metal foot and stem and a white drum shade 0.30 m across, open top and
    bottom."""
    return (Prism("foot", METAL, circle(0.075, 32), (0.0, 0.025), smooth=True),
            Prism("stem", METAL, circle(0.012, 16), (0.025, 0.36), smooth=True),
            Prism("shade", COTTON, circle(0.15, 48), (0.33, 0.55), hole=circle(0.146, 48), smooth=True))


def desk():
    """A writing desk 0.90 x 0.50 x 0.75 m: a pale oak top on black metal legs, a back rail."""
    parts = [Part("top", OAK, (-0.45, -0.25, 0.72), (0.45, 0.25, 0.75), 0.004),
             Part("back rail", METAL, (-0.41, 0.205, 0.62), (0.41, 0.225, 0.72), 0.002)]
    return tuple(parts) + legs(METAL, (-0.425, 0.425), (-0.225, 0.225), (0.0, 0.72), 0.03, 0.002)


def desk_chair():
    """A desk chair 0.50 x 0.52 x 0.85 m: an upholstered seat and back on black metal legs; it faces -Y."""
    parts = [Part("seat", FABRIC, (-0.25, -0.26, 0.42), (0.25, 0.20, 0.48), 0.02),
             Part("back", FABRIC, (-0.23, 0.20, 0.52), (0.23, 0.26, 0.85), 0.02)]
    parts += legs(METAL, (-0.22, 0.22), (-0.22,), (0.0, 0.42), 0.025, 0.002)
    parts += [Part(f"back post {i + 1}", METAL, (x - 0.0125, 0.19, 0.0), (x + 0.0125, 0.215, 0.60), 0.002)
              for i, x in enumerate((-0.22, 0.22))]
    return tuple(parts)


def desk_lamp():
    """A black metal desk lamp 0.45 m tall: a round foot, a post at the back and a short arm to a round shade."""
    return (Prism("foot", METAL, circle(0.10, 32), (0.0, 0.02), smooth=True),
            Part("post", METAL, (-0.007, 0.045, 0.02), (0.007, 0.059, 0.44), 0.002),
            Part("arm", METAL, (-0.007, -0.02, 0.425), (0.007, 0.059, 0.44), 0.002),
            Prism("shade", METAL, circle(0.06, 32, (0.0, -0.03)), (0.33, 0.45), hole=circle(0.056, 32, (0.0, -0.03)), smooth=True))


def tv_55():
    """The S11 TV at 55 in (D050 brief): a 1.23 x 0.03 x 0.70 m panel (a 16:9 picture 1.22 x 0.69 m) on a black metal
    pedestal 0.36 x 0.25 m."""
    return (Part("stand base", METAL, (-0.18, -0.125, 0.0), (0.18, 0.125, 0.015), 0.003),
            Part("stand neck", METAL, (-0.035, 0.015, 0.015), (0.035, 0.045, 0.26), 0.002),
            Part("panel", SCREEN, (-0.615, -0.015, 0.055), (0.615, 0.015, 0.75), 0.003))


def flat(name, material, w, d, h, bevel):
    """A rug or a mat: one flat slab."""
    return (Part(name, material, (-w / 2, -d / 2, 0.0), (w / 2, d / 2, h), bevel),)


def towel_stack():
    """Three folded white towels, 0.30 x 0.25 x 0.10 m."""
    return tuple(Part(f"towel {i + 1}", COTTON, (-0.15, -0.125, i / 30), (0.15, 0.125, (i + 1) / 30), 0.012) for i in range(3))


def towel_hooks():
    """A black metal rail with two hooks and two bath towels hanging from them: 0.60 wide, 0.70 tall, 8 cm deep."""
    parts = [Part("rail", METAL, (-0.30, -0.012, 0.665), (0.30, 0.0, 0.70), 0.002)]
    for i, x in enumerate((-0.15, 0.15)):
        parts.append(Part(f"hook {i + 1}", METAL, (x - 0.01, -0.05, 0.665), (x + 0.01, -0.012, 0.685), 0.002))
        parts.append(Part(f"towel {i + 1}", COTTON, (x - 0.13, -0.08, 0.0), (x + 0.13, -0.025, 0.69), 0.015))
    return tuple(parts)


def hand_towel_ring():
    """A hand towel through a black metal ring on a small wall mount: 0.20 wide, 0.35 tall, 5 cm deep."""
    return (Part("mount", METAL, (-0.02, -0.02, 0.31), (0.02, 0.0, 0.35), 0.002),
            Prism("ring", METAL, circle(0.075, 48, (0.0, 0.25)), (-0.03, -0.02), axis="y",
                  hole=circle(0.067, 48, (0.0, 0.25)), smooth=True),
            Part("towel", COTTON, (-0.10, -0.05, 0.0), (0.10, -0.018, 0.20), 0.01))


def laundry_basket():
    """An open woven basket 0.45 x 0.30 x 0.25 m with folded towels in it."""
    outer = ((-0.225, -0.15), (0.225, -0.15), (0.225, 0.15), (-0.225, 0.15))
    inner = ((-0.21, -0.135), (0.21, -0.135), (0.21, 0.135), (-0.21, 0.135))
    return (Prism("basket sides", JUTE, outer, (0.0, 0.25), hole=inner, hole_smooth=False),
            Part("basket bottom", JUTE, (-0.21, -0.135, 0.0), (0.21, 0.135, 0.015)),
            Part("towels", COTTON, (-0.18, -0.11, 0.015), (0.18, 0.11, 0.20), 0.02))


PIECES = {
    "bed_king": bed(2.03, 2.18, 1.93), "bed_queen": bed(1.63, 2.18, 1.53),
    "nightstand_wide": case(0.50, 0.40, 0.55, 1, 2, 0.06), "nightstand": case(0.45, 0.40, 0.55, 1, 2, 0.06),
    "dresser_low": case(1.50, 0.50, 0.75, 3, 2, 0.08), "dresser": case(1.20, 0.45, 0.80, 2, 3, 0.08),
    "table_lamp": table_lamp(), "desk": desk(), "desk_chair": desk_chair(), "desk_lamp": desk_lamp(), "tv_55": tv_55(),
    "rug_bedroom": flat("rug", JUTE, 3.0, 2.3, 0.01, 0.002),
    "bath_mat_shower": flat("mat", COTTON, 0.75, 0.50, 0.01, 0.003),
    "bath_mat_vanity": flat("mat", COTTON, 0.50, 0.70, 0.01, 0.003),
    "bath_mat_small": flat("mat", COTTON, 0.60, 0.50, 0.01, 0.003),
    "towel_stack": towel_stack(), "towel_hooks": towel_hooks(), "hand_towel_ring": hand_towel_ring(),
    "laundry_basket": laundry_basket(),
}
WALL_PIECES = {"towel_hooks", "hand_towel_ring"}
