"""S15 step 3 part 3 (D047): where the five Poly Haven plants stand, pure Python (standard library only), from
unreal/site/plants.json "layout"; scripts/unreal/staging_place.py places them (plants.json is a staging file of its own:
the sub-level L_House_Plants, /Game/House/Plants) and scripts/test_site.py checks them. House metres (site_detail's
frame); every piece is a Poly Haven model, scaled (`scale`) and turned (`facing_deg`, staging_pieces' convention).

- The house's own lot (lot 0): periwinkle in the bed beside the walk, low enough not to hide the front; no tree, no
  shrub (D047).
- The neighbours' lots: front beds as on lot 0 on every other lot (by paint, so neighbours differ) and a Searsia shrub
  in the front lawn beside the driveway on the others; a young jacaranda (scaled to about 6 m) in some back yards. Each
  is placed on its lot as the paving is (site_detail.Lot.place: mirrored on odd lots, turned across the street).
- The empty land: island trees and Searsia scrub scattered from a fixed seed (the same every run) over the 1 m ground
  outside the graded strip and its blend past the street's ends, clear of the existing houses, the cameras and the
  view over the house's rear wall, thinning
  with distance from the lot; a row of grass tufts at the foot of each.

    python3 scripts/site_plants.py --write-pieces   rewrite plants.json's pieces from its layout
"""
import argparse
import json
import math
import random
import sys

import site_detail as sd
import site_neighbours as sn
import staging_pieces as sp

PLANTS = "unreal/site/plants.json"
JACARANDA, ISLAND, SEARSIA, PERIWINKLE, GRASS = (
    "jacaranda_tree", "island_tree_02", "searsia_lucida", "periwinkle_plant", "grass_medium_01")
WHY = {"bed": "D047: periwinkle in a front bed beside the walk", "yard shrub": "D047: a shrub in a neighbour's front lawn",
       "yard tree": "D047: a young jacaranda in a neighbour's back yard",
       "tree": "D047: a dry-forest tree on the empty land", "scrub": "D047: dry scrub on the empty land",
       "grass": "D047: grass tufts at the foot of a tree or shrub"}
ATTEMPTS = 40000  # candidate points tried for the scatter before giving up on its counts


def load(root=sd.ROOT):
    return json.loads((root / PLANTS).read_text(encoding="utf-8"))


def scaled_extent(data, model, scale):
    (x0, y0, z0), (x1, y1, z1) = data["models"][model]["local_extent_m"]
    return (x0 * scale, y0 * scale, z0 * scale), (x1 * scale, y1 * scale, z1 * scale)


def box(data, piece):
    """The plan box (x0, y0, x1, y1) a piece covers."""
    return sp.footprint(scaled_extent(data, piece["model"], piece["scale"]), piece["location_m"], piece["facing_deg"])


def lot_facing(lot, facing):
    """A facing on lot 0 carried to `lot` as Lot.place carries points: mirrored left to right, then, across the
    street, turned 180 degrees."""
    f = 180.0 - facing if lot.mirrored else facing
    f = f + 180.0 if lot.across else f
    return round((f + 180.0) % 360.0 - 180.0, 3) + 0.0


def piece(name, model, location, facing, scale, kind):
    return {"name": name, "model": model, "location_m": [round(v, 3) + 0.0 for v in location],
            "facing_deg": round(facing, 3) + 0.0, "scale": round(scale, 3), "why": WHY[kind]}


