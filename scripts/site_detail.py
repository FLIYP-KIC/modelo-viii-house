"""S15 site (D045): the owner's lot and its street, from unreal/site/site.json and the committed lidar heights. Pure
Python (standard library only), shared by

- scripts/fetch_site_terrain.py, which writes the heights (write_png16) from the USGS service;
- scripts/site_build.py (run in Blender by scripts/run_site_build.py), which turns ground_mesh() and works_mesh() into
  the two .glb models placed by scripts/unreal/staging_place.py --staging unreal/site/site.json;
- scripts/test_site.py, the offline checks.

Frames. House metres as in Blender: +X left to right on A-1, +Y from the front (carport) to the rear, z 0 at the floor.
Along the street, a = pin X - X runs east-south-east (bearing 98 degrees); across it, c = pin Y - Y runs toward the new
street (bearing 8). The lidar window is a north-up grid of 1 m cells; the record gives the pin's place in it, in metres
from the window's north-west corner, so the coordinates themselves never enter the repository.

A mesh here is a dict {"vertices": [(x, y, z)], "faces": [((i, j, k, ...), material)], "smooth": bool}. Faces wind
counter-clockwise seen from outside (from above for a top face).
"""
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import struct
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
SITE = "unreal/site/site.json"
GROUND, LAWN, CONCRETE, ASPHALT, WALL = "Site ground", "Site lawn", "Site concrete", "Site asphalt", "Site wall"
HIDDEN_DEPTH = 0.05            # the ground lies this far under the lawns, walks, strips and sidewalks
LOT_LINE_REACH = 0.6           # a ground vertex this close to a lot line lies under the lower of the two lots
EDGE_DROP = 0.02               # past the last lots the ground starts this far under the last lawn's or street's edge
REAR_CAP_DROP = 0.002          # rear walls' caps sit this much under the side walls' caps they meet (no z-fighting)
HIDDEN_DEPTH_STREET = 0.20     # and this far under the street's gutter
HIDDEN_UNDER_STREET = -0.50    # the curbs' bottom (a curb's depth is its top minus this)
SLAB_DEPTH = 0.15              # sidewalks, walks, driveways, strips and lawns reach this far under their lowest corner
CAP_HEIGHT, CAP_OVERHANG = 0.05, 0.02
WALL_FOOTING = 0.3             # walls reach this far below the lowest ground beside them
STREET_SEGMENT_M = 10.0
REAR_WALL_SEGMENT_M = 5.0
STEP_NEEDS_WALL_M = 0.25       # past the last lots, a rear wall segment stands only where the ground steps this much
RETAINING_KERB_M = 0.3         # and rises this far above the higher side


def load_site(root=ROOT):
    return json.loads((root / SITE).read_text(encoding="utf-8"))


def write_text_whole(path, text):
    """Write a committed file all or nothing: into a temporary file beside it, then renamed over it, so a failure or a
    kill midway leaves the old file as it was (S15 step 3's code review)."""
    path = Path(path)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def rewrite_list(path, key, rows):
    """Replace one top-level list of a hand-formatted JSON file (one row per line, as in site.json's pieces), keeping
    every other byte; refused, with nothing written, if the file is not laid out as this expects. Returns the rows."""
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    head = f' "{key}": [\n'
    if text.count(head) != 1 or "\n ]," not in text[text.find(head):]:
        raise ValueError(f"{path.name}: no single top-level list {key!r} laid out one row per line; nothing was written")
    start = text.index(head)
    end = text.index("\n ],", start)
    new = text[:start] + f' "{key}": [\n  ' + ",\n  ".join(json.dumps(r, ensure_ascii=False) for r in rows) + text[end:]
    if json.loads(new) != {**data, key: rows}:
        raise ValueError(f"{path.name}: rewriting its {key} would change more than the {key}; nothing was written")
    write_text_whole(path, new)
    return rows


