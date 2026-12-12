"""Take the glow spots out of the film's final frames (S20, LOOK-008), with the draft's frames as the guide.

    python3 scripts/repair_film_glow.py --final <renders>/<UTC>-final --draft <renders>/<UTC>-draft --out <new folder>
        [--stills <renders>/<UTC>-stills] [--shots s04-living ...] [--keep s07-detail ...] [--workers 6]

The final preset renders with no temporal anti-aliasing (16 passes averaged). At the window and door frames' corners it
shows soft white discs about 9 pixels wide that come and go. The likely cause, read from the pictures and not tested in
Unreal: one pixel there is far brighter than the rest, and Unreal's bloom, on at its default, spreads it. The draft
preset (one TSR pass) rendered the same cameras at the same frames; its corners are clean, but its edges are jagged.

So: find the discs in (final minus draft) by their measured shape, follow each from frame to frame, keep only those
that have the disc's shape and strength at some point of their path, and there, and only there, put the draft's own
pixels (its lone bright pixels removed, lightly softened to match, set to the final's brightness around the spot), with
a feathered edge. Every other pixel is the final's, unchanged; a frame with no spots is copied byte for byte. Look at
what it changed: it can mistake a reflection or a wall's edge for a disc, and --keep copies such a shot as it is (S20:
s07-detail, s09-stair, s11-master-bath, which have no spots).

Writes <out>/<shot>/<shot>.NNNN.png like the render, the stills side by side in <out>/stills/ with --stills, and
<out>/repair-report.json. Everything is checked first and written to <out>.partial, which becomes <out> only when it is
complete. The renders are only read, and an existing --out is refused. Needs numpy, scipy and Pillow; not part of the
Unreal or Blender builds.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
# The disc's brightness at 0, 1, 2... pixels from its centre, the mean of 152 strong spots over dark frames (S20).
DISC = (1.0, 0.936, 0.857, 0.772, 0.596, 0.41, 0.271, 0.187, 0.144, 0.116)
REACH = len(DISC) - 1
CORE_PX, EDGE_PX = 12.0, 22.0         # all draft inside the core, all final outside the edge
BAND = 26                             # the patch's half width; the ring from 20 px out gives the local brightness
MAX_OFFSET = 8.0                      # the largest brightness difference (of 255) taken over from that ring
SOFTEN = 0.55                         # the draft's edges, softened to the final's
MIN_SHAPE, MIN_GLOW = 0.5, 6.0        # a candidate: some likeness to the disc, and enough light to see
TRACK_RULES = ((0.86, 24.0), (0.80, 40.0))  # a real spot reaches one of these (shape, glow) somewhere on its path
TRACK_FRAMES = 3                      # ... and is seen this often, unless it is SURE (they can flash for one frame)
SURE = ((0.92, 24.0), (0.87, 40.0))
STEP_PX, GAP_FRAMES = 9.0, 8          # how far from its expected place, and how long unseen, a spot may be
LONE_PX, LONE_RISE = 5, 18.0          # the draft's bright pixels: no line this long through them, and this much light
STILL_REACH_PX = 10.0                 # a still's candidate this near a film spot at the same frame is the same spot


def _disc() -> np.ndarray:
    r = np.hypot(*np.mgrid[-REACH:REACH + 1, -REACH:REACH + 1])
    return np.interp(r, range(REACH + 1), DISC, right=DISC[-1]).astype(np.float32)


DISC_IMAGE = _disc()
_Y, _X = np.mgrid[-REACH:REACH + 1, -REACH:REACH + 1]
_R = np.hypot(*np.mgrid[-BAND:BAND + 1, -BAND:BAND + 1])
_T = np.clip((EDGE_PX - _R) / (EDGE_PX - CORE_PX), 0, 1)
WEIGHT = (_T * _T * (3 - 2 * _T)).astype(np.float32)
RING = (_R > 20) & (_R <= BAND)


def load(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB")).astype(np.float32)


def window(plane: np.ndarray, y: int, x: int, reach: int) -> np.ndarray:
    """The square around (y, x); past the picture's edge, its edge pixels again."""
    rows = np.arange(y - reach, y + reach + 1).clip(0, plane.shape[0] - 1)
    columns = np.arange(x - reach, x + reach + 1).clip(0, plane.shape[1] - 1)
    return plane[np.ix_(rows, columns)]


