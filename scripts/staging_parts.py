"""The parts staging pieces are built from (S11 D028; S16 D050-D053), their stand-in material names and their bounds.
Pure Python: the Blender build (staging_build.py), the Unreal placement (unreal/staging_place.py, through
staging_pieces.py) and the offline tests all read it.

A piece is a tuple of parts in its own frame (staging_pieces.py): metres, +X across, +Y away from its front, +Z up.
- Part: a box between two corners, optionally bevelled.
- Prism: an outline extruded along one axis, optionally with a hole of the same number of points (a ring). It makes
  what a box cannot: a round lamp, a mat board with a round window. prism_mesh() gives its vertices and its faces,
  wound so their normals point out of the solid (outlines and holes counter-clockwise).
"""
from dataclasses import dataclass
import math

FABRIC, OAK, METAL, JUTE, SCREEN = \
    "Staging fabric", "Staging oak", "Staging metal", "Staging jute", "Staging screen"
COTTON, MAT_BOARD = "Staging cotton", "Staging mat board"   # S16: white bedding, towels and lamp shades; picture mats
ART_PREFIX = "Staging art "                                  # S16: one material per painting, "Staging art 1" to "9"


def art_material(n):
    return f"{ART_PREFIX}{n}"


@dataclass(frozen=True)
class Part:
    """One box of a built piece: local corners (low, high), its Blender material name, and its bevel width (m)."""
    name: str
    material: str
    low: tuple
    high: tuple
    bevel: float = 0.0


def _to_local(axis, a, b, t):
    """A point of a prism's outline (a, b) at depth t along its axis, in the piece's frame."""
    return (a, b, t) if axis == "z" else (a, t, b)


@dataclass(frozen=True)
class Prism:
    """An outline extruded between span[0] and span[1] along axis "z" (outline in plan, x-y) or "y" (outline in
    elevation, x-z). With a hole (the same number of points, matched in order) it is a ring. Both run
    counter-clockwise. The outline's side walls are shaded smooth when smooth is set, the hole's when hole_smooth is
    (a round hole: the default; a square one, as the laundry basket's, sets it off)."""
    name: str
    material: str
    outline: tuple
    span: tuple
    axis: str = "z"
    hole: tuple = ()
    smooth: bool = False
    hole_smooth: bool = True

    def __post_init__(self):
        if self.axis not in ("y", "z"):
            raise ValueError(f"{self.name}: axis must be 'y' or 'z'")
        if len(self.outline) < 3 or (self.hole and len(self.hole) != len(self.outline)):
            raise ValueError(f"{self.name}: an outline needs 3+ points and a hole the same number")
        if not self.span[0] < self.span[1]:
            raise ValueError(f"{self.name}: span must run from low to high")

    @property
    def low(self):
        return _to_local(self.axis, min(p[0] for p in self.outline), min(p[1] for p in self.outline), self.span[0])

    @property
    def high(self):
        return _to_local(self.axis, max(p[0] for p in self.outline), max(p[1] for p in self.outline), self.span[1])


def prism_mesh(prism):
    """(vertices, faces, smooth flags) of a closed prism, every face wound so its normal points out (each edge is
    walked once in each direction). The builder still recalculates normals, as a check costs nothing there."""
    n = len(prism.outline)
    rings = [prism.outline] + ([prism.hole] if prism.hole else [])
    vertices = [_to_local(prism.axis, a, b, t) for ring in rings for t in prism.span for a, b in ring]

    def index(ring, end, i):
        return ring * 2 * n + end * n + i % n

    faces, smooth = [], []
    for i in range(n):  # side walls: the outline's, then the hole's
        faces.append((index(0, 0, i), index(0, 0, i + 1), index(0, 1, i + 1), index(0, 1, i)))
        smooth.append(prism.smooth)
    if prism.hole:
        for i in range(n):
            faces.append((index(1, 0, i), index(1, 1, i), index(1, 1, i + 1), index(1, 0, i + 1)))
            smooth.append(prism.hole_smooth)
        for i in range(n):  # the two faces of the ring, as quads between the outline and the hole: the low end...
            faces.append((index(0, 0, i), index(1, 0, i), index(1, 0, i + 1), index(0, 0, i + 1)))
            smooth.append(False)
        for i in range(n):  # ...and the high end, wound the other way
            faces.append((index(0, 1, i + 1), index(1, 1, i + 1), index(1, 1, i), index(0, 1, i)))
            smooth.append(False)
    else:
        faces += [tuple(index(0, 0, i) for i in reversed(range(n))), tuple(index(0, 1, i) for i in range(n))]
        smooth += [False, False]
    if prism.axis == "y":  # (a, b, t) -> (a, t, b) mirrors the frame, so every face turns over
        faces = [tuple(reversed(face)) for face in faces]
    return vertices, faces, smooth


def circle(radius, segments, centre=(0.0, 0.0)):
    """Points of a circle, counter-clockwise from +X."""
    return tuple((centre[0] + radius * math.cos(2 * math.pi * i / segments),
                  centre[1] + radius * math.sin(2 * math.pi * i / segments)) for i in range(segments))


def rectangle_ring(half_w, half_h, radius, segments, centre=(0.0, 0.0)):
    """(outline, hole): a rectangle and a round hole of matched points, for a board with a round window. Each hole point
    is paired with the rectangle point on the same ray from the centre; the rectangle's corners get points of their
    own (and the circle a point on each corner's ray), so the rectangle stays square-cornered."""
    if radius >= min(half_w, half_h):
        raise ValueError("the round window must fit inside the board")
    corners = [math.atan2(sy * half_h, sx * half_w) % (2 * math.pi) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    angles = sorted({round(2 * math.pi * i / segments, 12) for i in range(segments)} | {round(a, 12) for a in corners})
    outline, hole = [], []
    for a in angles:
        c, s = math.cos(a), math.sin(a)
        reach = min(half_w / abs(c) if abs(c) > 1e-12 else math.inf, half_h / abs(s) if abs(s) > 1e-12 else math.inf)
        outline.append((centre[0] + reach * c, centre[1] + reach * s))
        hole.append((centre[0] + radius * c, centre[1] + radius * s))
    return tuple(outline), tuple(hole)


def legs(material, xs, ys, z, size, bevel=0.002):
    return tuple(Part(f"leg {i + 1}", material, (x - size / 2, y - size / 2, z[0]), (x + size / 2, y + size / 2, z[1]), bevel)
                 for i, (x, y) in enumerate((x, y) for y in ys for x in xs))


def extent(parts):
    """Local (low, high) of a built piece's parts."""
    return (tuple(min(p.low[i] for p in parts) for i in range(3)), tuple(max(p.high[i] for p in parts) for i in range(3)))