# --- 16-bit grey PNG, every row stored unfiltered (filter 0), so reading needs no unfiltering ---------------------
def _chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png16(path, width, height, values):
    """values: width * height integers 0-65535, row by row from the north-west corner."""
    if len(values) != width * height or not all(0 <= v <= 65535 for v in values):
        raise ValueError("write_png16: wrong count or a value outside 0-65535")
    raw = bytearray()
    for row in range(height):
        raw.append(0)
        raw += struct.pack(f">{width}H", *values[row * width:(row + 1) * width])
    header = struct.pack(">IIBBBBB", width, height, 16, 0, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                           + _chunk(b"IEND", b""))


def read_png16(path):
    """(width, height, values) of a PNG written by write_png16; refuses any other kind."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")
    position, header, idat = 8, None, bytearray()
    while position < len(data):
        length, kind = struct.unpack(">I4s", data[position:position + 8])
        body = data[position + 8:position + 8 + length]
        if zlib.crc32(kind + body) & 0xFFFFFFFF != struct.unpack(">I", data[position + 8 + length:position + 12 + length])[0]:
            raise ValueError(f"{path}: chunk {kind!r} fails its CRC")
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        position += 12 + length
    if not header or header[2:] != (16, 0, 0, 0, 0):
        raise ValueError(f"{path}: not a plain 16-bit grey PNG")
    width, height = header[:2]
    raw = zlib.decompress(bytes(idat))
    stride, values = 1 + 2 * width, []
    if len(raw) != stride * height:
        raise ValueError(f"{path}: {len(raw)} bytes of pixels, expected {stride * height}")
    for row in range(height):
        if raw[row * stride] != 0:
            raise ValueError(f"{path}: row {row} is filtered; only unfiltered rows are read")
        values.extend(struct.unpack(f">{width}H", raw[row * stride + 1:(row + 1) * stride]))
    return width, height, values


# --- the lidar ground ----------------------------------------------------------------------------------------------
class Terrain:
    """The committed heights, sampled in house coordinates (bilinear between 1 m cell centres)."""

    def __init__(self, site, root=ROOT):
        record = json.loads((root / site["terrain"]["record"]).read_text(encoding="utf-8"))
        self.width, self.height, self.values = read_png16(root / site["terrain"]["heights"])
        if (self.width, self.height) != (record["columns"], record["rows"]):
            raise ValueError("the heights and their record disagree on the grid size")
        self.base, self.unit = record["encoding"]["base_m"], record["encoding"]["metres_per_unit"]
        self.pin_east, self.pin_south = record["pin_from_northwest_m"]
        self.pad = record["pad_elevation_m"]
        layout = site["layout"]
        self.grade = layout["grade_m"]
        self.pin_x, self.pin_y = layout["pin_in_house_m"]
        bearing = math.radians(layout["grid_bearing_deg"])
        self.cos, self.sin = math.cos(bearing), math.sin(bearing)

    def window_point(self, x, y):
        """(metres east, metres south) of a house point from the window's north-west corner."""
        a, c = self.pin_x - x, self.pin_y - y
        east, north = a * self.cos + c * self.sin, -a * self.sin + c * self.cos
        return self.pin_east + east, self.pin_south - north

    def elevation(self, x, y):
        east, south = self.window_point(x, y)
        fc, fr = east - 0.5, south - 0.5
        c0, r0 = int(math.floor(fc)), int(math.floor(fr))
        if not (0 <= c0 < self.width - 1 and 0 <= r0 < self.height - 1):
            raise ValueError(f"house point ({x:.1f}, {y:.1f}) lies outside the lidar window")
        tc, tr = fc - c0, fr - r0
        v = self.values
        z00, z01 = v[r0 * self.width + c0], v[r0 * self.width + c0 + 1]
        z10, z11 = v[(r0 + 1) * self.width + c0], v[(r0 + 1) * self.width + c0 + 1]
        top, bottom = z00 + (z01 - z00) * tc, z10 + (z11 - z10) * tc
        return self.base + (top + (bottom - top) * tr) * self.unit

    def natural(self, x, y):
        """The lidar ground in house z: the pin's ground is the house's grade (-0'-8")."""
        return self.elevation(x, y) - self.pad + self.grade


