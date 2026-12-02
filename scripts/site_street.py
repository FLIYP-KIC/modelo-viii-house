"""S15 step 3 part 2 (D047): the street's details, pure Python (standard library only), used by site_detail.models()
and so by scripts/site_build.py and scripts/test_site.py, in house metres (site_detail's frame), from site.json
"street":

- concrete distribution poles in one side's planting strip (`poles_side`), on every `pole_every_lots`-th lot line from
  the street's west end to its east end (an end pole stands `end_pole_inset_m` in from the end, inside the strip),
  each with a steel crossarm and pin insulators carrying three primary conductors, a neutral on a bracket below them
  and a telephone and cable line lower down. The wires sag between poles as parabolas (within millimetres of a
  catenary at these sags). No service drops to the houses (not in the D047 list);
- a cobra-head LED street light on every `light_every_poles`-th pole, its arm over the street. Its light is a row of
  lighting.json "site_fixtures", lit only in the looks the street spec names, which `--write-lights` writes from
  `light_fixtures()` and scripts/unreal/lighting_place.py places as it places the house's own fixtures;
- one fire hydrant in a planting strip on a lot line (`hydrant`), its pumper nozzle toward the street.

Two models, both built in place (placed at the origin, unturned): `site_poles` (poles, steel, lights' heads, hydrant)
and `site_wires` (the wires alone, LOOK-004: their material widens them with distance, so they are drawn without Nanite
and cast no shadow; until 2026-12-02 both were one model, `site_street`). Tubes (poles, arms, wires,
the hydrant's barrel) share their ring vertices, so they shade smooth; boxes and caps have their own vertices and shade
flat. Faces wind counter-clockwise seen from outside.

    python3 scripts/site_street.py --write-lights   rewrite lighting.json's site_fixtures from site.json
"""
import argparse
import math
import sys

import site_detail as sd

POLES, WIRES_MODEL = "site_poles", "site_wires"
POLE, METAL, WIRE, HYDRANT = "Street pole", "Street metal", "Street wire", "Street hydrant"
PREVIEW = {POLE: (0.62, 0.61, 0.58, 1.0), METAL: (0.55, 0.56, 0.57, 1.0), WIRE: (0.04, 0.04, 0.04, 1.0),
           HYDRANT: (0.80, 0.58, 0.05, 1.0)}
LIGHTING = "unreal/lighting/lighting.json"
LIGHT_ID_PREFIX = "S15-SL"

# the pole: a 12 m (40 ft) spun-concrete pole set about 1.3 m deep; the model reaches POLE_SINK_M under the strip
POLE_HEIGHT_M, POLE_SINK_M = 10.7, 0.3
POLE_RADII_M = (0.16, 0.095)            # at the ground and at the top
POLE_SIDES = 12
CROSSARM_Z_M, CROSSARM_HALF_M, CROSSARM_SECTION_M = 10.25, 1.2, 0.09   # a 2.4 m steel arm across the street
PHASE_OFFSET_M = 1.05                   # the two outer primaries' pins from the pole; the third on the pole's top
INSULATOR_H_M, INSULATOR_RADII_M = 0.16, (0.055, 0.04)
BRACKET_REACH_M, BRACKET_SECTION_M = 0.3, 0.06
NEUTRAL_Z_M, TELECOM_Z_M = 9.3, 6.4     # the neutral below the primaries; the telephone and cable line lowest
# the light: an arm from the pole rising over the street, a cobra head on its end, the lens under the head's front
ARM_Z_M, ARM_REACH_M, ARM_RISE_M, ARM_RADIUS_M = 8.1, 1.75, 0.25, 0.03
HEAD_LENGTH_M, HEAD_HALF_WIDTH_M, HEAD_INTO_ARM_M = 0.62, 0.16, 0.10
HEAD_LOWER_M, HEAD_UPPER_M, HEAD_UPPER_INSET_M = 0.10, 0.08, 0.03
LENS_LENGTH_M = 0.45
TUBE_SIDES = 8
# wires: (name, radius, sag at NOMINAL_SPAN_M); a sag grows with the square of the span
WIRES = (("primary far", 0.009, 0.45), ("primary top", 0.009, 0.45), ("primary near", 0.009, 0.45),
         ("neutral", 0.008, 0.55), ("telecom", 0.014, 0.8))
NOMINAL_SPAN_M, WIRE_SEGMENTS, WIRE_SIDES = 33.0, 16, 6
WIRE_RADIUS_M = {name: radius for name, radius, _ in WIRES}
# the hydrant: a dry-barrel hydrant about 0.8 m tall: (bottom, top, radius at bottom, radius at top) above the ground
HYDRANT_PARTS = ((-0.10, 0.05, 0.15, 0.15), (0.05, 0.60, 0.105, 0.105), (0.60, 0.64, 0.135, 0.135),
                 (0.64, 0.76, 0.12, 0.05), (0.76, 0.80, 0.025, 0.025))
