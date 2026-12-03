#!/usr/bin/env python3
"""Download the S15 site's 1 m lidar ground (D045) and store it without its coordinates. Run by hand, once, when the
terrain source changes; the build and the tests use the stored files and need no network:

    python3 scripts/fetch_site_terrain.py [--retrieved YYYY-MM-DD]

Reads the owner's pin and the 500 x 500 m window around it (EPSG:32161, metres) from .local/site-pin.json, which is
git-ignored and stays on the owner's Mac: the pin's coordinates never enter the repository. Sends that window to the
public USGS 3DEP elevation service (exportImage, locked to one lidar raster, as the Peñuelas project's
fetch_site_terrain.py does), and writes

- assets/site/terrain-2025.png: 16-bit grey, one 1 m cell per pixel from the window's north-west corner, value =
  (elevation - base_m) / metres_per_unit (scripts/site_detail.py reads it, unfiltered rows only);
- assets/site/terrain-2025.json: the source, the raster, the checksum of the service's answer, the encoding, the pin's
  place in the window in metres from its corner, and the ground at the pin, which becomes the house's grade.

Needs Pillow to read the service's float TIFF.
"""
import argparse
import datetime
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
import site_detail as sd  # noqa: E402

LOCAL = ROOT / ".local/site-pin.json"
SERVICE = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
RASTER = {"id": 59748, "name": "PR_PuertoRicoUSVI_D24", "collected": "2023-12-27 to 2025-03-20", "published": "2026-06-24"}
HEIGHTS, RECORD = "assets/site/terrain-2025.png", "assets/site/terrain-2025.json"
BASE_M, UNIT_M = 50.0, 0.01
PLAUSIBLE_M = (40.0, 250.0)
TIMEOUT_S = 180


def query(window):
    width, height = window["east"] - window["west"], window["north"] - window["south"]
    return {"bbox": f"{window['west']},{window['south']},{window['east']},{window['north']}", "bboxSR": "32161",
            "imageSR": "32161", "size": f"{width},{height}", "format": "tiff", "pixelType": "F32", "noData": "-9999",
            "noDataInterpretation": "esriNoDataMatchAny", "interpolation": "RSP_BilinearInterpolation",
            "compression": "None", "mosaicRule": json.dumps({"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": [RASTER["id"]]}),
            "f": "image"}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--retrieved", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    if not LOCAL.is_file():
        print(f"{LOCAL.relative_to(ROOT)} is missing: it holds the owner's pin and stays on the owner's Mac. Nothing was "
              "fetched.", file=sys.stderr)
        return 1
    local = json.loads(LOCAL.read_text(encoding="utf-8"))
    window, (pin_x, pin_y) = local["window_epsg32161"], local["pin_epsg32161"]
    width, height = window["east"] - window["west"], window["north"] - window["south"]
    payload = urllib.request.urlopen(f"{SERVICE}?{urllib.parse.urlencode(query(window))}", timeout=TIMEOUT_S).read()
    with Image.open(io.BytesIO(payload)) as image:
        if image.size != (width, height) or image.mode != "F":
            raise SystemExit(f"the service sent a {image.mode} image of {image.size}, expected F {(width, height)}")
        flat = getattr(image, "get_flattened_data", None) or image.getdata  # getdata goes in Pillow 14
        heights = list(flat())
    low, high = min(heights), max(heights)
    if low < PLAUSIBLE_M[0] or high > PLAUSIBLE_M[1]:
        raise SystemExit(f"elevations {low:.2f}-{high:.2f} m are missing or implausible; nothing was written")
    values = [round((h - BASE_M) / UNIT_M) for h in heights]
    sd.write_png16(ROOT / HEIGHTS, width, height, values)
    pin = [round(pin_x - window["west"], 2), round(window["north"] - pin_y, 2)]
    record = {
        "source": "USGS 3DEP 1 m lidar DEM (bare earth), public domain",
        "service": SERVICE,
        "raster": RASTER,
        "retrieved": args.retrieved,
        "crs": "EPSG:32161 (NAD83 Puerto Rico and Virgin Islands, metres), north up; the window's coordinates are not "
               "recorded here (.local/site-pin.json on the owner's Mac)",
        "cell_m": 1.0, "columns": width, "rows": height,
        "resampling": "bilinear, by the USGS service, onto 1 m cells",
        "vertical_datum_reported": "NAVD 88 (Puerto Rico's own datum is PRVD02); only height differences are used",
        "encoding": {"png": "16-bit grey, unfiltered rows, row 0 = north", "base_m": BASE_M, "metres_per_unit": UNIT_M},
        "response_bytes": len(payload),
        "response_sha256": hashlib.sha256(payload).hexdigest(),
        "elevation_range_m": [round(low, 2), round(high, 2)],
        "pin_from_northwest_m": pin,
        "pad_elevation_m": round(pad_at_pin(width, height, values, pin), 3),
        "pad_why": "the stored ground at the pin (bilinear between cell centres, as scripts/site_detail.py reads it): the "
                   "house's grade, -0'-8\" (A-3)",
    }
    (ROOT / RECORD).write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {HEIGHTS} ({width} x {height}) and {RECORD}; elevations {low:.2f}-{high:.2f} m, "
          f"ground at the pin {record['pad_elevation_m']} m, response {record['response_sha256'][:16]}")
    return 0


def pad_at_pin(width, height, values, pin):
    """Bilinear between cell centres, as site_detail.Terrain.elevation."""
    fc, fr = pin[0] - 0.5, pin[1] - 0.5
    c0, r0 = int(fc), int(fr)
    tc, tr = fc - c0, fr - r0
    z = lambda r, c: BASE_M + values[r * width + c] * UNIT_M  # noqa: E731
    top = z(r0, c0) + (z(r0, c0 + 1) - z(r0, c0)) * tc
    bottom = z(r0 + 1, c0) + (z(r0 + 1, c0 + 1) - z(r0 + 1, c0)) * tc
    return top + (bottom - top) * tr


if __name__ == "__main__":
    sys.exit(main())