# --- the lots ----------------------------------------------------------------------------------------------------
def garden(site, grading, spec):
    """The beds, yard shrubs and yard trees, lot by lot (lot 0's layout carried onto each lot)."""
    layout, out = site["layout"], []
    for lot in sd.lots(layout):
        pad = grading.lot_pad(lot.index)
        side = "across" if lot.across else "this side"
        own = lot.index == 0 and not lot.across
        beds = spec["bed_rows_y"] if own else spec["bed_rows_y"][:spec["neighbour_bed_rows"]]
        if own or sn.paint_index(lot) % 2 == 0:
            for k, y in enumerate(beds, 1):
                x, py = lot.place(layout, spec["bed_x"], y)
                out.append(piece(f"Periwinkle, lot {lot.index} {side}, row {k}", PERIWINKLE, (x, py, pad - spec["bed_sink_m"]),
                                 lot_facing(lot, spec["bed_facing_deg"]), 1.0, "bed"))
        else:
            x, py = lot.place(layout, *spec["yard_shrub_xy"])
            out.append(piece(f"Shrub, lot {lot.index} {side}", SEARSIA, (x, py, pad - spec["shrub_sink_m"]),
                             lot_facing(lot, spec["yard_shrub_facing_deg"]), spec["yard_shrub_scale"], "yard shrub"))
        if not own and (lot.index + (spec["yard_tree_offset_across"] if lot.across else spec["yard_tree_offset"])) \
                % spec["yard_tree_every_lots"] == 0:
            x, py = lot.place(layout, layout["pin_in_house_m"][0], spec["yard_tree_y"])
            out.append(piece(f"Jacaranda, lot {lot.index} {side}", JACARANDA, (x, py, pad - spec["tree_sink_m"]),
                             lot_facing(lot, -90.0), spec["yard_tree_scale"], "yard tree"))
    return out


# --- the empty land ----------------------------------------------------------------------------------------------
def cameras(root=sd.ROOT):
    """The S15 views' camera places in house metres (unreal/lookdev/views.json, Unreal centimetres with Y negated)."""
    views = json.loads((root / "unreal/lookdev/views.json").read_text(encoding="utf-8"))
    return [(s["location"][0] / 100.0, -s["location"][1] / 100.0, s["location"][2] / 100.0) for s in views["spots"]["s15"]]


def distance_to_ring(x, y, ring):
    """Distance from a plan point to a footprint ring; 0 inside it."""
    inside, best = False, math.inf
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return 0.0 if inside else best


def strip_box(site, margin):
    """(x0, x1, y0, y1): the graded strip: the lots, the street and both rear walls, and past the last lots the graded
    blend (where the street's level eases into the land and the rear walls step down), with a margin."""
    layout = site["layout"]
    x0, x1 = sd.lots_x_range(layout)
    (far0, _), (_, near1) = sorted(sd.rear_walls(layout))
    reach = layout["blend_m"] + margin
    return x0 - reach, x1 + reach, far0 - margin, near1 + margin


def reach(data, model, scale):
    """How far a model reaches in plan from its origin, at this scale, whichever way it faces."""
    (x0, y0, _), (x1, y1, _) = scaled_extent(data, model, scale)
    return max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1))


class Ground:
    """Where the scatter may put a plant: on the 1 m ground (a margin from its edge), with the whole plant (its reach)
    clear of the graded strip, the existing houses and the cameras, and, trees and scrub, of the view over the house's
    rear wall."""

    def __init__(self, site, spec, footprints, views):
        xs, ys = sd.ground_lines(site)
        m = spec["ground_margin_m"]
        self.window = (xs[0] + m, xs[-1] - m, ys[0] + m, ys[-1] - m)
        self.strip = strip_box(site, spec["strip_margin_m"])
        self.spec, self.footprints, self.views = spec, footprints, views

    def allows(self, x, y, model, radius):
        wx0, wx1, wy0, wy1 = self.window
        if not (wx0 + radius <= x <= wx1 - radius and wy0 + radius <= y <= wy1 - radius):
            return False
        sx0, sx1, sy0, sy1 = self.strip
        if sx0 - radius <= x <= sx1 + radius and sy0 - radius <= y <= sy1 + radius:
            return False
        if any(math.hypot(x - cx, y - cy) < self.spec["camera_clear_m"] + radius for cx, cy, _ in self.views):
            return False
        vx0, vx1, vy0, vy1 = self.spec["rear_view_clear"]
        if model != GRASS and vx0 - radius <= x <= vx1 + radius and vy0 - radius <= y <= vy1 + radius:
            return False
        return all(distance_to_ring(x, y, ring) >= self.spec["house_clear_m"] + radius for ring in self.footprints)


