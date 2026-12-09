"""The film's cut list (S19 step 3, D065): which picture every frame of the finished film shows, how bright, and how
much of the opening title and the end card, for scripts/assemble_film.swift to draw and encode.

    python3 scripts/film_cut.py --frames work/s18-renders/<UTC>-draft --out <cut.json> [--music <wav>] [--size WxH]

Reads unreal/cinematics/s18_shots.json. The shots follow each other with straight cuts in the film's order; the first
fades in from black over its first second; the title is over its shot from "from_s" for "seconds", fading in and out
over "fade_s"; the end card follows the last shot: it fades in over that shot's final picture (the camera has come to
rest, D062, so the held picture is what the camera sees) while the picture fades to black, then fades out to black.
The film starts on a black frame and ends on one: each frame of the fade in is timed at its start, each frame of the
end card at its end, so the card's first frame already differs from the last shot frame.
Every shot's frames are checked first (all of them, numbered from 0 with no gaps, PNG, the size, 8-bit) and the
music must be a WAV as long as the film; nothing is written unless all is well. Standard library only. --size is for
tests with small made-up frames; the film is 1920 x 1080 (the data's resolution_px).
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import wave

import cinematic_shots as cs
import render_shots as rs

ROOT = cs.ROOT
SCHEMA = 1
ALPHA_DIGITS = 4
FADE_IN_S = 1.0  # CINEMATIC_PLAN.md: shot 1 fades in from black over the first second
SHEET_COLUMNS = 4


def ramp(t: float, start: float, end: float, fade: float) -> float:
    """Opacity at time t of something shown from `start` to `end` that fades in and out over `fade` seconds:
    0 at both ends and outside, 1 in between."""
    if t <= start or t >= end:
        return 0.0
    return min(1.0, (t - start) / fade, (end - t) / fade)


def title_card(data: dict) -> dict:
    return next(card for card in data["cards"] if "over_shot" in card)


def end_card(data: dict) -> dict:
    return next(card for card in data["cards"] if "after_shot" in card)


def shot_spans(data: dict) -> list:
    """Each shot's first frame in the film and its frame count, in order; dissolves are refused (none in this film:
    one look, D062), since a dissolve would overlap two shots' pictures."""
    fps, spans, start = data["frame_rate"], [], 0
    for shot in data["shots"]:
        if shot["transition_in"] == "dissolve":
            raise ValueError(f"{shot['id']}: the cut list joins shots with cuts only; a dissolve needs another tool")
        frames = rs.frame_count(shot, fps)
        spans.append({"id": shot["id"], "number": shot["number"], "start_frame": start, "frames": frames})
        start += frames
    return spans


def cut_frames(data: dict) -> list:
    """One row per frame of the film: the picture (a path under the render folder, or None for black), its opacity
    over black, and the title's and end card's opacity."""
    fps = data["frame_rate"]
    spans = shot_spans(data)
    shots = {shot["id"]: shot for shot in data["shots"]}
    title, card = title_card(data), end_card(data)
    over = next(span for span in spans if span["id"] == title["over_shot"])
    title_start = over["start_frame"] / fps + title["from_s"]
    title_end = title_start + title["seconds"]
    rows = []
    for span in spans:
        shot = shots[span["id"]]
        for local in range(span["frames"]):
            index = span["start_frame"] + local
            alpha = 1.0
            if shot["transition_in"] == "fade-in" and local < FADE_IN_S * fps:
                alpha = local / (FADE_IN_S * fps)
            rows.append({"picture": f"{shot['id']}/{rs.frame_name(shot['id'], local)}", "picture_alpha": alpha,
                         "title_alpha": ramp(index / fps, title_start, title_end, title["fade_s"]), "card_alpha": 0.0})
    last = spans[-1]
    held = f"{last['id']}/{rs.frame_name(last['id'], last['frames'] - 1)}"
    card_start = len(rows) / fps
    card_end = card_start + card["seconds"]
    for local in range(int(round(card["seconds"] * fps))):
        t = card_start + (local + 1) / fps  # at the frame's end: the card shows from its first frame, black at the last
        picture_alpha = 1.0 - (t - card_start) / card["fade_s"] if card["transition_in"] == "fade-in" else 0.0
        fading = picture_alpha > 1e-9
        rows.append({"picture": held if fading else None, "picture_alpha": picture_alpha if fading else 0.0,
                     "title_alpha": 0.0, "card_alpha": ramp(t, card_start, card_end, card["fade_s"])})
    return [{key: round(value, ALPHA_DIGITS) if isinstance(value, float) else value for key, value in row.items()}
            for row in rows]


