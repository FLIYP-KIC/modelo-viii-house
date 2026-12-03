#!/usr/bin/env python3
"""Download the S15 site's far land (D046): the same USGS lidar as scripts/fetch_site_terrain.py, at 20 m cells, about
10 km out on every side, so the ground no longer ends 220 m from the lot. Run by hand, once; the build and the tests
use the stored files and need no network:

    python3 scripts/fetch_site_far.py [--retrieved YYYY-MM-DD]

Reads the owner's pin (EPSG:32161, metres) from the git-ignored .local/site-pin.json, sends the square of HALF_M around
it to the USGS 3DEP elevation service (exportImage with the service's own choice of source: the 1 m lidar raster of
scripts/fetch_site_terrain.py is not drawn at 20 m cells, and locking it returns an empty image) and writes

- assets/site/terrain-far.png: 16-bit grey, one 20 m cell per pixel from the square's north-west corner; value 0 is the
  sea, any other value v is the elevation BASE_M + v * UNIT_M (scripts/site_far.py reads it);
- assets/site/terrain-far.json: the source, the checksum of the service's answer, the encoding, the pin's place in the
  square in metres from its corner, and what was found: the sea's share and the highest land on the shore.

The sea is every cell without a height (or at most SEA_MAX_M high) that joins the square's edge through such cells;
cells without a height inside the land (ponds, gaps) take their neighbours' mean. Stops without writing if the land is
implausible or the shore is high (a gap in the survey taken for the sea). Needs Pillow to read the service's float TIFF.
"""
import argparse
import datetime
from collections import deque
import hashlib
import io
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_site_terrain as near  # noqa: E402  (the service, the raster, the pin file)
import site_detail as sd  # noqa: E402

HEIGHTS, RECORD = "assets/site/terrain-far.png", "assets/site/terrain-far.json"
CELL_M = 20.0
HALF_M = 10770.0         # covers the far ring (site.json far.half_size_m 9500) turned 8 degrees, plus two cells
BASE_M, UNIT_M = -20.0, 0.05
SEA, NO_DATA = 0, -9999.0
SEA_MAX_M = 0.2          # hydro-flattened water at the shore counts as sea when it joins the edge
SHORE_MAX_M = 15.0       # land next to the sea higher than this means a survey gap was taken for the sea
PLAUSIBLE_M = (-5.0, 1500.0)
MAX_RESPONSE_BYTES = 5_000_000  # the owner's approval: one download of at most 5 MB


def window(pin_x, pin_y):
    return {"west": pin_x - HALF_M, "south": pin_y - HALF_M, "east": pin_x + HALF_M, "north": pin_y + HALF_M}


def query(square, cells):
    q = near.query({k: round(v, 2) for k, v in square.items()})
    q["size"] = f"{cells},{cells}"
    del q["mosaicRule"]  # the best source the service draws at 20 m cells
    q["compression"] = "LZ77"  # uncompressed, the tiled answer is about 5.3 MB, over the approved 5 MB
    return q


def classify(heights, cells):
    """(sea flags, heights with inland gaps filled): sea joins the square's edge through cells without a height."""
    def low(i):
        h = heights[i]
        return h is None or h <= SEA_MAX_M
    sea, queue = [False] * len(heights), deque()
    for i in range(len(heights)):
        r, c = divmod(i, cells)
        if (r in (0, cells - 1) or c in (0, cells - 1)) and low(i):
            sea[i] = True
            queue.append(i)
    while queue:
        r, c = divmod(queue.popleft(), cells)
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            j = rr * cells + cc
            if 0 <= rr < cells and 0 <= cc < cells and not sea[j] and low(j):
                sea[j] = True
                queue.append(j)
    filled = list(heights)
    gaps = [i for i, h in enumerate(heights) if h is None and not sea[i]]
    for _ in range(cells):  # grow the land into each inland gap, one ring of cells per pass
        if not gaps:
            break
        still = []
        for i in gaps:
            r, c = divmod(i, cells)
            around = [filled[rr * cells + cc] for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                      if 0 <= rr < cells and 0 <= cc < cells and not sea[rr * cells + cc] and filled[rr * cells + cc] is not None]
            if around:
                filled[i] = sum(around) / len(around)
            else:
                still.append(i)
        gaps = still
    if gaps:
        raise SystemExit(f"{len(gaps)} inland cells have no height and no land around them; nothing was written")
    return sea, filled