def shape_and_glow(extra: np.ndarray, under: np.ndarray, y: int, x: int, others=()) -> tuple:
    """How like the disc the extra light at (y, x) is (a correlation, 1 = the same) and how strong (0-255). Pixels that
    are already bright count for little, as a glow hardly shows over the sky; pixels outside the picture or nearer to
    another spot (others) count for nothing."""
    patch = window(extra, y, x, REACH)
    weight = np.clip((215 - window(under, y, x, REACH)) / 120, 0.02, 1)
    weight = np.where((_Y + y >= 0) & (_Y + y < extra.shape[0]) & (_X + x >= 0) & (_X + x < extra.shape[1]), weight, 0)
    for a, b in others:
        weight = np.where(np.hypot(_Y - (a - y), _X - (b - x)) < np.hypot(_Y, _X), 0, weight)
    weight = weight / weight.sum()
    light = patch - (weight * patch).sum()
    disc = DISC_IMAGE - (weight * DISC_IMAGE).sum()
    common, size = float((weight * light * disc).sum()), float((weight * disc * disc).sum())
    return common / float(np.sqrt((weight * light * light).sum() * size + 1e-9)), common / (size + 1e-9)


def falls_off(soft: np.ndarray, y: int, x: int) -> bool:
    """A disc is darker 9 px away on at least one side of every line through it; an edge is bright along its length.
    (Not on both sides: spots come in pairs across a narrow post.) Outside the picture counts as dark."""
    def at(dy, dx):
        inside = 0 <= y + dy < soft.shape[0] and 0 <= x + dx < soft.shape[1]
        return soft[y + dy, x + dx] if inside else -np.inf
    return all(min(at(dy, dx), at(-dy, -dx)) <= 0.8 * soft[y, x] for dy, dx in ((9, 0), (0, 9), (6, 6), (6, -6)))


def candidates(final: np.ndarray, draft: np.ndarray, min_rise=4.0) -> list:
    """Places where the final has a small patch of light the draft has not: (y, x, shape, glow)."""
    extra = (final - draft) @ LUMA
    under = ndimage.uniform_filter(draft @ LUMA, 3)
    soft = ndimage.gaussian_filter(extra, 3.0, mode="constant")  # dark outside, so a cut spot keeps its centre
    rise = soft - ndimage.gaussian_filter(extra, 14.0, mode="constant")
    peaks = (rise == ndimage.maximum_filter(rise, size=13)) & (rise > min_rise)
    spots = [(int(y), int(x)) for y, x in zip(*np.nonzero(peaks)) if falls_off(soft, y, x)]
    found = []
    for y, x in spots:
        others = [(a, b) for a, b in spots if (a, b) != (y, x) and np.hypot(a - y, b - x) < 2 * REACH
                  and rise[a, b] > 0.4 * rise[y, x]]
        shape, glow = shape_and_glow(extra, under, y, x, others)
        if shape >= MIN_SHAPE and glow >= MIN_GLOW:
            found.append((y, x, round(shape, 3), round(glow, 1)))
    return found


def tracks(per_frame: dict) -> list:
    """Join candidates from frame to frame, each to the nearest one to where it was or is heading (the measured centre
    jitters by a pixel or two, so the heading alone would overshoot a gap): lists of (frame, spot)."""
    live, done = [], []
    for frame in sorted(per_frame):
        free = list(enumerate(per_frame[frame]))
        pairs = []
        for index, track in enumerate(live):
            last, spot = track[-1]
            back, old = track[max(0, len(track) - 6)]
            speed = [(spot[k] - old[k]) / (last - back) if last > back else 0.0 for k in (0, 1)]
            place = [spot[k] + speed[k] * (frame - last) for k in (0, 1)]
            pairs += [(min(float(np.hypot(new[0] - a, new[1] - b)) for a, b in (place, spot[:2])), index, number)
                      for number, new in free]
        used_tracks, used_spots = set(), set()
        for distance, index, number in sorted(pairs):
            if distance > STEP_PX:
                break
            if index not in used_tracks and number not in used_spots:
                live[index].append((frame, per_frame[frame][number]))
                used_tracks.add(index)
                used_spots.add(number)
        live += [[(frame, spot)] for number, spot in free if number not in used_spots]
        done += [track for track in live if frame - track[-1][0] >= GAP_FRAMES]
        live = [track for track in live if frame - track[-1][0] < GAP_FRAMES]
    return done + live


def is_glow(track: list) -> bool:
    def reaches(shape, glow):
        return any(spot[2] >= shape and spot[3] >= glow for _, spot in track)
    often = len(track) >= TRACK_FRAMES
    return any(reaches(*rule) for rule in SURE + (TRACK_RULES if often else ()))


def places(track_list: list) -> dict:
    """{frame: [(y, x)]} for the tracks that are glow spots, with the short gaps in each filled in between."""
    out = {}
    for track in (t for t in track_list if is_glow(t)):
        for (frame, spot), after in zip(track, track[1:] + [None]):
            out.setdefault(frame, []).append((spot[0], spot[1]))
            if after is None:
                continue
            for between in range(frame + 1, after[0]):
                part = (between - frame) / (after[0] - frame)
                out.setdefault(between, []).append(tuple(int(round(spot[k] + part * (after[1][k] - spot[k])))
                                                         for k in (0, 1)))
    return out


