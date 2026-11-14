# Session: S12 steps 3 and 4, the interior looks and the room stills

In progress: step 3's data is written and reviewed; Unreal has not run it yet.

## Identity

- Agent: Claude (Claude Code desktop), 2026-11-13.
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

## Changes

Data only (no Blender rebuild, no Unreal script changed; D039):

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

## Evidence

To follow from Unreal (reports in `work/`, copied to `evidence/unreal/2026-11-13-s12-looks/`).

## Validation

- `python3 scripts/test_lookdev_data.py`, `test_lighting.py` and the other eight suites: passed. The offsets were
  checked by hand against `lookdev_graph.mapping()` and `tile_grid()` and by the reviewer.
- `python3 scripts/check_project.py`: passed (manifest refreshed for the three data files).
- Code review (a reviewer agent, read-only): no blocking fault. Fixed from its notes: the look-dev wall's sixth row
  would have been out of frame (now a sixth column); the sconces' reach cut from 10 m to 6 m to save frame time with
  every light on (shadows kept, or light would pass through walls); the test now ties each fixture's type to its E-1
  symbol. Noted, not changed: 24 movable shadowed lights cost frame time in `day-lights-on`; stills are fine, the
  walkthrough is S14's.

## Open questions

- RFI-007 (fixture types), RFI-009 (tile products and sizes), RFI-018 (closet doors) stay open.

## Next action

The owner runs, one line at a time: `lookdev_build.py`, `lookdev_assign.py --apply` and `--check`, `lighting_place.py`
and `--check`, `verify_house.py --allow "Staging" "Lighting" "Render"`; then step 4's stills.