def shore_height(sea, filled, cells):
    shore = [filled[i] for i in range(len(filled)) if not sea[i] and any(
        0 <= rr < cells and 0 <= cc < cells and sea[rr * cells + cc]
        for r, c in [divmod(i, cells)] for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)))]
    return max(shore) if shore else None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--retrieved", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    if not near.LOCAL.is_file():
        print(f"{near.LOCAL.relative_to(ROOT)} is missing: it holds the owner's pin and stays on the owner's Mac. Nothing "
              "was fetched.", file=sys.stderr)
        return 1
    pin_x, pin_y = json.loads(near.LOCAL.read_text(encoding="utf-8"))["pin_epsg32161"]
    cells = round(2 * HALF_M / CELL_M)
    square = window(pin_x, pin_y)
    with urllib.request.urlopen(f"{near.SERVICE}?{urllib.parse.urlencode(query(square, cells))}",
                                timeout=near.TIMEOUT_S) as answer:
        payload = answer.read(MAX_RESPONSE_BYTES + 1)
    if len(payload) > MAX_RESPONSE_BYTES:
        raise SystemExit(f"the service's answer is over {MAX_RESPONSE_BYTES} bytes, more than the owner approved; "
                         "nothing was written")
    try:
        with Image.open(io.BytesIO(payload)) as image:
            if image.size != (cells, cells) or image.mode != "F":
                raise SystemExit(f"the service sent a {image.mode} image of {image.size}, expected F {(cells, cells)}")
            flat = getattr(image, "get_flattened_data", None) or image.getdata  # getdata goes in Pillow 14
            heights = [None if h <= NO_DATA + 1 or h != h else h for h in flat()]
    except OSError as error:  # keep the answer (git-ignored work/) to see what the service sent
        kept = ROOT / "work/fetch-site-far-answer.tiff"
        kept.parent.mkdir(exist_ok=True)
        kept.write_bytes(payload)
        raise SystemExit(f"the service's answer ({len(payload):,} bytes) is not a whole image ({error}); kept in "
                         f"{kept.relative_to(ROOT)}; nothing was written") from error
    sea, filled = classify(heights, cells)
    land = [h for h, s in zip(filled, sea) if not s]
    if not land or min(land) < PLAUSIBLE_M[0] or max(land) > PLAUSIBLE_M[1]:
        raise SystemExit("the land's heights are missing or implausible; nothing was written")
    shore = shore_height(sea, filled, cells)
    if shore is not None and shore > SHORE_MAX_M:
        raise SystemExit(f"land {shore:.1f} m high touches the 'sea': a gap in the survey, not the sea; nothing was written")
    values = [SEA if s else max(1, min(65535, round((h - BASE_M) / UNIT_M))) for h, s in zip(filled, sea)]
    sd.write_png16(ROOT / HEIGHTS, cells, cells, values)
    record = {
        "source": "USGS 3DEP bare-earth DEM, public domain: the service's best source at 20 m cells (its default "
                  "mosaic; the 1 m lidar raster of terrain-2025 is not drawn at this cell size)",
        "service": near.SERVICE,
        "raster": "the service's default mosaic (not locked)",
        "joins_the_1m_heights": "scripts/site_far.py measures the height difference to the 1 m heights along their "
                                "joint and removes it",
        "retrieved": args.retrieved,
        "crs": "EPSG:32161 (NAD83 Puerto Rico and Virgin Islands, metres), north up; the square's coordinates are not "
               "recorded here (.local/site-pin.json on the owner's Mac)",
        "cell_m": CELL_M, "columns": cells, "rows": cells,
        "resampling": "bilinear, by the USGS service, onto 20 m cells",
        "vertical_datum_reported": "as the service reports its DEMs; only height differences are used, and the far land is "
                                   "shifted to meet the 1 m heights at their joint",
        "encoding": {"png": "16-bit grey, unfiltered rows, row 0 = north", "sea_value": SEA, "base_m": BASE_M,
                     "metres_per_unit": UNIT_M},
        "sea_rule": f"no height, or at most {SEA_MAX_M} m, and joined to the square's edge; inland cells without a "
                    "height take their neighbours' mean",
        "response_bytes": len(payload),
        "response_sha256": hashlib.sha256(payload).hexdigest(),
        "land_range_m": [round(min(land), 2), round(max(land), 2)],
        "sea_share": round(sum(sea) / len(sea), 4),
        "highest_shore_m": None if shore is None else round(shore, 2),
        "inland_cells_filled": sum(1 for h, s in zip(heights, sea) if h is None and not s),
        "pin_from_northwest_m": [HALF_M, HALF_M],
    }
    (ROOT / RECORD).write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {HEIGHTS} ({cells} x {cells}) and {RECORD}; land {record['land_range_m'][0]}-{record['land_range_m'][1]} m, "
          f"sea {record['sea_share']:.1%}, highest shore {record['highest_shore_m']} m, {record['inland_cells_filled']} "
          f"inland cells filled, response {len(payload):,} bytes {record['response_sha256'][:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
