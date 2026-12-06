#!/usr/bin/env python3
"""Write the nine S16 paintings' textures (D051-D053) from the checked downloads. Needs Pillow and NumPy; run it with
Python's isolated mode, as for any script that reads downloads:

    python3 -I scripts/art_textures.py [--folder ~/Tools/quarantine/2026-12-04-s16-wall-art]

For each painting in staging_art.ART it checks the download's SHA-256 against evidence/v3/s16-art/art-downloads.json,
then:
- a rectangular painting: trims it (L'Etudiant: 40/12/40/30 px of its frame), crops the middle to the canvas's
  proportions (staging_art.canvas: the mat's window plus 5 mm under the mat) and resizes it;
- a round plate (1 and 6, D053): finds the plate's edge against the museum's pale mount along rays from the
  download record's centre, fits an ellipse to it (least squares, one pass dropping outliers) and maps that ellipse
  to a circle without turning the picture, so the photo's slight obliquity goes; the rim lands just outside the
  round window (staging_art.WINDOW_INSET).
Textures are sRGB JPEGs (quality 92, no chroma subsampling), 2048 px on the long side and a power of two on the short
side, in <folder>/textures/<model>/<model>_basecolor.jpg, outside Git (D013). The record, with each texture's
SHA-256 and linear mean (materials.json's texture sets) and the Pillow and NumPy versions (a JPEG's bytes depend on
them), is evidence/v3/s16-art/art-textures.json. All nine are made in memory first: if one fails, no file is written.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import sys

import numpy as np
import PIL
from PIL import Image, ImageCms, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import staging_art  # noqa: E402

DOWNLOADS = "evidence/v3/s16-art/art-downloads.json"
RECORD = "evidence/v3/s16-art/art-textures.json"
FOLDER = "~/Tools/quarantine/2026-12-04-s16-wall-art"
LONG_SIDE = 2048
JPEG = {"quality": 92, "subsampling": 0, "optimize": True}
RAY_STEP_DEG = 1.0
EDGE_RUN_PX = 6          # pixels in a row unlike the mount that mark the plate's edge
MIN_EDGE_SHARE = 0.5     # of the rays must find the edge, and
MIN_KEPT_SHARE = 0.7     # of those points must survive the outlier pass, or the fit is refused
FIT_LIMITS = staging_art.PLATE_FIT_LIMITS


def checked_source(folder, art, downloads):
    """(the download's bytes, its record row): read once, so the bytes opened are the bytes checked."""
    row = next((r for r in downloads["files"] if r["file"] == art.source), None)
    path = folder / art.source
    data = path.read_bytes() if path.is_file() else b""
    if row is None or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise RuntimeError(f"{path} is missing or differs from its checked download ({DOWNLOADS}); nothing was written")
    return data, row


def load_rgb(data, name):
    """The photo upright, as sRGB: an 8-bit RGB (or grey) JPEG whose embedded profile, if any, is sRGB (L'Etudiant's
    is; the others carry none, and Commons' JPEGs without one are sRGB). Anything else stops."""
    image = Image.open(io.BytesIO(data))
    if image.format != "JPEG" or image.mode not in ("RGB", "L"):
        raise RuntimeError(f"{name}: a {image.format} in mode {image.mode}, not an 8-bit RGB JPEG; nothing was written")
    profile = image.info.get("icc_profile")
    if profile:
        try:
            description = ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(profile))).strip()
        except (OSError, ImageCms.PyCMSError) as error:
            raise RuntimeError(f"{name}: its colour profile cannot be read ({error}); nothing was written") from error
        if "sRGB" not in description:
            raise RuntimeError(f"{name}: colour profile {description!r} is not sRGB; convert it first")
    return ImageOps.exif_transpose(image).convert("RGB")


def power_of_two_size(aspect):
    """(width, height): LONG_SIDE on the long side; the short side the power of two nearest its true length."""
    long_side, short = LONG_SIDE, LONG_SIDE / max(aspect, 1 / aspect)
    short_side = 2 ** round(math.log2(short))
    return (long_side, short_side) if aspect >= 1 else (short_side, long_side)


def rectangle_texture(image, art):
    left, top, right, bottom = art.trim_px
    x0, y0, x1, y1 = left, top, image.width - right, image.height - bottom
    width_m, height_m = staging_art.canvas(art)
    aspect = width_m / height_m
    if (x1 - x0) / (y1 - y0) > aspect:      # too wide: crop the sides
        keep = (y1 - y0) * aspect
        x0, x1 = x0 + ((x1 - x0) - keep) / 2, x0 + ((x1 - x0) + keep) / 2
    else:                                     # too tall: crop top and bottom
        keep = (x1 - x0) / aspect
        y0, y1 = y0 + ((y1 - y0) - keep) / 2, y0 + ((y1 - y0) + keep) / 2
    box = (x0, y0, x1, y1)
    texture = image.resize(power_of_two_size(aspect), Image.Resampling.LANCZOS, box=box)
    return texture, {"trim_px": list(art.trim_px), "crop_box_px": [round(v, 1) for v in box]}