def middle_frame(frames: int) -> int:
    """The middle of a shot's frames 0 to frames-1, as the stills take it (cinematic_shots.render_jobs)."""
    return (frames - 1) // 2


def sheet_frames(data: dict) -> list:
    """The contact sheet's frames: the title at its middle, each shot's middle frame, and the end card's middle."""
    fps, spans = data["frame_rate"], shot_spans(data)
    title = title_card(data)
    over = next(span for span in spans if span["id"] == title["over_shot"])
    title_frame = over["start_frame"] + int(round((title["from_s"] + title["seconds"] / 2) * fps))
    rows = [{"frame": title_frame, "label": "title"}]
    rows += [{"frame": span["start_frame"] + middle_frame(span["frames"]), "label": f"{span['number']} {span['id']}"}
             for span in spans]
    end = spans[-1]["start_frame"] + spans[-1]["frames"]
    rows.append({"frame": end + int(round(end_card(data)["seconds"] * fps / 2)), "label": "end card"})
    return rows


def probe_frames(data: dict) -> list:
    """Frames whose colour the assembly reports, besides the sheet's: the fade in, the joins either side of the end
    card, its cross-fade and the film's last frame, so a test can check the fades and the order."""
    fps, spans = data["frame_rate"], shot_spans(data)
    fade = int(round(FADE_IN_S * fps))
    end = spans[-1]["start_frame"] + spans[-1]["frames"]
    card_fade = int(round(end_card(data)["fade_s"] * fps))
    total = end + int(round(end_card(data)["seconds"] * fps))
    rows = [(0, "first frame"), (fade // 2, "fade in, half"), (fade, "fade in, done"),
            (end - 1, "last shot frame"), (end, "end card, first frame"),
            (end + card_fade // 2 - 1, "end card, cross-fade half"), (total - 1, "last frame")]
    rows += [(span["start_frame"] + offset, f"{span['id']} {where}") for span in spans
             for offset, where in ((0, "first"), (span["frames"] - 1, "last"))]
    labels = {}
    for frame, label in rows:
        labels.setdefault(frame, []).append(label)
    return [{"frame": frame, "label": "; ".join(labels[frame])} for frame in sorted(labels)]


def music_info(path: Path) -> dict:
    """A WAV's channels, rate, sample width and length, and its SHA-256; raises ValueError if it cannot be read."""
    try:
        with wave.open(str(path), "rb") as wav:
            channels, rate, width, frames = wav.getnchannels(), wav.getframerate(), wav.getsampwidth(), wav.getnframes()
    except (OSError, EOFError, wave.Error) as error:
        raise ValueError(f"{path}: not a readable WAV ({error})") from None
    return {"file": str(Path(path).resolve()), "channels": channels, "sample_rate_hz": rate, "sample_bits": 8 * width,
            "seconds": round(frames / rate, 6), "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}


def check_music(info: dict, data: dict, seconds: float) -> list:
    delivery, fps = data["delivery"], data["frame_rate"]
    problems = []
    if info["channels"] != delivery["audio_channels"] or info["sample_rate_hz"] != delivery["audio_sample_rate_hz"]:
        problems.append(f"the music is {info['channels']} channels at {info['sample_rate_hz']} Hz; the film needs "
                        f"{delivery['audio_channels']} at {delivery['audio_sample_rate_hz']} Hz")
    if info["sample_bits"] != 16:
        problems.append(f"the music is {info['sample_bits']}-bit; make_score.py writes 16-bit")
    if abs(info["seconds"] - seconds) > 0.5 / fps:
        problems.append(f"the music is {info['seconds']} s and the film {seconds} s; run make_score.py again")
    return problems


def build_cut(data: dict, frames_root: Path, music: Path, size) -> tuple:
    """(the cut list, problems). The cut list is None when anything is wrong: a shot's frames, the music, the data."""
    problems = cs.validate(data, cs.lighting(data)["looks"])
    if problems:
        return None, [f"data: {p}" for p in problems]
    fps, frames_root = data["frame_rate"], Path(frames_root).resolve()
    for shot in data["shots"]:
        result = rs.check_frames(frames_root / shot["id"], shot, fps, size)
        if not result["ok"]:
            problems.append(f"{shot['id']}: {result['found']} of {result['expected']} frames; missing "
                            f"{result['missing_count']} {result['missing'][:3]}, extra {result['extra'][:3]}, "
                            f"wrong {result['wrong'][:3]}")
    rows = cut_frames(data)
    seconds = len(rows) / fps
    try:
        info = music_info(music)
        problems += check_music(info, data, seconds)
    except ValueError as error:
        info = None
        problems.append(str(error))
    if problems:
        return None, problems
    title, card = title_card(data), end_card(data)
    cut = {"schema": SCHEMA, "made_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "frames_root": str(frames_root), "fps": fps, "size_px": list(size),
           "title": {"lines": title["lines"], "type": title["type"]},
           "card": {"lines": card["lines"], "type": card["type"]},
           "music": info, "audio_bitrate_bps": data["delivery"]["audio_bitrate_bps"],
           "video_bitrate_bps": data["delivery"]["video_bitrate_bps"],
           "proxy": {"size_px": data["delivery"]["proxy_px"],
                     "video_bitrate_bps": data["delivery"]["proxy_video_bitrate_bps"]},
           "shots": shot_spans(data), "sheet": sheet_frames(data), "sheet_columns": SHEET_COLUMNS,
           "probes": probe_frames(data),
           "expected": {"frames": len(rows), "duration_s": round(seconds, 6), "audio_s": info["seconds"]},
           "frames": rows}
    return cut, []


def parse_size(text: str) -> list:
    parts = text.lower().split("x")
    if len(parts) != 2 or not all(p.isdigit() for p in parts) or not all(16 <= int(p) <= 7680 and int(p) % 2 == 0
                                                                         for p in parts):
        raise argparse.ArgumentTypeError("--size takes even WIDTHxHEIGHT, for example 192x108")
    return [int(parts[0]), int(parts[1])]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data", default=str(cs.DATA))
    parser.add_argument("--frames", required=True, help="the render folder, with a folder per shot")
    parser.add_argument("--music", help="the score (default: the data's music file)")
    parser.add_argument("--out", required=True, help="the cut list to write (not replaced if it exists)")
    parser.add_argument("--size", type=parse_size, help="the frames' size, for tests (default: the data's)")
    args = parser.parse_args(argv)
    data = cs.load(args.data)
    out = Path(args.out)
    if out.exists():
        print(f"film_cut: {out} exists; choose another --out", file=sys.stderr)
        return 1
    if out.suffix.lower() != ".json":
        print("film_cut: --out must be a .json file", file=sys.stderr)
        return 1
    music = Path(args.music) if args.music else ROOT / data["music"]["file"]
    cut, problems = build_cut(data, Path(args.frames), music, args.size or data["resolution_px"])
    if problems:
        print("film_cut: nothing written:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out, "x", encoding="utf-8") as handle:  # "x": never replace, even one made meanwhile
            handle.write(json.dumps(cut, indent=1, ensure_ascii=False) + "\n")
    except FileExistsError:
        print(f"film_cut: {out} appeared while checking; nothing written", file=sys.stderr)
        return 1
    print(f"film_cut: {cut['expected']['frames']} frames, {cut['expected']['duration_s']} s, {len(cut['shots'])} shots, "
          f"music {cut['music']['seconds']} s; wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
