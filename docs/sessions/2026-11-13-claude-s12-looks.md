# Session: S12 steps 3 and 4, the interior looks and the room stills

Done: run in Unreal and approved by the owner on 2026-11-16 (D039), "Approve, concrete later"; backed up (`ModelVIII-20261116T204744Z.zip`);
the claim is released. S12 is done.

## Identity

- Agent: Claude (Claude Code desktop), 2026-11-13 to 2026-11-16.
- Branch `agent/claude-s12-looks-2026-11-13`, from `origin/agent/claude-s12-interior-2026-11-12` at `db17fc9` (PR #21,
  open), in the worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Unreal content: the main checkout, on `main` at `3b3304e`, matching `ModelVIII-20261113T190940Z.zip`.

## Step 3: the owner's decisions

Proposed one at a time, in plain language, before any change.

| # | Look | Owner's answer |
| --- | --- | --- |
| 1 | Bathroom wall tile pattern: running bond (as A-5 draws, a master change) or stacked (data only) | **Keep stacked** |
| 2 | Shower-floor mosaic (a variant on the two shower floors, `object_overrides`): 5 × 5 cm or 2.5 × 2.5 cm | **5 × 5 cm** |
| 3 | Polished concrete in the storage closet (`MI_Concrete_Polished`): keep the stand-in and judge it on the still, or lighter now | **Keep and judge** |
| 4 | Wire shelving (`MI_Metal_WireShelving`): plain white, or wire lines painted on the boards (see-through wire would be Blender geometry, later) | **Plain white** |
| 5 | Shared bath mirror: a mirror variant of chrome first (data only), or also a reflection capture with a local reflection setting (a script change) | **Mirror version first**; the capture only if the still is still black |
| 6 | `MI_Porcelain_White` and `MI_Water_Still`: keep and judge on the bathroom stills, or change now | **Keep and judge** |
| 7 | Stair tile: one piece per tread and riser (a variant with no joints on the 15 tread objects), or two pieces per tread and 28 cm riser pieces | **One piece per step**; the landing and the stair's tile base keep the floor tile |
| 8 | Closet doors 8 and 9 (RFI-018): clear glass as the schedule, or mirror (a Blender material change and a reimport, since a glass-master slot cannot take a metal variant) | **Clear glass**; RFI-018 stays open |
| 9 | Ceiling plaster: a ceilings-only variant of `MI_Plaster_WarmWhite` (normal 0.35 → 0.15) on `Upper floor slab \| 6 in` (group 02) and `Roof slab \| 5 in nominal` (group 03), or the whole house (0.2) | **Ceilings only**; the walls keep the approved look |
| 10 | The 18 E-1 fixtures of these rooms in `lighting.json`: 13 ceiling lights (1,100 lm; 800 lm in the two walk-in closets and the storage closet) and 5 wall sconces (450 lm, a small face under the housing, shining down), 3000 K, off in `day`, on in `day-lights-on` (RFI-007 types assumed) | **Approve the lights** |
| 11 | After the first stills (step 4): the shared bath's mirror still renders black at a grazing angle with the silvered variant. Try a reflection capture with a local reflection setting (a script change), or accept it for now | **Accept it for now**; the silvered variant stays, the black is a software Lumen limit (D008) noted for S14 |
| 12 | The shower mosaic did not show on the shower floors. First idea: build each room variant straight from its master (a build-script change) | **Build direct**; it did not help and was undone (the idea was wrong) |
| 13 | Found with `r.Nanite 0` (temporary): Nanite drew the upper floor's 16 m × 8 mm tile sheet over the 2 cm shower floors and drains. Switch Nanite off on that one sheet, as S11 did on the ground floor | **Yes, same fix** |
| 14 | After the checklist (below): approve the S12 looks and the 18 lights, the storage closet's concrete staying `proposed` for S13; or fix the concrete first (a plain smooth grey, no download) | **Approve, concrete later** |

## Step 4: the runs in Unreal