HYDRANT_SIDES = 16
HYDRANT_NOZZLES = (("side", 0.47, 0.08, 0.17, 0.21, 0.04, 0.05), ("pumper", 0.43, 0.08, 0.18, 0.22, 0.06, 0.065))
# (name, z, from, to the collar, to the cap, radius, cap radius): the side nozzles point along the street both ways


# --- vectors ---------------------------------------------------------------------------------------------------------
def sub(a, b):
    return tuple(p - q for p, q in zip(a, b))


def add(a, b):
    return tuple(p + q for p, q in zip(a, b))


def scale(a, k):
    return tuple(p * k for p in a)


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    length = math.sqrt(dot(a, a))
    if length < 1e-12:
        raise ValueError("a zero-length direction")
    return scale(a, 1.0 / length)


# --- shapes ----------------------------------------------------------------------------------------------------------
class Mesh:
    def __init__(self):
        self.vertices, self.faces = [], []

    def points(self, points):
        start = len(self.vertices)
        self.vertices.extend(tuple(round(c, 4) + 0.0 for c in p) for p in points)
        return list(range(start, start + len(points)))

    def face(self, indices, material):
        self.faces.append((tuple(indices), material))

    def box(self, x0, x1, y0, y1, z0, z1, material):
        """Six faces, each with its own corners (flat)."""
        lo, hi = (min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1))
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        for quad in (((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),   # bottom
                     ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),   # top
                     ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),   # -y
                     ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),   # +y
                     ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),   # -x
                     ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))):  # +x
            self.face(self.points(quad), material)

    def sweep(self, path, radii, sides, material, caps=(True, True)):
        """A tube along the path (at least two points), a radius per point; the rings share their vertices with the
        quads on both sides, and each ring is carried along the path without twisting (parallel transport)."""
        if len(path) < 2 or len(radii) != len(path):
            raise ValueError("a sweep needs two or more points and a radius for each")
        tangents = []
        for i in range(len(path)):
            before = unit(sub(path[i], path[i - 1])) if i > 0 else None
            after = unit(sub(path[i + 1], path[i])) if i + 1 < len(path) else None
            tangents.append(unit(add(before, after)) if before and after else (before or after))
        t0 = tangents[0]
        reference = (1.0, 0.0, 0.0) if abs(t0[2]) > 0.9 else (0.0, 0.0, 1.0)
        u = unit(sub(reference, scale(t0, dot(reference, t0))))
        rings = []
        for centre, radius, t in zip(path, radii, tangents):
            u = unit(sub(u, scale(t, dot(u, t))))
            v = cross(t, u)  # angles turn from u toward v: counter-clockwise seen from ahead (+t)
            ring = [add(centre, add(scale(u, radius * math.cos(a)), scale(v, radius * math.sin(a))))
                    for a in (2 * math.pi * k / sides for k in range(sides))]
            rings.append((ring, self.points(ring)))
        for (_, a), (_, b) in zip(rings, rings[1:]):
            for k in range(sides):
                n = (k + 1) % sides
                self.face((a[k], a[n], b[n], b[k]), material)
        if caps[0]:
            self.face(self.points(rings[0][0][::-1]), material)    # faces back along the path
        if caps[1]:
            self.face(self.points(rings[-1][0]), material)         # faces ahead

    def mesh(self):
        return {"vertices": self.vertices, "faces": self.faces, "smooth": True}


# --- layout ----------------------------------------------------------------------------------------------------------
def spec_of(site):
    return site["street"]


def lot_line_x(layout, k):
    """The lot line between lot k and lot k - 1 (k from the first lot to one past the last)."""
    return sd.lot_centre_x(layout, k) + layout["lot_width_m"] / 2


def side_y(layout, side, setback_m):
    """(y, toward the street) of a point setback_m behind the curb's face on that side ("this" or "across")."""
    near = layout["pavement_y"][0] + setback_m
    if side == "this":
        return near, -1.0
    if side == "across":
        return sd.mirror_y(layout, near), 1.0
    raise ValueError(f"a side is 'this' or 'across', not {side!r}")


def strip_ground(grading, x):
    """The planting strip's top at x (it follows the street's profile)."""
    return grading.layout["strip_top"] + grading.delta(x)