# --- the layout ----------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Lot:
    index: int
    across: bool      # across the street, turned 180 degrees
    mirrored: bool    # odd lots: the model mirrored left to right

    def place(self, layout, x, y):
        """A point of the house's own lot (lot 0, this side) moved onto this lot: mirrored left to right about the lot's
        centre line if odd, then, across the street, turned 180 degrees about the street's centre line. A mirror
        reverses a polygon's winding; Builder.slab puts it back."""
        dx = (x - layout["pin_in_house_m"][0]) * (-1 if self.mirrored else 1)
        if self.across:
            return lot_centre_x(layout, self.index) - dx, mirror_y(layout, y)
        return lot_centre_x(layout, self.index) + dx, y


def lot_centre_x(layout, index):
    return layout["pin_in_house_m"][0] - layout["lot_width_m"] * index


def street_centre_y(layout):
    return sum(layout["pavement_y"]) / 2


def mirror_y(layout, y):
    return 2 * street_centre_y(layout) - y


def lots(layout):
    first, last = layout["lots"]
    return [Lot(i, across, i % 2 == 1) for across in (False, True) for i in range(first, last + 1)]


def lots_x_range(layout):
    first, last = layout["lots"]
    half = layout["lot_width_m"] / 2
    return lot_centre_x(layout, last) - half, lot_centre_x(layout, first) + half


def lot_x_range(layout, index):
    half = layout["lot_width_m"] / 2
    return lot_centre_x(layout, index) - half, lot_centre_x(layout, index) + half


def street_band(layout):
    """(low y, high y) from the far curb's back to the near curb's back."""
    near = layout["curb_y"][0]
    return mirror_y(layout, near), near


def rear_walls(layout):
    """[(y0, y1)] of the two rear walls: this side's behind its lots, and the far side's."""
    t = layout["rear_wall_thickness_m"]
    near = layout["rear_line_y"]
    far = mirror_y(layout, near)
    return [(near, near + t), (far - t, far)]


def smoothstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class Grading:
    """The street's long profile and every lot's level. The new street follows its graded bed in the 2023-25 lidar
    (the ground along its centre line, averaged over profile_window_m), so `delta(x)` is how far that profile lies above
    or below the house's lot; each lot is flat at the profile's height at its centre, and the house's own lot (lot 0)
    keeps the house's grade exactly. The street, curbs, strips and sidewalks follow delta(x); lawns, walks and
    driveways step with their lot."""

    def __init__(self, site, terrain):
        self.layout, self.terrain = site["layout"], terrain
        layout = self.layout
        x0, x1 = lots_x_range(layout)
        reach = layout["blend_m"] + layout["profile_window_m"]
        self.x_start, step = x0 - reach, 1.0
        count = int(math.ceil((x1 - x0 + 2 * reach) / step))
        centre_y = street_centre_y(layout)
        raw = [terrain.natural(self.x_start + k * step, centre_y) for k in range(count + 1)]
        half = int(round(layout["profile_window_m"] / 2 / step))
        smooth = [sum(raw[max(0, k - half):k + half + 1]) / len(raw[max(0, k - half):k + half + 1]) for k in range(len(raw))]
        self.step, self.profile = step, smooth
        self.zero = self._profile(lot_centre_x(layout, 0))

    def _profile(self, x):
        f = (x - self.x_start) / self.step
        k = min(len(self.profile) - 2, max(0, int(math.floor(f))))
        t = min(1.0, max(0.0, f - k))
        return self.profile[k] + (self.profile[k + 1] - self.profile[k]) * t

    def delta(self, x):
        """The street's height at x relative to the house's lot. Across the house's own frontage it is 0, so the P-1
        boxes (fixed in the house model) stay flush with the strip; it eases into the profile over the next lot."""
        low, high = lot_x_range(self.layout, 0)
        beyond = (low - x) if x < low else (x - high) if x > high else 0.0
        return (self._profile(x) - self.zero) * min(1.0, beyond / self.layout["lot_width_m"])

    def lot_delta(self, index):
        return self.delta(lot_centre_x(self.layout, index))

    def lot_pad(self, index):
        return self.layout["grade_m"] + self.lot_delta(index)

    def lot_index(self, x):
        """The lot whose width holds x (clamped to the first and last lots)."""
        first, last = self.layout["lots"]
        index = int(round((self.layout["pin_in_house_m"][0] - x) / self.layout["lot_width_m"]))
        return min(last, max(first, index))

    def pad(self, x):
        """The lawn level of the lot at x."""
        return self.lot_pad(self.lot_index(x))

    def wall_top(self, x):
        return self.pad(x) + self.layout["wall_height_m"]

    def hidden(self, x):
        """Where the ground lies under lots, walks, strips and sidewalks: under the lot there and, within LOT_LINE_REACH
        of a lot line, under the lower of the two lots (the ground has a vertex on every lot line), and under the
        street there."""
        lowest = min(self.pad(x - LOT_LINE_REACH), self.pad(x), self.pad(x + LOT_LINE_REACH))
        return min(lowest, self.layout["grade_m"] + self.delta(x)) - HIDDEN_DEPTH

    def lawn_bottom(self, index):
        """A lawn reaches below its neighbours' lawns and the street's level along its frontage, so no step between
        two lots, or between a lot and its sidewalk, shows a gap under the higher lawn's edge."""
        first, last = self.layout["lots"]
        low, high = lot_x_range(self.layout, index)
        levels = [self.lot_pad(i) for i in (index - 1, index, index + 1) if first <= i <= last]
        levels += [self.layout["grade_m"] + self.delta(x) for x in (low, (low + high) / 2, high)]
        return min(levels) - SLAB_DEPTH