The owner ran each line in the Cmd box, one at a time; the Output Log and the `work/` reports were read after each.

- 2026-11-14: `lookdev_build.py`, `lookdev_assign.py --apply` and `--check` (676/677 slots), `lighting_place.py` (`day`,
  509/509 read-back checks), `verify_house.py --allow "Staging" "Lighting" "Render"` (19/19), the first `s12` stills in
  `day` (0, -1) and `day-lights-on` (-1, -2). The shared bath's mirror rendered black (decision 11), and the shower floors
  showed the 60 cm floor tile, not the mosaic.
- 2026-11-14 to 16: the diagnosis below (the `s12-check` spots, a read-only probe, `r.Nanite 0` and back to `1`).
- 2026-11-16: `lookdev_build.py`, `lookdev_assign.py --apply` (the upper floor finish: `disallow_nanite` False → True) and
  `--check` (676/677 slots, 0 mismatched, floor fallback 2/2); the `s12-check` views (mosaic and drains show with Nanite
  on); the 18 `s12` stills in `day-lights-on` at -1 and -2 (36/36), `lighting_place.py` back to `day` (509/509), the 18 in
  `day` at 0 and -1 (36/36); `verify_house.py` 19/19 (toilet facings included). Unreal is left in `day`, `r.Nanite 1`.

## Step 4: the hidden shower floors

The first stills showed the 60 cm floor tile where the 5 × 5 cm mosaic should be. Ruled out in turn: the override (on both slots), the values (read back), the geometry (the shower floor's top, 262.1 cm, is 2.3 cm above the floor tile's), hiding and draw distance (a read-only probe), and the variant's parent (building it on its master changed nothing; undone). The chrome drains were missing too. With `r.Nanite 0` both mosaic and drains appeared; with Nanite on, the group 02 upper floor finish drew over them. `lookdev_assign.py` now keeps the component-level Nanite fallback on both floor sheets (`FLOOR_FALLBACKS`), and with Nanite on elsewhere the mosaic and drains show. The drains are 6 cm linear strips along a shower wall; projecting their corners into each camera found them in the picture where they were missing before ([before and after](../../evidence/unreal/2026-11-13-s12-looks/s12-step4-shower-floor-fix.jpg)).

## Step 4: the checklist and the approval

The checklist ([phase 3](../build-plan/phase-3-realism.md)) on the 72 pictures at full size (18 spots; `day` at 0 and -1,
`day-lights-on` at -1 and -2) and close crops:

| Check | Result | What was looked at |
| --- | --- | --- |
| Scale | pass | 12 mosaic squares across one 60 cm floor tile; the 60 × 40 cm wall tile, doors, basins and steps read at real size |
| Materials | pass, one problem | Tile, oak, chrome, glass, porcelain and the toilets' water read right; the ceilings are smooth (the S11 stipple note is closed); the shelves plain white. **The storage closet's concrete** reads as a formed concrete wall laid flat (round tie holes, panel lines: Concrete Wall 008), not a polished floor |
| Light | pass, with notes | No leaks at corners; windows show sky; sun patches on the bedroom floors; the ceiling lights read as warm squares. With the lights on, a few tiny bright points on the corners of bedroom 1's closet-door frames: highlights (pure white, gone with the lights off; a hole would show the grey closet behind). The -1 and -2 brackets differ little. The faint horizontal bands are the capture's, seen before |
| Geometry | pass | Both shower floors show the mosaic and their drains; nothing floating, intersecting or flickering. The shared bath's mirror is dark at the spot's grazing angle (decision 11) |
| Accuracy | pass | `verify_house.py` 19/19 after the last change (2026-11-16 20:30), toilet facings included; no Blender or FBX change in steps 3-4 |
| Honesty | pass | The S12 variants and lights were `proposed` until the approval; `MI_Concrete_Polished` stays `proposed`; fixture types are assumptions (RFI-007) |
| Motion | not applicable | No clip in S12 |