def without_lone_pixels(draft: np.ndarray) -> np.ndarray:
    """The draft without the spots' own source: bright specks with no bright line LONE_PX long through them in any of
    four directions, so a frame's thin bright edge stays. Each speck takes the value of the best line through it."""
    size = LONE_PX
    slope = np.eye(size, dtype=bool)
    lines = (np.ones((1, size), bool), np.ones((size, 1), bool), slope, slope[::-1])
    kept = np.stack([np.max([ndimage.grey_opening(draft[..., c], footprint=line) for line in lines], axis=0)
                     for c in range(3)], -1)
    lone = ((draft - kept) @ LUMA) > LONE_RISE
    return np.where(lone[..., None], kept, draft)


def repair(final: np.ndarray, draft: np.ndarray, spots: list) -> np.ndarray:
    """The final with each spot's surroundings taken from the draft; every pixel beyond EDGE_PX stays as it was."""
    if not spots:
        return final.copy()
    margin = 2 * LONE_PX  # so the filters give the same pixel in every patch that holds it
    reach = BAND + margin
    pad = ((reach, reach), (reach, reach), (0, 0))
    under, around = np.pad(final, pad, mode="edge"), np.pad(draft, pad, mode="edge")
    mask, total = np.zeros(under.shape[:2], np.float32), np.zeros(under.shape[:2], np.float32)
    guide, offset = np.zeros(under.shape, np.float32), np.zeros(under.shape, np.float32)
    for y, x in spots:
        wide = (slice(y, y + 2 * reach + 1), slice(x, x + 2 * reach + 1))
        cut = tuple(slice(side.start + margin, side.stop - margin) for side in wide)
        soft = ndimage.gaussian_filter(without_lone_pixels(around[wide]), (SOFTEN, SOFTEN, 0))
        guide[cut] = soft[margin:-margin, margin:-margin]
        local = np.median((under[cut] - guide[cut])[RING], axis=0).clip(-MAX_OFFSET, MAX_OFFSET)
        offset[cut] += WEIGHT[..., None] * local
        total[cut] += WEIGHT
        mask[cut] = np.maximum(mask[cut], WEIGHT)
    guide = guide + offset / np.maximum(total, 1e-6)[..., None]
    return np.where(mask[..., None] > 0, under + (guide - under) * mask[..., None], under)[reach:-reach, reach:-reach]


def save(path: Path, pixels: np.ndarray, like: Path) -> None:
    """8-bit PNG in the source's mode (the renders are RGBA, opaque)."""
    image = Image.fromarray(np.clip(pixels + 0.5, 0, 255).astype(np.uint8))
    with Image.open(like) as source:
        if source.mode == "RGBA":
            image.putalpha(source.getchannel("A"))
    image.save(path, compress_level=4)


def _scan(job: tuple) -> tuple:
    key, final, draft = job
    return key, candidates(load(final), load(draft))


def _write(job: tuple) -> int:
    final, draft, target, spots = job
    if not spots:
        shutil.copyfile(final, target)
        return 0
    save(target, repair(load(final), load(draft), spots), final)
    return len(spots)


def frame_files(folder: Path) -> dict:
    """{frame number: file} for <name>.NNNN.png files."""
    return {int(path.name.split(".")[-2]): path for path in sorted(folder.glob("*.png"))}


def repair_shot(pool, finals: dict, drafts: dict, out: Path) -> tuple:
    found = dict(pool.map(_scan, [(n, finals[n], drafts[n]) for n in finals], chunksize=4))
    spots = places(tracks(found))
    out.mkdir()
    counts = list(pool.map(_write, [(finals[n], drafts[n], out / finals[n].name, spots.get(n, []))
                                    for n in finals], chunksize=4))
    print(f"{out.name}: {sum(counts)} spots in {sum(c > 0 for c in counts)} of {len(counts)} frames", flush=True)
    return spots, {"frames": len(counts), "frames_changed": sum(c > 0 for c in counts), "spots": sum(counts)}


def copy_shot(finals: dict, out: Path) -> dict:
    """A shot that was looked at and has no spots, only things the finder mistakes for them: copied as it is."""
    out.mkdir()
    for path in finals.values():
        shutil.copyfile(path, out / path.name)
    print(f"{out.name}: kept as it is", flush=True)
    return {"frames": len(finals), "frames_changed": 0, "spots": 0, "kept": True}