def ground_z(grading, x, y):
    """The ground mesh's height at a house point. Inside the graded strip it lies hidden under the lawns and paving;
    behind the rear walls it is the natural ground, or, where that is higher than the wall's top, a bank rising from
    the wall's top over 10 m; past the last lots it falls from the street's level back to the natural ground over
    blend_m."""
    layout, natural = grading.layout, grading.terrain.natural(x, y)
    (near0, near1), (far0, far1) = rear_walls(layout)
    x0, x1 = lots_x_range(layout)
    if y > near1 or y < far0:  # behind a rear wall
        top = grading.wall_top(min(x1, max(x0, x)))
        if natural <= top:
            return natural
        depth = (y - near1) if y > near1 else (far0 - y)
        return top + (natural - top) * smoothstep(depth / 10.0)
    if near0 <= y <= near1 or far0 <= y <= far1:  # inside a rear wall: never above the hidden level
        return min(natural, grading.hidden(min(x1, max(x0, x))))
    band0, band1 = street_band(layout)
    in_band = band0 <= y <= band1
    if x0 < x < x1:
        return layout["gutter_top"] + grading.delta(x) - HIDDEN_DEPTH_STREET if in_band else grading.hidden(x)
    edge_x = x0 if x <= x0 else x1
    if in_band:
        edge = layout["gutter_top"] + grading.delta(edge_x) - EDGE_DROP
    else:
        edge = min(grading.pad(edge_x), layout["grade_m"] + grading.delta(edge_x)) - EDGE_DROP
    return edge + (natural - edge) * smoothstep(abs(x - edge_x) / layout["blend_m"])


def grid_lines(low, high, spacing, keys):
    """Uniform lines with the key lines added; uniform lines closer than 0.3 m to a key line are dropped."""
    keys = sorted(k for k in keys if low < k < high)
    lines = [low + i * spacing for i in range(int(round((high - low) / spacing)) + 1)]
    lines = [v for v in lines if all(abs(v - k) >= 0.3 for k in keys)]
    return sorted(set(round(v, 4) for v in lines + keys))


