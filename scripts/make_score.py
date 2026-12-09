"""The S18 film's music (D061): the v2 video's original synthesized score, lengthened to the film.

    python3 scripts/make_score.py [--seconds S] [--out work/s18-music/score-s18.wav]

The v2 score (assets/audio/original-ambient-score.wav, 60 s) was made by archive/session-scripts/tour/create_music.py:
18 bars at 72 beats a minute of soft pad chords, a low root and an eight-note piano figure, three short room echoes, a
fade in and out. This script makes the same music in the same way, in Python's standard library only (no numpy), as
long as the film: its running time from unreal/cinematics/s18_shots.json unless --seconds is given. The bars are the v2
progression followed by its start again, ending A to D (as the v2 score does) one second before the end, then the last
chord rings and fades out. No recording or third-party music is used. Writes a 48 kHz, 16-bit stereo WAV and a JSON
record beside it (length, peak, loudness, SHA-256). It takes about ten seconds.
"""

import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
RATE = 48000
BEAT_S = 60 / 72
BAR_S = 4 * BEAT_S
MAJOR, MINOR = (0, 4, 7), (0, 3, 7)
V2_CHORDS = ((50, MAJOR), (45, MAJOR), (47, MINOR), (43, MAJOR), (52, MINOR), (45, MAJOR), (50, MAJOR), (43, MAJOR),
             (47, MINOR), (45, MAJOR), (43, MAJOR), (50, MAJOR), (52, MINOR), (45, MAJOR), (50, MAJOR), (43, MAJOR),
             (45, MAJOR), (50, MAJOR))  # archive/session-scripts/tour/create_music.py, in order
CADENCE = ((45, MAJOR), (50, MAJOR))  # A to D, how the v2 score ends
PIANO_PATTERN = (0, 1, 2, 1, 0, 2, 1, 2)
ECHOES = ((0.17, 0.1), (0.31, 0.075), (0.49, 0.05))
FADE_IN_S, FADE_OUT_S, TAIL_S = 2.3, 3.0, 1.0
PEAK = 0.22  # as v2: quiet, well below full scale


def progression(seconds: float) -> list:
    """Whole bars that end TAIL_S before the end: v2's 18, then its start again, closing on A to D."""
    bars = int((seconds - TAIL_S) / BAR_S + 1e-9)  # 90 s / (10/3 s) is 27 bars, not 26.999...
    if bars < len(CADENCE) + 1:
        raise ValueError(f"{seconds} s is too short for the score")
    body = list(V2_CHORDS) * (bars // len(V2_CHORDS) + 1)
    return body[:bars - len(CADENCE)] + list(CADENCE)


def freq(midi: int) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def add_note(left, right, note, start, length, amp, kind, pan):
    """A pad (slow swell, a slightly detuned partner and an octave) or a soft piano tone, panned with equal power."""
    first = round(start * RATE)
    count = min(round(length * RATE), len(left) - first)
    if count <= 0:
        return
    f = freq(note)
    gain_l, gain_r = amp * math.sqrt((1 - pan) / 2), amp * math.sqrt((1 + pan) / 2)
    two_pi_f, two_pi_g, two_pi_2f = 2 * math.pi * f, 2 * math.pi * (f + 0.13), 4 * math.pi * f
    sin, exp = math.sin, math.exp
    for i in range(count):
        t = i / RATE
        if kind == "pad":
            env = min(t / 0.65, 1.0) * min((length - t) / 0.9, 1.0)
            sig = (sin(two_pi_f * t) + 0.35 * sin(two_pi_g * t) + 0.15 * sin(two_pi_2f * t)) * env
        else:
            env = (1 - exp(-t * 180)) * exp(-t / 1.05)
            sig = (sin(two_pi_f * t) + 0.22 * sin(two_pi_2f * t) + 0.07 * sin(3 * two_pi_f * t)) * env
        left[first + i] += sig * gain_l
        right[first + i] += sig * gain_r


def render(seconds: float) -> tuple:
    total = round(seconds * RATE)
    left, right = array("d", bytes(8 * total)), array("d", bytes(8 * total))
    chords = progression(seconds)
    for bar, (root, intervals) in enumerate(chords):
        start = bar * BAR_S
        last = bar == len(chords) - 1
        hold = BAR_S + (TAIL_S if last else 0.65)  # the last chord rings to the end
        for j, interval in enumerate(intervals):
            add_note(left, right, root + interval, start, hold, 0.015, "pad", (j - 1) * 0.35)
        add_note(left, right, root - 12, start, BAR_S + (TAIL_S if last else 0.0), 0.014, "pad", 0.0)
        for j, index in enumerate(PIANO_PATTERN):
            add_note(left, right, root + intervals[index] + 12, start + j * BEAT_S / 2, 1.6, 0.035, "piano",
                     -0.25 if j % 2 else 0.25)
    for channel in (left, right):  # gentle room-like echoes, as v2 (each reads the signal as it stands)
        for delay, gain in ECHOES:
            shift = int(delay * RATE)
            source = channel[:total - shift]
            for i, value in enumerate(source):
                channel[i + shift] += value * gain
    for i in range(total):
        t = i / RATE
        fade = min(t / FADE_IN_S, 1.0) * min((seconds - t) / FADE_OUT_S, 1.0)
        left[i] *= fade
        right[i] *= fade
    peak = max(max(map(abs, left)), max(map(abs, right)), 1e-9)
    scale = PEAK / peak
    return left, right, scale, len(chords)


def film_seconds() -> float:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cinematic_shots
    return cinematic_shots.timeline(cinematic_shots.load())["total_s"]


def write(path: Path, left, right, scale) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = array("h")
    square = 0.0
    for a, b in zip(left, right):
        a, b = a * scale, b * scale
        square += a * a + b * b
        frames.extend((round(a * 32767), round(b * 32767)))
    peak = max(map(abs, frames)) / 32767
    if sys.byteorder != "little":
        frames.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(frames.tobytes())
    rms = math.sqrt(square / (2 * len(left)))
    return {"file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path), "seconds": len(left) / RATE,
            "rate_hz": RATE, "channels": 2, "bits": 16, "peak": round(peak, 4), "rms": round(rms, 4),
            "rms_dbfs": round(20 * math.log10(rms), 1), "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="make_score.py")
    parser.add_argument("--seconds", type=float, help="length (default: the film's running time)")
    parser.add_argument("--out", default=str(ROOT / "work/s18-music/score-s18.wav"),
                        help="the WAV to write (keep it under work/ until the owner approves it, D061)")
    args = parser.parse_args(argv)
    seconds = film_seconds() if args.seconds is None else args.seconds
    left, right, scale, bars = render(seconds)
    out = Path(args.out)
    out = out if out.is_absolute() else Path.cwd() / out
    record = write(out, left, right, scale)
    record.update({"bars": bars, "tempo_bpm": 72, "source": "scripts/make_score.py, after the v2 score's own script",
                   "decision": "D061"})
    out.with_suffix(".json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {record['file']}: {record['seconds']:.2f} s, {bars} bars, RMS {record['rms_dbfs']} dBFS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