The owner saw the [18 rooms in `day`](../../evidence/unreal/2026-11-13-s12-looks/s12-looks-day-exp0.jpg), [six
close-ups](../../evidence/unreal/2026-11-13-s12-looks/s12-step4-closeups.jpg) and the table, with a note on the Mac's limit
(software Lumen, D008: the mirror and soft shadows), and chose **"Approve, concrete later"** (decision 14):

- `unreal/lookdev/materials.json`: `approved` are `MI_Tile_BathWall`, `MI_Porcelain_White`, `MI_Water_Still`,
  `MI_Metal_BrushedChrome`, `MI_Metal_WireShelving` and the four room variants; `MI_Concrete_Polished` stays `proposed`,
  with the reason in its `why`. `status` is not written to Unreal, so nothing needs rebuilding.
- `unreal/lighting/lighting.json`: a note that the 18 S12 fixtures are approved.

## Backup

The owner quit Unreal; `archive_unreal.py` in the main checkout made `ModelVIII-20261116T204744Z.zip` (510 MB, 1,582 files), which
verifies; its entry was copied into this branch's `unreal/archives.json` and the main checkout's file put back; `--prune`
from this branch moved `ModelVIII-20261112T011107Z.zip` to the Trash. The project matches the new archive. Its record's
`git_head` (3b3304e) is the main checkout's, which holds the Unreal content; the data and scripts Unreal ran came from this
branch (dc3ccc3). The claim on the Unreal content is released (WORK_IN_PROGRESS.md).

## Changes

Step 3, data only (no Blender rebuild, no Unreal script changed; D039):

