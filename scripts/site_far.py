"""S15 site's far land and sea (D046), so the ground no longer ends 220 m from the lot. Pure Python (standard library
only), used by site_detail.models() and so by scripts/site_build.py and scripts/test_site.py.

The model `site_far` holds three parts, in house metres (site_detail's frames):

- the far land: square rings around the 440 m ground, out to far.half_size_m, from the 20 m heights
  (assets/site/terrain-far.*, scripts/fetch_site_far.py). The first ring is the ground's own outer edge, vertex for
  vertex, so the two meshes meet without a crack; each next ring lies near_step_m out near the ground and growth times
  its distance out farther away, with points as far apart along it, and neighbouring rings are joined by a zipper of
  triangles, so rings of any point count close. The two surveys differ: the far heights are shifted by their median
  difference from the 1 m heights along that edge, and each ring also takes the local difference at the same place
  along the edge, fading to nothing over join_blend_m, so the far land meets the ground exactly and leans into it
  gently;
- a skirt: the outer edge carried out to skirt_half_size_m, so no view reaches the end of the land. Its heights are
  the edge's, averaged along it (skirt_smooth_points either side: first a little, by skirt_drop_m out, then more, at
  the far end), so ridges and valleys do not run out as streaks; and they sink smoothly to the sea floor where the
  land stands less than skirt_coast_m above the sea (the shore and the coastal plain), so no strip of land runs
  across the sea to the horizon;
- the sea: one flat quad at sea level under it all; the sea's cells lie at sea_floor_m, under it, so the shore is
  wherever the land meets sea level.

UVs: far.uv_m metres per UV unit (scripts/site_build.py), so its own look-dev instance never sees UVs in the hundreds
of thousands.
"""
import bisect
import json
import math

import site_detail as sd

FAR_GROUND, SEA = "Site far ground", "Site sea"


class FarTerrain:
    """The committed 20 m heights, sampled in house coordinates (bilinear between cell centres; sea cells at
    far.sea_floor_m)."""

    def __init__(self, site, root=sd.ROOT):
        spec = site["far"]
        record = json.loads((root / spec["record"]).read_text(encoding="utf-8"))
        self.width, self.height, self.values = sd.read_png16(root / spec["heights"])
        if (self.width, self.height) != (record["columns"], record["rows"]):
            raise ValueError("the far heights and their record disagree on the grid size")
        encoding = record["encoding"]
        self.base, self.unit, self.sea_value = encoding["base_m"], encoding["metres_per_unit"], encoding["sea_value"]
        self.cell = record["cell_m"]
        self.pin_east, self.pin_south = record["pin_from_northwest_m"]
        self.sea_floor = spec["sea_floor_m"]
        layout = site["layout"]
        self.pin_x, self.pin_y = layout["pin_in_house_m"]
        bearing = math.radians(layout["grid_bearing_deg"])
        self.cos, self.sin = math.cos(bearing), math.sin(bearing)

    def window_point(self, x, y):
        """(metres east, metres south) of a house point from the far square's north-west corner."""
        a, c = self.pin_x - x, self.pin_y - y
        east, north = a * self.cos + c * self.sin, -a * self.sin + c * self.cos
        return self.pin_east + east, self.pin_south - north

    def cell_elevation(self, row, column):
        value = self.values[row * self.width + column]
        return self.sea_floor if value == self.sea_value else self.base + value * self.unit

    def elevation(self, x, y):
        east, south = self.window_point(x, y)
        fc, fr = east / self.cell - 0.5, south / self.cell - 0.5
        c0, r0 = int(math.floor(fc)), int(math.floor(fr))
        if not (0 <= c0 < self.width - 1 and 0 <= r0 < self.height - 1):
            raise ValueError(f"house point ({x:.0f}, {y:.0f}) lies outside the far heights")
        tc, tr = fc - c0, fr - r0
        z00, z01 = self.cell_elevation(r0, c0), self.cell_elevation(r0, c0 + 1)
        z10, z11 = self.cell_elevation(r0 + 1, c0), self.cell_elevation(r0 + 1, c0 + 1)
        top, bottom = z00 + (z01 - z00) * tc, z10 + (z11 - z10) * tc
        return top + (bottom - top) * tr


def edge_ring(site):
    """The ground's outer edge as (x, y, t), counter-clockwise from above from its (-x, -y) corner; t in [0, 1) is the
    distance along the edge over its length, each side a quarter (the ground is square)."""
    xs, ys = sd.ground_lines(site)
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]
    width, depth = x1 - x0, y1 - y0
    ring = [(x, y0, (x - x0) / width / 4) for x in xs[:-1]]
    ring += [(x1, y, 0.25 + (y - y0) / depth / 4) for y in ys[:-1]]
    ring += [(x, y1, 0.5 + (x1 - x) / width / 4) for x in reversed(xs[1:])]
    ring += [(x0, y, 0.75 + (y1 - y) / depth / 4) for y in reversed(ys[1:])]
    return ring


def square_ring(centre, half, spacing):
    """Points on the square of this half-size, as (x, y, t), the corners included, about `spacing` apart."""
    cx, cy = centre
    per_side = max(1, round(2 * half / spacing))
    corners = [(cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half)]
    ring = []
    for side in range(4):
        (ax, ay), (bx, by) = corners[side], corners[(side + 1) % 4]
        for k in range(per_side):
            f = k / per_side
            ring.append((ax + (bx - ax) * f, ay + (by - ay) * f, (side + f) / 4))
    return ring