def fit_ellipse(xs, ys):
    """Direct least-squares ellipse (Fitzgibbon, Pilu and Fisher 1999): centre, half-axes (a >= b), angle (radians)."""
    design = np.column_stack([xs * xs, xs * ys, ys * ys, xs, ys, np.ones_like(xs)])
    scatter = design.T @ design
    s1, s2, s3 = scatter[:3, :3], scatter[:3, 3:], scatter[3:, 3:]
    t = -np.linalg.solve(s3, s2.T)
    m = s1 + s2 @ t
    m = np.array([m[2] / 2, -m[1], m[0] / 2])
    _, vectors = np.linalg.eig(m)
    vectors = vectors.real
    ellipse = vectors[:, np.nonzero(4 * vectors[0] * vectors[2] - vectors[1] ** 2 > 0)[0][0]]
    a, b, c = ellipse
    d, e, f = t @ ellipse
    den = b * b - 4 * a * c
    x0, y0 = (2 * c * d - b * e) / den, (2 * a * e - b * d) / den
    num = 2 * (a * e * e + c * d * d - b * d * e + den * f)
    root = math.sqrt((a - c) ** 2 + b * b)
    axes = (-math.sqrt(num * (a + c + root)) / den, -math.sqrt(num * (a + c - root)) / den)
    angle = 0.5 * math.atan2(-b, c - a)
    if axes[0] < axes[1]:
        axes, angle = (axes[1], axes[0]), angle + math.pi / 2
    return (x0, y0), axes, angle


def radial_residual(points, centre, axes, angle):
    dx, dy = points[:, 0] - centre[0], points[:, 1] - centre[1]
    u = dx * math.cos(angle) + dy * math.sin(angle)
    v = -dx * math.sin(angle) + dy * math.cos(angle)
    return np.sqrt((u / axes[0]) ** 2 + (v / axes[1]) ** 2) - 1.0


def plate_edge(rgb, centre, radius):
    """Points on the plate's edge: walking in along each ray from outside the plate, the first run of pixels that
    differ from the mount's colour (the median of the four corners) by more than the threshold."""
    h, w, _ = rgb.shape
    corners = np.concatenate([rgb[:40, :40], rgb[:40, -40:], rgb[-40:, :40], rgb[-40:, -40:]]).reshape(-1, 3)
    mount = np.median(corners, axis=0)
    threshold = max(25.0, 6 * float(np.median(np.abs(corners - mount), axis=0).max()))
    points = []
    for k in range(round(360 / RAY_STEP_DEG)):
        direction = (math.cos(math.radians(k * RAY_STEP_DEG)), math.sin(math.radians(k * RAY_STEP_DEG)))
        r, run = radius * 1.12, 0
        while r > radius * 0.7:
            x, y = centre[0] + r * direction[0], centre[1] + r * direction[1]
            inside = 0 <= x < w and 0 <= y < h
            run = run + 1 if inside and np.abs(rgb[int(y), int(x)] - mount).max() > threshold else 0
            if run >= EDGE_RUN_PX:
                edge = r + EDGE_RUN_PX - 1
                points.append((centre[0] + edge * direction[0], centre[1] + edge * direction[1]))
                break
            r -= 1.0
    return np.array(points), [round(float(v), 1) for v in mount], threshold


def checked_fit(xs, ys, art):
    """fit_ellipse, with a failure named after the painting instead of a bare NumPy error."""
    try:
        centre, axes, angle = fit_ellipse(xs, ys)
    except (np.linalg.LinAlgError, IndexError, ValueError) as error:
        raise RuntimeError(f"{art.source}: no ellipse fits the plate's edge ({error}); nothing was written") from error
    if not all(math.isfinite(v) for v in (*centre, *axes, angle)) or min(axes) <= 0:
        raise RuntimeError(f"{art.source}: the plate's ellipse fit is degenerate ({centre}, {axes}); nothing was written")
    return centre, axes, angle