- `unreal/lookdev/materials.json`: `MI_Tile_BathWall` set out from world position (a full course on the shower floors'
  top, z 2.62128 m; a vertical joint at the master shower's corner, x 1.4224 m); `MI_Metal_WireShelving` stays plain
  white. New room variants, each `proposed`, placed by `object_overrides`: `MI_FloorTile_Ceramic_ShowerMosaic` (5 × 5 cm,
  the two shower floors), `MI_FloorTile_Ceramic_StairPiece` (no tile grid, the 15 treads), `MI_Metal_Chrome_Mirror`
  (silvered, 0.9, roughness 0.08, the shared bath's mirror), `MI_Plaster_WarmWhite_Ceiling` (normal 0.15, the two
  ceiling slabs).
- `unreal/lighting/lighting.json`: fixture type `wall_sconce_led` (a 9 cm face under the housing, shining down, 6 m
  reach) and the 18 fixtures of the S12 rooms.
- `unreal/lookdev/views.json`: the look-dev sample wall is 6 × 5 (room for 28 instances); `L_LookDev` is not rebuilt in
  this session.
- `scripts/test_lighting.py`: every interior fixture lit once (the porch, carport and front-wall lights wait for S13);
  a fixture's type follows its E-1 symbol; every type casts shadows.

Step 4 (2026-11-14 to 16):

- `scripts/unreal/lookdev_assign.py`: `FLOOR_FALLBACKS` replaces the single ground-floor setting, so the same
  apply/check/remove cycle keeps the component-level Nanite fallback on the group 01 ground floor finish and the group 02
  upper floor finish; the reports' `floor_fallbacks` replaces `ground_floor_fallback`; a missing or doubled sheet fails
  the run (decision 13).
- `unreal/lookdev/views.json`: eight more `s12` spots (the bedrooms, the master bedroom, bedroom 2's walk-in closet, the
  storage closet and a look down into each shower) and the `s12-check` set (the two shower floors and the shared bath's
  mirror), 18 `s12` spots in all.
- `unreal/lookdev/materials.json` and `unreal/lighting/lighting.json`: the approval (above).
- Docs: LOOKDEV.md (the S12 approval, the room variants, the notes, "Floor tile rendering" for both sheets),
  LIGHTING.md (the 18 S12 fixtures and the sconce type), UPDATE_RUNBOOK.md and HANDOFF.md (the second fallback),
  DECISIONS.md (D039: decisions 11-14), STATUS.md, CHANGELOG.md, BACKLOG.md.
- Tried and undone (not in the change): restating the static switches in the variants, and building each variant from
  its master (decision 12).

## Evidence

`evidence/unreal/2026-11-13-s12-looks/` (paths shortened to `<repo>`, `<project>` and `~`):

- `s12-looks-day-exp0.jpg`, `-day-exp-1.jpg`, `-lights-on-exp-1.jpg`, `-lights-on-exp-2.jpg`: the 18 spots in each set;
  `s12-step4-closeups.jpg`: the six close-ups the owner saw; `s12-step4-shower-floor-fix.jpg`: both shower floors before
  the fix, with `r.Nanite 0`, and fixed.
- The final runs in order: `1-lookdev-build-materials.json`, `2-lookdev-assign-apply.json`, `3-lookdev-assign-check.json`,
  `4-lighting-place-lights-on.json` (2026-11-14), `5-views-s12-lights-on.json`, `6-lighting-place-day.json`,
  `7-views-s12-day.json`, `8-verify-house.json`.
- The diagnosis: `diag-1-probe-shower.json` (the read-only probe: the shower floors, drains and the sheets covering the
  master shower floor's centre), `diag-2-views-nanite-on-broken.json`, `diag-3-views-nanite-off.json`,
  `diag-4-views-fixed.json`.
- The full-size pictures stay in `work/s11-views-20261116T194434Z` (lights on) and `…201916Z` (day) on the owner's Mac.

## Validation

- `python3 scripts/test_lookdev_data.py`, `test_lighting.py` and the other eight suites: passed. The offsets were
  checked by hand against `lookdev_graph.mapping()` and `tile_grid()` and by the reviewer.
- `python3 scripts/check_project.py`: passed (manifest refreshed for the three data files).
- Code review (a reviewer agent, read-only): no blocking fault. Fixed from its notes: the look-dev wall's sixth row
  would have been out of frame (now a sixth column); the sconces' reach cut from 10 m to 6 m to save frame time with
  every light on (shadows kept, or light would pass through walls); the test now ties each fixture's type to its E-1
  symbol. Noted, not changed: 24 movable shadowed lights cost frame time in `day-lights-on`; stills are fine, the
  walkthrough is S14's.
- Step 4: before the owner ran the changed `lookdev_assign.py` and the probe, a reviewer agent read both: no critical or
  high fault; its one high note (the probe evaluated some reads before guarding them) was fixed before the run. In Unreal:
  apply and check passed (floor fallback 2/2), 72/72 stills, `verify_house.py` 19/19 (above).
- Step 4, offline: the ten test suites passed; `check_project.py` passed after `update_manifest.py`; a code-review pass
  on the whole step 4 change before the commit (a reviewer agent, read-only): no critical or high fault. Fixed from its
  notes: LOOKDEV.md's S11 sentence now gives the new totals (19 `approved`, 6 `proposed`); a docstring line re-wrapped.
  Noted, not changed: with a groups file that loads only one of the two floor levels, the log reads "floor fallback 1/2
  as expected" while the report lists the other under `floor_fallbacks_not_checked` with a warning (as the single sheet
  did before); older evidence reports keep the old key `ground_floor_fallback`.

## Open questions

- RFI-007 (fixture types), RFI-009 (tile products and sizes), RFI-018 (closet doors) stay open.
- The storage closet's concrete (`MI_Concrete_Polished`, `proposed`): S13 sets it with the carport. A real polished-floor
  texture would be a new CC0 download (TOOLING_SECURITY.md, ASSET_SOURCES.md and the owner's approval first); the
  no-download option is a plain smooth grey.
- The shared bath's mirror stays dark at grazing angles (software Lumen, D008); S14 may try a reflection capture.

## Next action

S12 is done: every interior is dressed, the storage closet's concrete left `proposed` for S13 with its reason. Next plan
session: S13, the exterior envelope (the owner's choice when to start). PR #22 (stacked on PR #21) is retargeted to
`main` once PR #21 merges; merge only when the owner asks.
