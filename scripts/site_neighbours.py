"""S15 step 3's neighbours (D047), pure Python (standard library only), used by site_detail.models() and so by
scripts/site_build.py and scripts/test_site.py, in house metres:

- `site_house_copy` and `site_house_copy_mirrored`: this house's outside (assets/site/house-shell.json, from the master
  by scripts/run_house_shell.py) where the house stands, and mirrored left to right about the lot's centre line (a
  mirror reverses the faces' winding, so they are reversed back). The house's materials become the neighbours' slots
  (NEIGHBOUR_SLOTS): the plaster is "Neighbour paint", the glass an opaque dark glass (the copies have no rooms behind
  it), and the one interior door the outside groups hold (the storage closet's pale oak) is left out. Unreal places
  them on the 29 other lots as site.json pieces (`placements`): the same move as the lots' paving
  (site_detail.Lot.place), so each carport meets its driveway, each at its lot's level, with one of four paints. Two
  small models placed 29 times keep the repository and Unreal's memory light (all 29 copies in one model: 42 MB);
- `site_existing`: the existing houses behind the lot (assets/site/existing-houses.json, OpenStreetMap footprints in
  house metres): plain blocks with flat roofs, from existing_sink_m below the lowest ground under each footprint to
  existing_height_m above the highest (two storeys assumed), painted by the four paints in turn.

    python3 scripts/site_neighbours.py --write-pieces   rewrite site.json's house-copy pieces from the layout
"""
import argparse
import json
import sys

import site_detail as sd

COPY, MIRRORED, EXISTING = "site_house_copy", "site_house_copy_mirrored", "site_existing"
PAINT = "Neighbour paint"
PAINTS = tuple(f"{PAINT} {k}" for k in range(1, 5))
PLASTER, DROPPED = "Warm white plaster", "Interior pale oak"
NEIGHBOUR_SLOTS = {PLASTER: PAINT, "Polished concrete floor": "Neighbour floor concrete",
                   "Light limestone floor": "Neighbour floor tile", "Concrete": "Neighbour concrete",
                   "Tour | Brushed chrome": "Neighbour metal", "Facade tile - provisional finish": "Neighbour tile",
                   "Roof waterproofing": "Neighbour roof", "Clear blue-green architectural glass": "Neighbour glass",
                   "Dark bronze aluminum": "Neighbour frame"}
ROOF = NEIGHBOUR_SLOTS["Roof waterproofing"]
PIECE_PREFIX = "House copy, lot "
PREVIEW = {PAINT: (0.78, 0.76, 0.72, 1.0), PAINTS[0]: (0.78, 0.76, 0.72, 1.0), PAINTS[1]: (0.60, 0.52, 0.40, 1.0),
           PAINTS[2]: (0.52, 0.53, 0.52, 1.0), PAINTS[3]: (0.72, 0.62, 0.38, 1.0),
           "Neighbour floor concrete": (0.5, 0.5, 0.5, 1.0), "Neighbour floor tile": (0.8, 0.78, 0.74, 1.0),
           "Neighbour concrete": (0.45, 0.44, 0.42, 1.0), "Neighbour metal": (0.6, 0.6, 0.6, 1.0),
           "Neighbour tile": (0.6, 0.58, 0.55, 1.0), ROOF: (0.8, 0.8, 0.78, 1.0),
           "Neighbour glass": (0.03, 0.035, 0.04, 1.0), "Neighbour frame": (0.1, 0.08, 0.06, 1.0)}


def load(site, key, root=sd.ROOT):
    return json.loads((root / site["neighbours"][key]).read_text(encoding="utf-8"))


def paint_index(lot):
    """Neighbouring lots differ, and a lot across the street differs from the one opposite."""
    return (lot.index + (2 if lot.across else 0)) % len(PAINTS)


def copies(layout):
    """Every lot but the house's own (lot 0 on this side)."""
    return [lot for lot in sd.lots(layout) if lot.index != 0 or lot.across]