def ground_lines(site):
    """The ground grid's x and y lines (scripts/site_far.py joins the far land to its outermost lines)."""
    layout, spec = site["layout"], site["terrain"]
    half, spacing = spec["half_size_m"], spec["spacing_m"]
    px, py = layout["pin_in_house_m"]
    x0, x1 = lots_x_range(layout)
    first, last = layout["lots"]
    lot_lines = [lot_centre_x(layout, k) + layout["lot_width_m"] / 2 for k in range(first, last + 2)]
    xs = grid_lines(px - half, px + half, spacing, [*lot_lines, x0 - layout["blend_m"], x1 + layout["blend_m"]])
    ys = grid_lines(py - half, py + half, spacing, [*street_band(layout), *(y for w in rear_walls(layout) for y in w)])
    return xs, ys


def ground_mesh(site, grading):
    xs, ys = ground_lines(site)
    vertices = [(x, y, ground_z(grading, x, y)) for y in ys for x in xs]
    n = len(xs)
    faces = [((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i), GROUND)
             for j in range(len(ys) - 1) for i in range(n - 1)]
    return {"vertices": vertices, "faces": faces, "smooth": True}


# --- the works: lawns, paving, curbs, street, walls ----------------------------------------------------------------
class Builder:
    def __init__(self):
        self.vertices, self.faces = [], []

    def face(self, points, material):
        start = len(self.vertices)
        self.vertices.extend(points)
        self.faces.append((tuple(range(start, start + len(points))), material))

    def slab(self, corners, tops, bottom, material):
        """A slab on a plan quadrilateral (counter-clockwise from above) with a height per corner and a flat bottom;
        no bottom face (it is never seen)."""
        if signed_area(corners) < 0:
            corners, tops = corners[::-1], tops[::-1]
        self.face([(x, y, z) for (x, y), z in zip(corners, tops)], material)
        for k in range(4):
            (xa, ya), (xb, yb) = corners[k], corners[(k + 1) % 4]
            za, zb = tops[k], tops[(k + 1) % 4]
            if max(za, zb) > bottom:
                self.face([(xa, ya, bottom), (xb, yb, bottom), (xb, yb, zb), (xa, ya, za)], material)

    def box(self, x0, x1, y0, y1, z0, z1, material):
        self.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [z1] * 4, z0, material)

    def mesh(self):
        return {"vertices": self.vertices, "faces": self.faces, "smooth": False}


def signed_area(points):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])) / 2


def lot_slab(builder, grading, lot, x_range, y_range, tops_by_y, material, follows=("street", "street"), bottom=None):
    """A rectangle of lot 0's layout (x_range, y_range; a height for each end of y_range) placed on `lot`. Each end
    follows the street's profile at its own x ("street") or steps with the lot ("lot")."""
    layout = grading.layout
    (xa, xb), (ya, yb) = x_range, y_range
    corners, tops = [], []
    for x, y, end in ((xa, ya, 0), (xb, ya, 0), (xb, yb, 1), (xa, yb, 1)):
        px, py = lot.place(layout, x, y)
        corners.append((px, py))
        offset = grading.delta(px) if follows[end] == "street" else grading.lot_delta(lot.index)
        tops.append(tops_by_y[end] + offset)
    builder.slab(corners, tops, min(tops) - SLAB_DEPTH if bottom is None else bottom, material)


def subtract(span, cut):
    """The parts of the span (low, high) outside the cut (low, high)."""
    (a, b), (c, d) = span, cut
    return [(lo, hi) for lo, hi in ((a, min(b, c)), (max(a, d), b)) if hi - lo > 1e-6]