def ring_sizes(near_half, spec):
    """Half-sizes of the rings after the ground's edge: near_step_m apart, then growth times their size."""
    sizes, size = [], near_half
    while size < spec["half_size_m"] - 1e-6:
        size = min(spec["half_size_m"], size + max(spec["near_step_m"], spec["growth"] * size))
        sizes.append(size)
    return sizes


def zipper(inner, outer):
    """Triangles joining two closed rings of (index, t), counter-clockwise from above: each step takes the next point
    of whichever ring comes first along t, so every edge of both rings is used exactly once and no crack opens."""
    triangles, i, j = [], 0, 0
    n_in, n_out = len(inner), len(outer)
    while i < n_in or j < n_out:
        next_in = inner[i + 1][1] if i + 1 < n_in else 1.0
        next_out = outer[j + 1][1] if j + 1 < n_out else 1.0
        a, b = inner[i % n_in][0], outer[j % n_out][0]
        if i < n_in and (j >= n_out or next_in <= next_out):
            triangles.append((a, b, inner[(i + 1) % n_in][0]))
            i += 1
        else:
            triangles.append((a, b, outer[(j + 1) % n_out][0]))
            j += 1
    return triangles


def edge_gaps(grading, far, edge):
    """(1 m ground - far land) in metres at each point of the ground's edge, in the edge's order."""
    terrain = grading.terrain
    return [sd.ground_z(grading, x, y) - (far.elevation(x, y) - terrain.pad + terrain.grade) for x, y, _ in edge]


def median(values):
    ordered, middle = sorted(values), len(values) // 2
    return ordered[middle] if len(values) % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def gap_along(edge, gaps, t):
    """The edge's gap at t, linear between its points, the edge closed."""
    ts = [p[2] for p in edge]
    k = bisect.bisect_right(ts, t) - 1
    t0, g0 = ts[k], gaps[k]
    t1, g1 = (ts[k + 1], gaps[k + 1]) if k + 1 < len(ts) else (1.0, gaps[0])
    return g0 + (g1 - g0) * (t - t0) / (t1 - t0)


def skirt_heights(edge_z, points_either_side, sea_z, sea_floor_z, coast_m):
    """The skirt ring's heights from the edge's: averaged along the closed edge, then sunk towards the sea floor where
    low (smoothstep over coast_m above the sea, so neighbours never jump between land and sea floor)."""
    count, heights = len(edge_z), []
    for k in range(count):
        near = [edge_z[(k + d) % count] for d in range(-points_either_side, points_either_side + 1)]
        z = sum(near) / len(near)
        heights.append(sea_floor_z + (z - sea_floor_z) * sd.smoothstep((z - sea_z) / coast_m))
    return heights


def far_mesh(site, grading, far):
    spec, layout, terrain = site["far"], site["layout"], grading.terrain
    centre = tuple(layout["pin_in_house_m"])
    near_half = site["terrain"]["half_size_m"]
    edge = edge_ring(site)
    gaps = edge_gaps(grading, far, edge)
    shift = median(gaps)
    vertices, faces = [], []

    def add(ring, height):
        start = len(vertices)
        vertices.extend((x, y, height(x, y, t)) for x, y, t in ring)
        return [(start + k, t) for k, (_, _, t) in enumerate(ring)]

    previous = add(edge, lambda x, y, t: sd.ground_z(grading, x, y))  # the ground's own edge heights, exactly
    for size in ring_sizes(near_half, spec):
        fade = 1.0 - sd.smoothstep((size - near_half) / spec["join_blend_m"])

        def land(x, y, t, fade=fade):
            local = shift + (gap_along(edge, gaps, t) - shift) * fade
            return far.elevation(x, y) - terrain.pad + terrain.grade + local
        ring = add(square_ring(centre, size, max(spec["near_step_m"], spec["growth"] * size)), land)
        faces += [(tri, FAR_GROUND) for tri in zipper(previous, ring)]
        previous = ring
    skirt = spec["skirt_half_size_m"] / spec["half_size_m"]
    sea_z = 0.0 - terrain.pad + terrain.grade + shift
    sea_floor_z = sea_z + spec["sea_floor_m"]
    edge_points = [vertices[index] for index, _ in previous]
    count = len(previous)
    inner = [index for index, _ in previous]
    scales = ((spec["half_size_m"] + spec["skirt_drop_m"]) / spec["half_size_m"], skirt)
    for scale, either_side in zip(scales, spec["skirt_smooth_points"]):
        start = len(vertices)
        heights = skirt_heights([z for _, _, z in edge_points], either_side, sea_z, sea_floor_z, spec["skirt_coast_m"])
        for (x, y, _), far_z in zip(edge_points, heights):
            vertices.append((centre[0] + (x - centre[0]) * scale, centre[1] + (y - centre[1]) * scale, far_z))
        for k in range(count):
            a, b = inner[k], inner[(k + 1) % count]
            faces.append(((a, start + k, start + (k + 1) % count, b), FAR_GROUND))
        inner = list(range(start, start + count))
    half = spec["skirt_half_size_m"]
    start = len(vertices)
    vertices += [(centre[0] + dx * half, centre[1] + dy * half, sea_z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces.append(((start, start + 1, start + 2, start + 3), SEA))
    return {"vertices": vertices, "faces": faces, "smooth": True, "uv_m": spec["uv_m"], "join_offset_m": shift,
            "sea_z": sea_z}