def shell_mesh(shell, mirrored_about=None):
    """The shell as a mesh with the neighbours' slots, without the dropped material; mirrored left to right about
    x = mirrored_about if given. An unknown material stops the build, so a change in the master is seen, not guessed."""
    names = shell["materials"]
    unknown = sorted(set(names) - set(NEIGHBOUR_SLOTS) - {DROPPED})
    if unknown:
        raise ValueError(f"house-shell.json has materials the neighbours do not map: {unknown}")
    kept = [(f[1:], NEIGHBOUR_SLOTS[names[f[0]]]) for f in shell["faces"] if names[f[0]] != DROPPED]
    used = sorted({i for indices, _ in kept for i in indices})
    remap = {old: new for new, old in enumerate(used)}
    vertices = [tuple(shell["vertices"][i]) for i in used]
    faces = [tuple(remap[i] for i in indices) for indices, _ in kept]
    if mirrored_about is not None:
        vertices = [(round(2 * mirrored_about - x, 3) + 0.0, y, z) for x, y, z in vertices]
        faces = [tuple(reversed(f)) for f in faces]
    return {"vertices": vertices, "faces": [(f, m) for f, (_, m) in zip(faces, kept)], "smooth": False}


def placements(site, grading):
    """One site.json piece per copy. A model built where the house stands is moved onto lot i by a shift along the
    street (and, across it, a half turn about the origin and a shift to the far side), as Lot.place moves the paving:
    this side, (x, y) -> (x + c - pin_x, y); across, (x, y) -> (c + pin_x - x, 2 y_c - y), with c the lot's centre
    line and y_c the street's centre line. facing_deg -90 leaves a built model unturned (staging_pieces.plan_rotation)."""
    layout, spec = site["layout"], site["neighbours"]
    pin_x, centre_y = layout["pin_in_house_m"][0], sd.street_centre_y(layout)
    out = []
    for lot in copies(layout):
        c, dz = sd.lot_centre_x(layout, lot.index), grading.lot_delta(lot.index)
        location = (c + pin_x, 2 * centre_y, dz) if lot.across else (c - pin_x, 0.0, dz)
        side = "across the street" if lot.across else "this side"
        out.append({"name": f"{PIECE_PREFIX}{lot.index} {side}", "model": MIRRORED if lot.mirrored else COPY,
                    "location_m": [round(v, 3) + 0.0 for v in location], "facing_deg": 90 if lot.across else -90,
                    "materials": {PAINT: spec["paints"][paint_index(lot)]},
                    "why": "D047: a copy of this house on a lot of the new street (scripts/site_neighbours.py)"})
    return out


def existing_mesh(site, grading, existing):
    spec = site["neighbours"]
    vertices, faces = [], []
    for k, ring in enumerate(existing["footprints"]):
        ground = [sd.ground_z(grading, x, y) for x, y in ring]
        bottom, top = min(ground) - spec["existing_sink_m"], max(ground) + spec["existing_height_m"]
        start, n = len(vertices), len(ring)
        vertices.extend((x, y, bottom) for x, y in ring)
        vertices.extend((x, y, top) for x, y in ring)
        colour = PAINTS[k % len(PAINTS)]
        for i in range(n):  # the ring is counter-clockwise from above, so each wall faces out
            j = (i + 1) % n
            faces.append(((start + i, start + j, start + n + j, start + n + i), colour))
        faces.append((tuple(start + n + i for i in range(n)), ROOF))
    return {"vertices": vertices, "faces": faces, "smooth": False}


def models(site, grading):
    shell = load(site, "shell")
    return {COPY: shell_mesh(shell), MIRRORED: shell_mesh(shell, site["layout"]["pin_in_house_m"][0]),
            EXISTING: existing_mesh(site, grading, load(site, "existing"))}


def write_pieces(root=sd.ROOT):
    """Replace site.json's house-copy pieces with placements(); every other piece and value stays as it is."""
    path = root / sd.SITE
    text = path.read_text(encoding="utf-8")
    site = json.loads(text)
    grading = sd.Grading(site, sd.Terrain(site, root))
    kept = [p for p in site["pieces"] if not p["name"].startswith(PIECE_PREFIX)]
    pieces = kept + placements(site, grading)
    start = text.index(' "pieces": [\n')
    end = text.index("\n ],", start)
    new = text[:start] + ' "pieces": [\n  ' + ",\n  ".join(json.dumps(p, ensure_ascii=False) for p in pieces) + text[end:]
    if json.loads(new) != {**site, "pieces": pieces}:  # the file's layout was not the one this edit expects
        raise ValueError(f"{sd.SITE}: rewriting its pieces would change more than the pieces; nothing was written")
    sd.write_text_whole(path, new)
    return len(pieces) - len(kept)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-pieces", action="store_true", help="rewrite site.json's house-copy pieces")
    if not parser.parse_args().write_pieces:
        parser.print_help()
        sys.exit(2)
    print(f"site.json: {write_pieces()} house-copy pieces written")