def lot_works(builder, grading, lot):
    """One lot's lawn, driveway and walk, and its stretch of sidewalk, planting strip, apron and curb (lot 0's layout,
    moved, mirrored or turned)."""
    layout = grading.layout
    centre, width = layout["pin_in_house_m"][0], layout["lot_width_m"]
    x_lot = (centre - width / 2, centre + width / 2)
    front, rear = layout["front_line_y"], layout["rear_line_y"]
    grade, sidewalk = layout["grade_m"], layout["sidewalk_top"]
    lot_slab(builder, grading, lot, x_lot, (front, rear), (grade, grade), LAWN, ("lot", "lot"), grading.lawn_bottom(lot.index))
    lot_slab(builder, grading, lot, tuple(layout["driveway_x"]), (front, 0.0), (sidewalk, 0.0), CONCRETE, ("street", "lot"))
    walk_x, walk_top, ramp_end = tuple(layout["walk_x"]), layout["walk_top"], front + 1.0
    lot_slab(builder, grading, lot, walk_x, (front, ramp_end), (sidewalk, walk_top), CONCRETE, ("street", "lot"))
    lot_slab(builder, grading, lot, walk_x, (ramp_end, layout["walk_y_end"]), (walk_top, walk_top), CONCRETE, ("lot", "lot"))
    s0, s1 = layout["sidewalk_y"]
    p0, p1 = layout["strip_y"]
    c0, c1 = layout["curb_y"]
    apron = tuple(layout["apron_x"])
    lot_slab(builder, grading, lot, x_lot, (s1, s0), (sidewalk, sidewalk), CONCRETE)
    for span in subtract(x_lot, apron):
        lot_slab(builder, grading, lot, span, (p1, p0), (layout["strip_top"],) * 2, LAWN)
        curb(builder, grading, lot, span, (c1, c0), layout["curb_top"])
    lot_slab(builder, grading, lot, apron, (p1, p0), (layout["low_curb_top"], sidewalk), CONCRETE)
    curb(builder, grading, lot, apron, (c1, c0), layout["low_curb_top"])


def curb(builder, grading, lot, x_range, y_range, top):
    (xa, xb), (ya, yb) = x_range, y_range
    corners = [lot.place(grading.layout, x, y) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))]
    tops = [top + grading.delta(x) for x, _ in corners]
    builder.slab(corners, tops, min(tops) - (top - HIDDEN_UNDER_STREET), CONCRETE)


def street(builder, grading):
    """The asphalt from curb face to curb face, crowned, one stretch per lot, following the profile; its ends drop to
    the hidden depth."""
    layout = grading.layout
    first, last = layout["lots"]
    near = layout["pavement_y"][0]
    far, mid = mirror_y(layout, near), street_centre_y(layout)
    gutter, crown = layout["gutter_top"], layout["crown_top"]
    depth = gutter - HIDDEN_UNDER_STREET
    xs = sorted(lot_centre_x(layout, k) + layout["lot_width_m"] / 2 for k in range(first, last + 2))
    for xa, xb in zip(xs, xs[1:]):
        da, db = grading.delta(xa), grading.delta(xb)
        for ya, yb, za, zb in ((far, mid, gutter, crown), (mid, near, crown, gutter)):
            builder.face([(xa, ya, za + da), (xb, ya, za + db), (xb, yb, zb + db), (xa, yb, zb + da)], ASPHALT)
    for x, (ya, yb) in ((xs[0], (near, far)), (xs[-1], (far, near))):  # the two ends, facing outward
        d = grading.delta(x)
        builder.face([(x, ya, gutter - depth + d), (x, yb, gutter - depth + d), (x, yb, gutter + d), (x, mid, crown + d),
                      (x, ya, gutter + d)], ASPHALT)


def capped_wall(builder, x0, x1, y0, y1, bottom, top, cap_drop=0.0):
    """A plastered wall with a concrete cap overhanging both faces; cap_drop lowers the cap's top (a rear wall's cap
    overlaps the side walls' caps at their junctions)."""
    builder.box(x0, x1, y0, y1, bottom, top - CAP_HEIGHT, WALL)
    o = CAP_OVERHANG
    if (x1 - x0) >= (y1 - y0):
        builder.box(x0, x1, y0 - o, y1 + o, top - CAP_HEIGHT, top - cap_drop, CONCRETE)
    else:
        builder.box(x0 - o, x1 + o, y0, y1, top - CAP_HEIGHT, top - cap_drop, CONCRETE)


def side_y(wall, direction):
    """A point 0.5 m off a wall's face: direction -1 the low-y side, +1 the high-y side."""
    return wall[0] - 0.5 if direction < 0 else wall[1] + 0.5


