# Claude: S11 step 5, light and exposure

## Identity

2026-11-09, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `94e3dbe`, the end of step 4 ([staging session](2026-11-09-claude-s11-staging.md)), as a session started
from the S11 session. This is plan S11 task 4: light the area (sun, sky and the E-sheet fixtures, physically based)
and set the exposure by hand, with the staging in place.

## Changes

**Facts found first (nothing changed):**

| Topic | Finding |
| --- | --- |
| E-sheet fixtures | E-1 (PDF 13) shows six ceiling light outlets in the area: E1-028, E1-029, E1-032 (living), E1-025 (dining), E1-026 (family room), E1-027 (kitchen). Positions only: no fixture schedule, no type, wattage, lumens or colour (RFI-007, open). No pendants or under-cabinet lights are drawn |
| Blender model | Each outlet has a 30 × 30 × 6 cm `White porcelain` housing under the 8 ft ceiling (group 12, bottom at z 2.3784 m) |
| `L_House` | The template's directional light, sky light, sky atmosphere, volumetric cloud and exponential height fog (read from the level file); no post-process volume, so auto exposure |
| Unreal units (UE 5.8.4 source) | Manual exposure without physical camera exposure starts at EV100 0 and the bias multiplies by 2^bias, so EV100 n needs bias −n; a rect light in lumens has intensity lumens/π; a directional light that lights the atmosphere is given outside the atmosphere and dimmed by its transmittance; `bAffectsWorld` off "has the same effect as deleting the light"; `r.ExposureOffset` adds to the exposure bias |
| Fog | At real brightness the template's height fog would add the sky's in-scattered light as a blue-grey haze inside the rooms, so it is hidden for the interior |

**The plan.** The owner approved it on 2026-11-09 and changed the location: "For the location this is the exact
neighborhood" (a map link). The link resolves to 18.03404° N, 66.36802° W, the north edge of Urbanización Hacienda
Isabel in Santa Isabel, where a new phase is being graded. The satellite view shows its streets running east–west,
turned about 6° clockwise, with the houses facing them. D029 records the neighbourhood (rounded to 0.001°) and the
assumed orientation: front to the south (186°), side windows to the west (276°), as the approved plan had. SITE-001 is
updated.

**New files:**

- `unreal/lighting/lighting.json`: the site, sun (128,000 lux outside the atmosphere), sky light (real-time capture),
  exposure (manual), the template actors to switch off, the six fixtures (assumed 12-inch LED flush mounts, 1,100 lm,
  the kitchen 1,600 lm, 3000 K) and two looks, `day` (15 Feb 2026, 3:30 pm, lights off) and `day-lights-on`, first at EV 8.5 and at EV 11 after the owner's choice (below).
- `scripts/lighting_math.py`: the sun's position (NOAA/Meeus), the light's direction in Unreal, Unreal's
  colour-temperature tint, a face's luminance, the exposure bias and each fixture's placement under its housing.
- `scripts/unreal/lighting_place.py`: places the look in a new sub-level `L_House_Lighting`, switches the template's
  sun and sky light off and hides its fog, reads every value back, all or nothing; `--check`, `--remove`.
- `scripts/test_lighting.py` (CI): the sun against an independent method all year, directions, units, the data, every
  area ceiling light lit once and placed under its housing, and no house object sharing the `Lighting` label prefix.
- `docs/LIGHTING.md`: the lighting rulebook.

**Changed:** `scripts/unreal/s11_views.py` takes `--exposure-offsets` (a brightness bracket through `r.ExposureOffset`,
put back afterwards); `scripts/unreal/lookdev_graph.py` has `build_diffuser()` for the fixtures' glowing faces; CI runs
the new test; D029; SITE-001; the claim on the Unreal content (WORK_IN_PROGRESS.md).

**Code review (2026-11-09), before any Unreal run:** no CRITICAL findings. Fixed:

- HIGH: a failed save after the point of no return gave no recovery hint. It now logs what to do ("close L_House and choose Don't Save, open it again, then run --check or --remove"), and a failure to make L_House current again is an error.
- MEDIUM: the sub-level step moved inside the guarded block. The exposure volume gets priority 100, and a check fails if another volume overrides the exposure. `--remove` reads its result back before saving. The bracket refuses to run without a manual exposure in the level, and takes Lit pictures only.
- LOW: the face size and mesh are read back. A failed material rebuild says the material is unsaved. Bracket offsets are rounded and named `exp0`, `exp+1`. A non-zero `r.ExposureOffset` at the start is warned about. New plan-based direction tests were added.
- The second pass found one more HIGH: the rival-volume check counted the previous run's own volume, so every re-run would have rolled back. It now skips this script's own actors; re-runs then worked in Unreal. Left as a known risk: the pictures' "levels saved" check after `set_current_level_by_name` (it passed every time).