def poles(site, grading):
    """[{"number", "k", "x", "y", "ground", "toward", "light"}] from west to east."""
    layout, spec = site["layout"], spec_of(site)
    first, last = layout["lots"]
    ks = list(range(first, last + 2, spec["pole_every_lots"]))
    if len(ks) < 2 or ks[-1] != last + 1:
        raise ValueError(f"pole_every_lots {spec['pole_every_lots']} must divide the street's {last + 1 - first} lots, "
                         "so a pole stands at each end")
    y, toward = side_y(layout, spec["poles_side"], spec["pole_setback_m"])
    out = []
    for number, k in enumerate(ks, 1):
        x = lot_line_x(layout, k)
        if k == first:
            x -= spec["end_pole_inset_m"]   # the west end: inward is toward lower x
        elif k == last + 1:
            x += spec["end_pole_inset_m"]
        light = (number - spec["first_light_pole"]) % spec["light_every_poles"] == 0 and number >= spec["first_light_pole"]
        out.append({"number": number, "k": k, "x": round(x, 4), "y": round(y, 4), "ground": strip_ground(grading, x),
                    "toward": toward, "light": light})
    return out


def wire_points(pole):
    """{wire name: its centre where it rests on this pole}: the primaries on their insulators' tops, the neutral and
    the telephone line hanging under their brackets."""
    x, y, g, s = pole["x"], pole["y"], pole["ground"], pole["toward"]

    def hang(name):  # from the bracket's centre to the centre of the wire under it
        return BRACKET_SECTION_M / 2 + WIRE_RADIUS_M[name]

    arm_top = g + CROSSARM_Z_M + CROSSARM_SECTION_M / 2 + INSULATOR_H_M
    return {"primary far": (x, y - s * PHASE_OFFSET_M, arm_top), "primary top": (x, y, g + POLE_HEIGHT_M + INSULATOR_H_M),
            "primary near": (x, y + s * PHASE_OFFSET_M, arm_top),
            "neutral": (x, y + s * (BRACKET_REACH_M - 0.02), g + NEUTRAL_Z_M - hang("neutral")),
            "telecom": (x, y - s * (BRACKET_REACH_M - 0.02), g + TELECOM_Z_M - hang("telecom"))}


def wire_path(ends, sag_m):
    """The wire's centre line through its resting points, sagging between each pair."""
    path = []
    for a, b in zip(ends, ends[1:]):
        span = math.hypot(b[0] - a[0], b[1] - a[1])
        sag = sag_m * (span / NOMINAL_SPAN_M) ** 2
        for j in range(WIRE_SEGMENTS):
            t = j / WIRE_SEGMENTS
            p = add(a, scale(sub(b, a), t))
            path.append((p[0], p[1], p[2] - 4.0 * sag * t * (1.0 - t)))
    return path + [ends[-1]]


def head_box(pole):
    """The cobra head's lower part: (x0, x1, y0, y1, z0, z1); the lens is its front LENS_LENGTH_M, underneath."""
    x, y, g, s = pole["x"], pole["y"], pole["ground"], pole["toward"]
    back = y + s * (ARM_REACH_M - HEAD_INTO_ARM_M)
    front = back + s * HEAD_LENGTH_M
    z0 = g + ARM_Z_M + ARM_RISE_M - HEAD_LOWER_M / 2   # the arm ends half-way up the head's lower part
    return x - HEAD_HALF_WIDTH_M, x + HEAD_HALF_WIDTH_M, min(back, front), max(back, front), z0, z0 + HEAD_LOWER_M


def lens_bounds(pole):
    """[[x0, y0, z0], [x1, y1, z1]] of the lens, the street light's 'housing' for lighting_math (house metres)."""
    x0, x1, y0, y1, z0, z1 = head_box(pole)
    if pole["toward"] > 0:
        y0 = y1 - LENS_LENGTH_M
    else:
        y1 = y0 + LENS_LENGTH_M
    return [[round(v, 4) + 0.0 for v in (x0, y0, z0)], [round(v, 4) + 0.0 for v in (x1, y1, z1)]]


def hydrant_place(site, grading):
    layout, spec = site["layout"], spec_of(site)["hydrant"]
    x = lot_line_x(layout, spec["lot_line"])
    y, toward = side_y(layout, spec["side"], spec["setback_m"])
    return x, y, strip_ground(grading, x), toward


# --- parts -----------------------------------------------------------------------------------------------------------
def build_pole(mesh, pole):
    x, y, g, s = pole["x"], pole["y"], pole["ground"], pole["toward"]
    base, top = POLE_RADII_M
    below = base + (base - top) * POLE_SINK_M / POLE_HEIGHT_M
    mesh.sweep([(x, y, g - POLE_SINK_M), (x, y, g + POLE_HEIGHT_M)], [below, top], POLE_SIDES, POLE, caps=(False, True))
    h = CROSSARM_SECTION_M / 2
    mesh.box(x - h, x + h, y - CROSSARM_HALF_M, y + CROSSARM_HALF_M, g + CROSSARM_Z_M - h, g + CROSSARM_Z_M + h, METAL)
    for name, (px, py, pz) in wire_points(pole).items():
        if name.startswith("primary"):
            mesh.sweep([(px, py, pz - INSULATOR_H_M), (px, py, pz)], list(INSULATOR_RADII_M), TUBE_SIDES, METAL)
    b = BRACKET_SECTION_M / 2
    for z, direction in ((NEUTRAL_Z_M, s), (TELECOM_Z_M, -s)):
        mesh.box(x - b, x + b, y, y + direction * BRACKET_REACH_M, g + z - b, g + z + b, METAL)
    if pole["light"]:
        build_light(mesh, pole)