def plate_texture(image, art, hint):
    rgb = np.asarray(image).astype(float)
    points, mount, threshold = plate_edge(rgb, hint["centre"], hint["radius"])
    rays = round(360 / RAY_STEP_DEG)
    if len(points) < MIN_EDGE_SHARE * rays:
        raise RuntimeError(f"{art.source}: the plate's edge was found on {len(points)} of {rays} rays; nothing was written")
    centre, axes, angle = checked_fit(points[:, 0], points[:, 1], art)
    residual = radial_residual(points, centre, axes, angle)
    keep = np.abs(residual) <= max(3 * float(np.median(np.abs(residual))), 1e-3)   # 1e-3: a near-perfect fit keeps all
    if keep.sum() < MIN_KEPT_SHARE * len(points):
        raise RuntimeError(f"{art.source}: only {keep.sum()} of {len(points)} edge points fit one ellipse; nothing was written")
    centre, axes, angle = checked_fit(points[keep, 0], points[keep, 1], art)
    rms = float(np.sqrt(np.mean((radial_residual(points[keep], centre, axes, angle) * (axes[0] + axes[1]) / 2) ** 2)))
    fit = {"edge_points": int(len(points)), "kept": int(keep.sum()), "centre_px": [round(centre[0], 1), round(centre[1], 1)],
           "half_axes_px": [round(axes[0], 1), round(axes[1], 1)], "angle_deg": round(math.degrees(angle), 2),
           "rms_px": round(rms, 2), "mount_rgb": mount, "edge_threshold": round(threshold, 1)}
    shift = math.dist(centre, hint["centre"])
    within = (rms <= FIT_LIMITS["rms_px"] and axes[0] / axes[1] <= FIT_LIMITS["axis_ratio"]
              and shift <= FIT_LIMITS["centre_shift_px"])   # written so that a NaN refuses
    if not within:
        raise RuntimeError(f"{art.source}: the plate's ellipse fit looks wrong ({fit}); nothing was written")
    side_m = staging_art.canvas(art)[0]
    size = LONG_SIDE
    scale = side_m / staging_art.plate_rim_radius(art) / size   # rim radii per texture pixel
    c, s = math.cos(angle), math.sin(angle)
    rotate = np.array([[c, -s], [s, c]])
    stretch = rotate @ np.diag(axes) @ rotate.T                   # the circle to the ellipse, without a turn
    linear = stretch * scale
    offset = np.array(centre) - linear @ np.array([size / 2, size / 2])
    coefficients = (linear[0, 0], linear[0, 1], offset[0], linear[1, 0], linear[1, 1], offset[1])
    texture = image.transform((size, size), Image.Transform.AFFINE, coefficients, Image.Resampling.BICUBIC)
    return texture, {"ellipse": fit, "window_inset": staging_art.WINDOW_INSET}


def linear_mean(image):
    srgb = np.asarray(image).astype(float) / 255.0
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    return [round(float(v), 3) for v in linear.reshape(-1, 3).mean(axis=0)]


def make_texture(folder, art, downloads):
    """(the JPEG's bytes, its record row), in memory: nothing is written here."""
    data, row = checked_source(folder, art, downloads)
    image = load_rgb(data, art.source)
    if art.round_window:
        texture, how = plate_texture(image, art, row["plate_circle_px"])
    else:
        texture, how = rectangle_texture(image, art)
    encoded = io.BytesIO()
    texture.save(encoded, "JPEG", **JPEG)
    jpeg = encoded.getvalue()
    width_m, height_m = staging_art.canvas(art)
    name = f"{art.model}_basecolor.jpg"
    return jpeg, {"n": art.n, "set": art.model, "file": f"{art.model}/{name}", "bytes": len(jpeg),
                  "sha256": hashlib.sha256(jpeg).hexdigest(), "checked": True, "px": list(texture.size),
                  "canvas_m": [round(width_m, 4), round(height_m, 4)], "linear_mean": linear_mean(texture),
                  "source": art.source, "source_sha256": row["sha256"], "source_px": list(image.size), **how}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--folder", default=FOLDER, help="the checked downloads' folder")
    args = parser.parse_args()
    folder = Path(args.folder).expanduser()
    downloads = json.loads((ROOT / DOWNLOADS).read_text(encoding="utf-8"))
    made = [make_texture(folder, art, downloads) for art in staging_art.ART]   # all nine, or none written
    for jpeg, row in made:
        out = folder / "textures" / row["file"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(jpeg)
    rows = [row for _, row in made]
    record = {"scope": "S16 wall art textures (D051-D053), written by scripts/art_textures.py from the checked downloads",
              "source_record": DOWNLOADS, "folder": f"{args.folder}/textures", "in_git": "no: textures stay outside Git (D013)",
              "jpeg": JPEG, "tools": {"pillow": PIL.__version__, "numpy": np.__version__}, "files": rows, "all_checked": True}
    (ROOT / RECORD).write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {row['set']}: {row['px'][0]} x {row['px'][1]} px, {row['bytes']:,} bytes")
    print(f"WROTE {len(rows)} textures; record {RECORD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