**In Unreal (2026-11-09, 23:21–00:00 AST; UTC in the reports).** Claude opened the project by its `.uproject`. The owner ran the lines one at a time:

| # | Line | Result |
| --- | --- | --- |
| 1 | `load_level("/Game/House/Maps/L_House")` | 14 house sub-levels and the staging, map check 0 errors |
| 2 | `lighting_place.py` | passed, 149/149 checks; sub-level created, 15 actors, faces `MI_LightFace_Flush12_1100lm` and `…_1600lm`; look `day` at EV 8.5 |
| — | `s11_views.py --modes lit --exposure-offsets 1 0 -1 …` with the options inside the quotes | nothing ran: Unreal read the quoted text as a Python string, not a file. Claude's mistake in the line; the options go after the closing quote |
| 3 | `s11_views.py --modes lit --exposure-offsets 1 0 -1 --first-warmup 20` | 18/18 pictures at EV 7.5, 8.5 and 9.5: all far too bright (even at EV 9.5 the darkest 5 % of each picture was above mid-grey) |
| 4 | the same with `-1.5 -2.5 -3.5` | 18/18 at EV 10, 11 and 12; run twice by the owner, the two runs differ by 1–2 % (Lumen's own noise). The owner chose **EV 11** |
| 5 | `lighting_place.py --look day-lights-on` (after EV 11 went into the JSON) | passed, 149/149; replaced the 15 actors in the same sub-level |
| 6 | `s11_views.py --modes lit` | 6/6, lights on: warm glowing faces, little change to the sunlit room |
| 7 | `lighting_place.py` | passed, 149/149; look `day` (lights off), EV 11, left in the level |
| 8 | `s11_views.py --modes lit` | 6/6, the final daylight pictures |
| 9 | `verify_house.py --allow "Staging" "Lighting"` | 19/19; 644 house meshes as before, 668 mesh actors with the staging and the six faces |

The owner then walked through the area in Play and approved the look ("Approve the look", D030).

The owner quit Unreal; it saved nothing at quit (the log's last save is `lighting_place.py`'s). Backup from the main
checkout: `ModelVIII-20261110T041833Z.zip` (382.8 MB, 1,480 files), verified against its record from this branch. Only its
entry was copied into this branch's `unreal/archives.json`; the main checkout's copy was put back unchanged. The prune
moved `ModelVIII-20261109T142459Z.zip` to the Trash. Claude's claim on the Unreal content is released
(WORK_IN_PROGRESS.md).

## Evidence

All in [`evidence/unreal/2026-11-09-s11-light/`](../../evidence/unreal/2026-11-09-s11-light/):

- `before-after-day-lights-on.jpg`: the six views before (template light, auto exposure, from step 4), after (EV 11, lights off) and with the lights on.
- `bracket-ev7.5-8.5-9.5.jpg` and `bracket-ev10-11-12.jpg`: the two exposure brackets.
- The reports, numbered in run order: `1-`, `4-`, `6-place-*.json` (the plan, sun angles, every check), `2-`, `3-`, `3b-`, `5-`, `7-views-*.json`, and `8-house-verify-summary.json`.
- `editor-log-summary.txt`: the command lines and results from the editor log.
- The files before `4-place-…` predate the EV 11 choice: `1-place-day-ev8.5.json` is the first placement at EV 8.5, and the
  brackets' `exposure_offsets` are stops relative to it (+1 … −3.5 = EV 7.5 … 12).
- What the pictures show: real sun patches on the sofa, the floor and the dining area; soft bounce into the kitchen; white walls read white and the oak warm instead of S10's bluish walls. The cabinet handles read clearly, and the island's oak back is calm at a distance (step 3's open points). No light leaks were seen in the six views.

## Validation

- `ruff check scripts`, the eight `scripts/test_*.py` files (`test_lighting.py`: 23 tests) and `python3 scripts/check_project.py` pass (see the commit).
- In Unreal: the lines above; every placement read back 149/149 values; the house check passed 19/19.
- Not tested: frame rate with the new lights (the S10 baseline was 30.8–36.3 fps in the house), and collision during the owner's walk-through beyond what they reported. The lights-on look was judged only in daylight.

## Open questions

- The lot and its orientation (SITE-001, D029): a house across the street faces the other way.
- The fixture products, output and colour (RFI-007).
- Outside the windows there is only the sky's plain ground until the site exists (S15). On an interior lot, neighbours would shade the west side windows (RFI-005).
- The ceiling plaster shows a faint speckle close up; judge it again in the step 6 renders.
- Frame rate with the new lights: measure with `lookdev_fps.py` before the clip (step 6) or in S14.

## Next action

S11 step 6: Movie Render Queue renders of the lit area. A daytime wide still, a close surface still and a 10–15 s clip, at 1080p, from the `day` look (EV 11). Then step 7, the checklist and the owner's look decision (LOOK-001).