def still_spots(found: list, film: list) -> list:
    """A still is one picture, with no path to follow: its spots are the film's at that frame, and any sure ones."""
    return [(y, x) for y, x, shape, glow in found
            if any(np.hypot(y - a, x - b) <= STILL_REACH_PX for a, b in film)
            or any(shape >= rule[0] and glow >= rule[1] for rule in SURE)]


def still_jobs(stills: Path, draft: Path, shots: list) -> list:
    """(still, its draft frame, shot, frame) for <shot>/<shot>-still.NNNN.png files of these shots."""
    jobs = []
    for path in sorted(stills.rglob("*.png")):
        shot, number = path.name.split(".")[0].removesuffix("-still"), int(path.name.split(".")[-2])
        if shot in shots:
            jobs.append((path, draft / shot / f"{shot}.{number:04d}.png", shot, number))
    return jobs


def repair_stills(jobs: list, out: Path, film_spots: dict) -> dict:
    """film_spots has no entry for a shot that is kept as it is; its still is copied too."""
    out.mkdir()
    report = {}
    for path, guide, shot, number in jobs:
        if shot not in film_spots:
            shutil.copyfile(path, out / path.name)
            report[path.name] = 0
            print(f"{path.name}: kept as it is", flush=True)
            continue
        spots = still_spots(candidates(load(path), load(guide)), film_spots[shot].get(number, []))
        report[path.name] = _write((path, guide, out / path.name, spots))
        print(f"{path.name}: {report[path.name]} spots", flush=True)
    return report


def size_of(path: Path) -> tuple:
    with Image.open(path) as image:
        return image.size


def problems(shots: list, finals: dict, drafts: dict, jobs: list) -> list:
    """What would stop the run, found before anything is written."""
    out, pairs = [] if shots else ["no shots in --final"], []
    for shot in shots:
        if not finals[shot]:
            out.append(f"{shot}: no final frames")
        elif finals[shot].keys() != drafts[shot].keys():
            out.append(f"{shot}: {len(finals[shot])} final and {len(drafts[shot])} draft frames that do not match")
        else:
            first = min(finals[shot])
            pairs.append((finals[shot][first], drafts[shot][first]))
    names = [path.name for path, *_ in jobs]
    out += [f"{name}: more than one still has this name" for name in sorted({n for n in names if names.count(n) > 1})]
    out += [f"{path.name}: its draft frame {guide.name} is missing" for path, guide, *_ in jobs if not guide.is_file()]
    pairs += [(path, guide) for path, guide, *_ in jobs if guide.is_file()]
    return out + [f"{path.name}: {size_of(path)} pixels, but its draft frame has {size_of(guide)}"
                  for path, guide in pairs if size_of(path) != size_of(guide)]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--final", type=Path, required=True, help="the final render: a folder per shot")
    parser.add_argument("--draft", type=Path, required=True, help="the draft render of the same shots")
    parser.add_argument("--stills", type=Path, help="the stills' render, if they are to be repaired too")
    parser.add_argument("--out", type=Path, required=True, help="a new folder for the repaired frames")
    parser.add_argument("--shots", nargs="+", help="only these shots, and their stills (default: all in --final)")
    parser.add_argument("--keep", nargs="+", default=[], help="shots, and their stills, to copy without any repair")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args(argv)
    partial = args.out.with_name(args.out.name + ".partial")
    if args.out.exists():
        parser.error(f"{args.out} exists; nothing is replaced")
    if partial.exists():
        parser.error(f"{partial} exists; nothing is replaced. It is an unfinished run: delete it if none is going")
    shots = args.shots or sorted(p.name for p in args.final.iterdir() if p.is_dir())
    finals, drafts = ({shot: frame_files(root / shot) for shot in shots} for root in (args.final, args.draft))
    jobs = still_jobs(args.stills, args.draft, shots) if args.stills else []
    wrong = problems(shots, finals, drafts, jobs) + [f"--keep {shot}: not in this run"
                                                     for shot in args.keep if shot not in shots]
    if wrong:
        parser.error("; ".join(wrong))
    partial.mkdir(parents=True)
    report = {"schema": 1, "made_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "final": args.final.name, "draft": args.draft.name, "shots": {}}
    film_spots = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for shot in shots:
            if shot in args.keep:
                report["shots"][shot] = copy_shot(finals[shot], partial / shot)
                continue
            film_spots[shot], report["shots"][shot] = repair_shot(pool, finals[shot], drafts[shot], partial / shot)
    if args.stills:
        report["stills_from"] = args.stills.name
        report["stills"] = repair_stills(jobs, partial / "stills", film_spots)
    (partial / "repair-report.json").write_text(json.dumps(report, indent=1) + "\n")
    partial.rename(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
