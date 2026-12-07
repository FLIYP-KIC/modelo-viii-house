"""Draw S17 step 4's reachability sweep (scripts/unreal/walkthrough_sweep.py) as one plan picture per floor.

    python3 scripts/walkthrough_map.py work/walkthrough-sweep-<UTC>.json [--out <folder>]

Plan view in house metres (+x right, +y from the front, the carport, to the rear: front at the bottom). Green: spots
the walker reached from the PlayerStart; pale: free spots it did not reach (outside, on furniture tops, stair treads
seen from the other floor's band); light green: the house's main area when the PlayerStart is closed off from it;
dark grey: blocked by a wall, furniture or anything else that stops the walker.
Doors are marked by their result, rooms by their probe (the centre of their drawn outlets and fixtures). Needs
matplotlib. Writes walkthrough-map-<floor>.png beside the report unless --out is given.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

CODES = {" ": 0, "#": 1, "^": 1, "?": 1, "o": 2, "t": 4, "R": 3, "M": 5}
COLOURS = ListedColormap(["#ffffff", "#5b5b5b", "#e3e8d8", "#3f9b4f", "#f3efe2", "#9fd0a6"])
DOOR_COLOURS = {"passes": "#1f5fbf", "passes, tight": "#d98a00", "solid by design": "#7a3db8"}
FLOOR_NAMES = {"GF": "Ground floor", "UF": "Upper floor"}


def draw(report, band, out):
    data = report["map"][band]
    rows = data["rows_by_y"]
    (x0, y0), cell = data["origin_m"], data["cell_m"]
    grid = [[CODES.get(ch, 1) for ch in row] for row in rows]
    width, height = len(rows[0]), len(rows)
    extent = (x0 - cell / 2, x0 + (width - 0.5) * cell, y0 - cell / 2, y0 + (height - 0.5) * cell)
    fig, ax = plt.subplots(figsize=(7, 7 * height / width + 1.2), dpi=150)
    ax.imshow(grid, cmap=COLOURS, vmin=0, vmax=5, origin="lower", extent=extent, interpolation="nearest")
    for door in report.get("doors_main_area", report["doors"]):
        if door["floor"] != band:
            continue
        x, y = door["middle_m"]
        colour = DOOR_COLOURS.get(door["result"], "#d62728")
        ax.plot(x, y, marker="s", markersize=7, color=colour, markeredgecolor="black", markeredgewidth=0.5)
        name = door["door"].split(" | ")[-1] if door["door"].startswith("Interior") else door["door"].split(" | ")[0]
        ax.annotate(f"{name}: {door['result']}", (x, y), xytext=(4, 4), textcoords="offset points", fontsize=5.5,
                    color=colour)
    for room in report.get("rooms_main_area", report["rooms"]):
        if room["floor"] != band:
            continue
        x, y = room["probe_m"]
        ax.plot(x, y, marker="+", markersize=6, color="black")
        ax.annotate(room["room"], (x, y), xytext=(3, -8), textcoords="offset points", fontsize=5.5)
    extra = "; light green: the main area, closed off from the start" if "doors_main_area" in report else ""
    ax.set_title(f"{FLOOR_NAMES[band]}: where the walker reached (green{extra}) — run {report['run_at_utc']}",
                 fontsize=8)
    ax.set_xlabel("x (m)", fontsize=7)
    ax.set_ylabel("y (m), front at the bottom", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.set_aspect("equal")
    fig.tight_layout()
    path = out / f"walkthrough-map-{band}.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    if not report.get("finished"):
        raise SystemExit(f"{args.report} is not a finished sweep")
    out = args.out or args.report.parent
    out.mkdir(parents=True, exist_ok=True)
    for band in report["map"]:
        if band != "labels":
            print(draw(report, band, out))


if __name__ == "__main__":
    main()