def slope(grading, x, y, step=1.5):
    z = lambda px, py: sd.ground_z(grading, px, py)  # noqa: E731
    return max(abs(z(x + step, y) - z(x - step, y)), abs(z(x, y + step) - z(x, y - step))) / (2 * step)


def scatter(site, grading, data, footprints, views):
    """Island trees and scrub on the empty land, each with a row of grass at its foot, from a fixed seed."""
    spec = data["layout"]["scatter"]
    rng = random.Random(spec["seed"])
    pin_x, pin_y = site["layout"]["pin_in_house_m"]
    ground = Ground(site, spec, footprints, views)
    (x_low, x_high, y_low, y_high) = ground.window
    grass_reach = reach(data, GRASS, 1.0)
    wanted = {ISLAND: spec["trees"]["count"], SEARSIA: spec["scrub"]["count"]}
    placed, out = [], []
    for _ in range(ATTEMPTS):
        if all(len([p for p in placed if p[2] == m]) >= n for m, n in wanted.items()):
            break
        model = ISLAND if rng.random() < 0.5 else SEARSIA
        x, y = rng.uniform(x_low, x_high), rng.uniform(y_low, y_high)
        facing, roll = rng.uniform(-180.0, 180.0), rng.random()
        kind = spec["trees"] if model == ISLAND else spec["scrub"]
        scale = kind["scale"][0] + (kind["scale"][1] - kind["scale"][0]) * rng.random()
        grass_angle, grass_distance, grass_facing = rng.uniform(0, 2 * math.pi), rng.uniform(1.5, 3.0), rng.uniform(-180.0, 180.0)
        if len([p for p in placed if p[2] == model]) >= wanted[model]:
            continue
        distance = math.hypot(x - pin_x, y - pin_y)
        if roll > min(1.0, max(spec["far_density"], math.exp(-(distance - spec["full_density_m"]) / spec["thinning_m"]))):
            continue
        if not ground.allows(x, y, model, reach(data, model, scale)) or slope(grading, x, y) > spec["max_slope"]:
            continue
        if any(math.hypot(x - px, y - py) < spec["spacing_m"] for px, py, _ in placed):
            continue
        gx, gy = x + grass_distance * math.cos(grass_angle), y + grass_distance * math.sin(grass_angle)
        if not ground.allows(gx, gy, GRASS, grass_reach) or slope(grading, gx, gy) > spec["max_slope"]:
            continue
        placed.append((x, y, model))
        n = len([p for p in placed if p[2] == model])
        name = "Tree" if model == ISLAND else "Scrub"
        out.append(piece(f"{name} {n}", model, (x, y, sd.ground_z(grading, x, y) - kind["sink_m"]), facing, scale,
                         "tree" if model == ISLAND else "scrub"))
        out.append(piece(f"Grass at {name.lower()} {n}", GRASS, (gx, gy, sd.ground_z(grading, gx, gy) - spec["grass_sink_m"]),
                         grass_facing, 1.0, "grass"))
    short = {m: wanted[m] - len([p for p in placed if p[2] == m]) for m in wanted}
    if any(short.values()):
        raise ValueError(f"the scatter found room for too few plants after {ATTEMPTS} tries: short by {short}")
    return out


def pieces(site, grading, data, root=sd.ROOT):
    spec = data["layout"]
    footprints = json.loads((root / site["neighbours"]["existing"]).read_text(encoding="utf-8"))["footprints"]
    return garden(site, grading, spec["garden"]) + scatter(site, grading, data, footprints, cameras(root))


def write_pieces(root=sd.ROOT):
    site = sd.load_site(root)
    grading = sd.Grading(site, sd.Terrain(site, root))
    return len(sd.rewrite_list(root / PLANTS, "pieces", pieces(site, grading, load(root), root)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-pieces", action="store_true", help="rewrite plants.json's pieces")
    if not parser.parse_args().write_pieces:
        parser.print_help()
        sys.exit(2)
    print(f"{PLANTS}: {write_pieces()} plants written")