def build_light(mesh, pole):
    x, y, g, s = pole["x"], pole["y"], pole["ground"], pole["toward"]
    x0, x1, y0, y1, z0, z1 = head_box(pole)
    path = [(x, y, g + ARM_Z_M), (x, y + s * ARM_REACH_M * 0.6, g + ARM_Z_M + ARM_RISE_M * 0.8),
            (x, y + s * ARM_REACH_M, g + ARM_Z_M + ARM_RISE_M)]
    mesh.sweep(path, [ARM_RADIUS_M] * 3, TUBE_SIDES, METAL)
    mesh.box(x0, x1, y0, y1, z0, z1, METAL)
    # the upper body: set in a little at the back (by the pole) and more at the front, where the head narrows
    i = HEAD_UPPER_INSET_M
    low_in, high_in = (i, 3 * i) if s > 0 else (3 * i, i)  # the front is the high-y end when the street is toward +y
    mesh.box(x0 + i, x1 - i, y0 + low_in, y1 - high_in, z1, z1 + HEAD_UPPER_M, METAL)


def build_wires(mesh, pole_rows):
    rests = [wire_points(p) for p in pole_rows]
    for name, radius, sag in WIRES:
        path = wire_path([r[name] for r in rests], sag)
        mesh.sweep(path, [radius] * len(path), WIRE_SIDES, WIRE)


def build_hydrant(mesh, place):
    x, y, g, toward = place
    for z0, z1, r0, r1 in HYDRANT_PARTS:
        mesh.sweep([(x, y, g + z0), (x, y, g + z1)], [r0, r1], HYDRANT_SIDES, HYDRANT)
    for name, z, start, collar, cap, radius, cap_radius in HYDRANT_NOZZLES:
        directions = ((1.0, 0.0), (-1.0, 0.0)) if name == "side" else ((0.0, toward),)
        for dx, dy in directions:
            path = [(x + dx * d, y + dy * d, g + z) for d in (start, collar, cap)]
            mesh.sweep(path, [radius, radius, cap_radius], TUBE_SIDES, HYDRANT, caps=(False, True))


def poles_mesh(site, grading):
    mesh = Mesh()
    for pole in poles(site, grading):
        build_pole(mesh, pole)
    build_hydrant(mesh, hydrant_place(site, grading))
    return mesh.mesh()


def wires_mesh(site, grading):
    mesh = Mesh()
    build_wires(mesh, poles(site, grading))
    return mesh.mesh()


def models(site, grading):
    return {POLES: poles_mesh(site, grading), WIRES_MODEL: wires_mesh(site, grading)}


# --- the lights for lighting.json ------------------------------------------------------------------------------------
def light_fixtures(site, grading):
    """lighting.json "site_fixtures" rows, one per lit pole, west to east."""
    spec = spec_of(site)
    rows = poles(site, grading)
    lit = [p for p in rows if p["light"]]
    first, last = site["layout"]["lots"]
    side = "across the street" if spec["poles_side"] == "across" else "this side"

    def place(k):
        if k == first:
            return "near the street's west end"
        if k == last + 1:
            return "near the street's east end"
        return f"on the line between lots {k - 1} and {k}"

    return [{"id": f"{LIGHT_ID_PREFIX}{n}", "room": "Street",
             "where": f"pole {p['number']} of {len(rows)}, {side}, {place(p['k'])}",
             "type": spec["light_type"], "lumens": spec["light_lumens"], "on_in_looks": list(spec["lights_on_in_looks"]),
             "housing_bounds_m": lens_bounds(p)}
            for n, p in enumerate(lit, 1)]


def write_lights(root=sd.ROOT):
    site = sd.load_site(root)
    grading = sd.Grading(site, sd.Terrain(site, root))
    return len(sd.rewrite_list(root / LIGHTING, "site_fixtures", light_fixtures(site, grading)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-lights", action="store_true", help="rewrite lighting.json's site_fixtures")
    if not parser.parse_args().write_lights:
        parser.print_help()
        sys.exit(2)
    print(f"{LIGHTING}: {write_lights()} street lights written")