def walls(builder, grading):
    layout, terrain = grading.layout, grading.terrain
    t, height = layout["wall_thickness_m"], layout["wall_height_m"]
    first, last = layout["lots"]
    width = layout["lot_width_m"]
    near_rear, far_rear = rear_walls(layout)
    from_y = layout["side_wall_from_y"]
    # side walls on every lot line, this side and across, from the house's front line to the rear wall; between two
    # lots at different levels the wall stands on the lower and is 1.8 m over the higher
    for k in range(first, last + 2):
        x = lot_centre_x(layout, k) + width / 2
        levels = [grading.lot_pad(i) for i in (k - 1, k) if first <= i <= last]
        for y0, y1 in ((from_y, near_rear[0]), (far_rear[1], mirror_y(layout, from_y))):
            capped_wall(builder, x - t / 2, x + t / 2, y0, y1, min(levels) - WALL_FOOTING, max(levels) + height)
    # rear walls: behind each lot, the full wall, its footing under the lower ground beside it; past the last lots a
    # stepped retaining wall only where the graded ground and the ground behind differ
    x0, x1 = lots_x_range(layout)
    blend = layout["blend_m"]
    count = int(math.ceil(blend / REAR_WALL_SEGMENT_M))
    lot_edges = sorted(lot_centre_x(layout, k) + width / 2 for k in range(first, last + 2))
    outer = [x0 - blend + blend * k / count for k in range(count + 1)][:-1] + lot_edges + \
            [x1 + blend * k / count for k in range(1, count + 1)]
    for wall, lot_dir, behind_dir in ((near_rear, -1, 1), (far_rear, 1, -1)):
        y0, y1 = wall
        for xa, xb in zip(outer, outer[1:]):
            xm = (xa + xb) / 2
            if x0 - 1e-6 <= xa and xb <= x1 + 1e-6:
                samples = [terrain.natural(x, y) for x in (xa, xm, xb) for y in (y0 - 1.0, y1 + 1.0)]
                pad = grading.pad(xm)
                capped_wall(builder, xa, xb, y0, y1, min(pad, min(samples)) - WALL_FOOTING, pad + height, REAR_CAP_DROP)
                continue
            front, back = ground_z(grading, xm, side_y(wall, lot_dir)), ground_z(grading, xm, side_y(wall, behind_dir))
            if abs(front - back) < STEP_NEEDS_WALL_M:
                continue
            capped_wall(builder, xa, xb, y0, y1, min(front, back) - WALL_FOOTING, max(front, back) + RETAINING_KERB_M)


def works_mesh(site, grading):
    builder = Builder()
    for lot in lots(site["layout"]):
        lot_works(builder, grading, lot)
    street(builder, grading)
    walls(builder, grading)
    return builder.mesh()


def models(site, terrain):
    grading = Grading(site, terrain)
    built = {"site_ground": ground_mesh(site, grading), "site_works": works_mesh(site, grading)}
    if "far" in site:  # D046: the land and sea around the ground (imported here: site_far imports this module)
        import site_far
        built["site_far"] = site_far.far_mesh(site, grading, site_far.FarTerrain(site))
    if "neighbours" in site:  # D047: copies of this house on the other lots and the existing houses behind
        import site_neighbours
        built.update(site_neighbours.models(site, grading))
    if "street" in site:  # D047 part 2: the poles, wires, street lights' heads and a hydrant
        import site_street
        built.update(site_street.models(site, grading))
    return built


def digest(mesh):
    """SHA-256 of a mesh's geometry (vertices to the millimetre, faces with their materials), so a committed .glb can
    be checked against a fresh build without Blender (scripts/test_site.py)."""
    import hashlib
    text = json.dumps({"v": [[round(c, 3) + 0.0 for c in v] for v in mesh["vertices"]],
                       "f": [[list(f), m] for f, m in mesh["faces"]], "s": mesh["smooth"]}, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def bounds(mesh):
    points = mesh["vertices"]
    return ([min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)])
