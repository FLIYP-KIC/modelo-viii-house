# Session: S12 step 1, the interior survey

## Identity

- Date/time/timezone: 2026-11-12, about 16:00–17:30 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), a side session started by the session that ran S11 and
  DOOR-001. Blender 5.2.3 LTS in the background for the read-only room audit; macOS PDFKit and CoreGraphics through
  `swift` for crops and A-5's vectors; the system Python's Pillow for one figure in the scratchpad (not in any
  committed script). Unreal was not opened.
- Human request and authorized scope: the owner said "Start S12" (2026-11-12). Step 1 is read-only: survey, room by
  room, every interior S11 did not do, list what each lacks (geometry for Blender, looks for Unreal) and any drawing
  errors with checks, and propose step 2 (one Blender rebuild) and step 3 (looks). No build change until the owner
  approves.
- Branch and starting commit: `agent/claude-s12-interior-2026-11-12` from `main` at `3b3304e` (PR #20's merge), in a
  new worktree (`.claude/worktrees/lucid-euler-1d129c`).
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Changes

No geometry, no Unreal content and no material changed. Records only:

- **New findings F-42…F-48** in [ACCURACY_FINDINGS.md](../ACCURACY_FINDINGS.md) ("S12 step 1"), with 34 proposed
  checks in the room audit's format, [s12-survey-checks.json](../../evidence/v3/s12-survey-checks.json), and their
  read-only run on v3.1, [s12-survey-audit.json](../../evidence/v3/s12-survey-audit.json): 11 wrong, 23 missing,
  as expected before any fix. They are not in `room-expectations.json` yet, so the house's audit stays 225 ok of 227.
- **Two RFIs** in [RFI.md](../RFI.md): RFI-017 (the master bathroom's written dimensions are 4" short of its drawing;
  door 7's opening; how far the wall tile goes) and RFI-018 (closet doors glass or mirror).
- **HANDOFF.md:** the line that said to work only in the old worktree `modelo-viii-s08-export-22a6ad` is corrected.
  S12 runs in this worktree; before its first reimport, the no-change test (`import_house.py --reimport --only 10`)
  re-points Unreal's SceneImport assets here.
- STATUS, HANDOFF, CHANGELOG, the build-plan tracker (S12 in progress) and this record.

## What the survey compared

- **Drawings:** A-1 (PDF 2) and its vectors (`assets/plans/plan-vectors.json`); A-5 (PDF 6) blow-up plans and
  elevations 4–13, with its vectors dumped by `scripts/extract_pdf_vectors.swift` (3/8" = 1'-0", 27 points per foot,
  checked against the written 2'-8"); A-6 (PDF 7) schedules, finish schedule and closet details 3–6; A-7 (PDF 8)
  stair plans and sections; E-1 (PDF 13); P-1 (PDF 9).
- **Model:** the v3.1 export records of all 14 groups (648 objects with their bounds and materials), and the room
  audit on `Modelo-VIII-reviewed-v3.1.blend` for the proposed checks.
- **Unreal:** the records only (`unreal/lookdev/materials.json`, `unreal/lighting/lighting.json`) and DOOR-001's nine
  lit pictures of the upstairs rooms. Every surface already wears a house instance (646/647 slots); only the S11 area
  has room variants, lights and staging.

## Room by room

"Geometry" goes to Blender (step 2, one rebuild); "looks" stay in Unreal (step 3). Every room listed also gets the
approved S11 treatment (white matte plaster, the 60 × 60 cm tile floor, pale oak doors, bronze frames, clear glass).

| Room | What it has now | Geometry it lacks (Blender) | Looks it lacks (Unreal) | Drawing errors and checks |
| --- | --- | --- | --- | --- |
| Half bath (6) | WC facing +Y (D003 ok), bare wall-hung basin with an exposed trap, window F, door 7 in its drawn wall (F-31), E-1 sconce housing | The wall-hung vanity elevation 12 draws: 2'-3 1/2" wide, two drawers, top 2'-6", under a vessel bowl (F-44); 3" tile base | Porcelain and chrome (`MI_Porcelain_White` still `proposed`); the E-1 sconce as a light | F-44 (B-22), FN-03. No mirror is drawn (elevation 12 shows a blank wall): a mirror would be `staging`, the owner's choice |
| Ground-floor hall (the passage at door 3) | Floor tile, door 3 (glass) and door 7, plaster walls | The storage closet's left wall stops at 6'-9 5/8": in front of the stair a 1'-0" × 1'-2" hole opens to the carport alcove at door 4, and a 2 cm slit stays under the stair (F-46); 3" tile base along both sides (left for S12 by D033) | The stair's underside over the passage is tile, not plaster | F-46 (GF-55), FN-04. Found from the export bounds; to be seen in a picture after the fix |
| Stair (17) | 15 equal risers (RFI-002), tile-coloured step boxes, the plaster guard between the flights (F-26), v2's bronze rail at the hall end (RFI-016), window G, two E-1 sconces | A stepped 3" tile base; plaster on the steps' undersides and on the upper slab's stair-well edges (still concrete, D026). A-7 draws square steps (no nosing) and no handrail: nothing to add unless the owner wants a nosing | Tile setting-out on 11" treads and 6 7/8" risers (a stair variant, so joints follow the steps); the two sconces as lights | FN-05. RFI-002 and RFI-016 stay open. A-7's 7'-6" headroom over the passage matches the model within 1" |
| Storage closet (8) | Floor tile, door 4 (oak sliding), E-1 light housing under the stair, receptacle and switch | Its own floor piece, so it can be polished concrete with no base (A-6 row 8, like the carport) (F-47) | Polished concrete (a new instance, `proposed`); its E-1 light | F-47 (GF-56). A-1 tags room 8 "Closet", A-6 "Storage": the schedule decides the finish |
| Upstairs hall (18) and linen closet (20) | Floor tile, doors, two E-1 ceiling housings, the linen closet's two glass sliding doors (door 9) with an empty closet behind | 3" tile base; linen shelves on A-1's dashed 1'-6" line (count and heights provisional) (F-48) | Closet doors clear glass or mirror (RFI-018); two ceiling lights | FN-06, FN-12, UF-96 |
| Bedroom 1 (9) and closet 19 | Windows D, A/C head (M-1, generic), E-1 light, receptacles, smoke detector; door 8 (four glass sliding panes in one plane); three oak shelves floating 31 cm off the closet's back wall | 3" tile base; the closet's wire shelf with a hanger rod at 6'-0" (A-6 details 3–6) fixed to the wall (F-48) | Ceiling light; closet doors glass or mirror (RFI-018) | FN-07, FN-12, UF-94, UF-95. A-6's closet details are tagged "A-5" on A-6 |
| Bedroom 2 (10) and its walk-in closet (13) | Windows D, A/C head, light, devices; closet door (F-38 fixed); three oak shelves along the front wall, 8 cm off it | 3" tile base in both; wire shelves with rods along the closet's left and front walls (A-1's dashed L, 1'-6") (F-48) | Two ceiling lights | FN-08, FN-11, UF-95, UF-97 |
| Bedroom 3 (11) and its walk-in closet (13) | Windows B and D, A/C head, light, devices; doors where A-1 draws them (D035); three oak shelves 2 cm off the closet's rear wall, the wrong wall | 3" tile base in both; shelves moved to the closet's left and front walls, as A-1's dashed outline has them (D035's note), with rods (F-48) | Ceiling light (E-1 draws none in this closet) | FN-09, FN-11, UF-95 |
| Master bedroom (12) and master walk-in closet (13) | Windows A and C, A/C head, light, devices; doors (D035, D036); three oak shelves floating 11 cm off the closet's rear wall | 3" tile base in both; wire shelves with rods along the closet's rear and right walls (A-1's dashed L) (F-48) | Two ceiling lights | FN-10, FN-11, UF-93, UF-95 |
| Laundry (14) | Utility sink as an oak cabinet about 2'-11" × 2'-1", N.I.C. washer and dryer placeholders, water heater P-8 (generic), the 12" wire shelf at 5'-0" as a flat chrome board (F-18), window F | The sink as A-5 draws it, a laundry tub on legs about 1'-7" × 1'-10" (F-45); brackets under the shelf (A-6 detail 5); 3" tile base | White wire-shelf look; the washer and dryer stay `staging` until S16; ceiling light | F-45 (B-23, B-24), FN-13 |
| Shared bathroom (15) | WC facing −Y (D003 ok), vessel basin on an oak box to the floor, the mirror (F-18, a chrome box), shower floor pad, a glass screen along the whole shower that closes it | The glass as a 2'-6" panel from the laundry wall with an open entry (F-42); wall tile in the shower to 8'-0" (A-6), and behind the WC as elevation 9 draws (RFI-017); a shower head on an arm; the linear drain; the vanity wall-hung with four drawers; tile base where not tiled | Wall tile (large, about 1'-4" courses scaled, running bond; size RFI-009); mosaic shower floor; mirror look; porcelain, chrome, water; light and sconce | F-42 (B-19, B-20), B-25, B-26, B-27, FN-14 |
| Master bathroom (16) | Double vessel vanity on an oak box to the floor (1'-10" deep, F-17), windows E above it, a glass screen across the whole shower that closes it, the v2 tour's shower control, two E-1 ceiling housings and a sconce | The glass as a 2'-6" panel from the exterior wall (F-42); wall tile in the shower to 8'-0", and behind the bidet and WC as elevation 5 draws (RFI-017); shower head; linear drain; two wall-hung drawer units; tile base where not tiled | As the shared bath | F-42 (B-17, B-18), B-29, B-30, B-28, FN-15. No mirror is drawn (windows E over the vanity) |
| Master WC (in 16) | WC and bidet facing +X (D003 ok), window E, door 7 | v1's undrawn 4" wall beside the WC and vanity, which narrows the room to 5'-0" where 5'-4" is drawn and puts door 7 4" left of its drawn opening (F-43): remove it and set door 7 against the partition, or keep A-5's numbers | As the shared bath | F-43 (B-21), RFI-017: A-5's written chains here start 4" inside the outside wall |

Toilet facings were rechecked from the export bounds: half bath +Y, shared bath −Y, master WC and bidet +X (D003).
The doors were not re-measured (DOOR-001, D035, D036), except door 7, whose drawn place the survey reread (F-43).

## For the owner, in plain words

The upstairs rooms, the bathrooms, the laundry and the stair already have the right walls, doors, windows and
fixtures in the right places, and wear the approved paint and floor. What they lack falls into three groups:

1. **Things the drawings show that the model does not have:** the 3-inch tile strip along the bottom of the walls in
   every room; tile on the shower walls and a mosaic shower floor; shower heads; the bathroom vanities hung on the
   wall with drawers (the half bath has a bare basin); closet shelving with a hanging rod (the linen closet is empty).
2. **Real mistakes found:**
   - both showers have a glass wall across their whole opening, so nobody could step in; the drawings show half a
     glass panel and an open entry;
   - the laundry sink is almost twice as wide as drawn;
   - the closet shelves float in the air, a few centimetres to a foot away from the walls;
   - by the carport door, a wall stops short, leaving a small hole near the ceiling through to the carport;
   - the storage closet under the stair has tile, where the drawings ask for polished concrete;
   - in the master bathroom an extra wall that the drawings do not show narrows the toilet room by 4 inches.
3. **Drawing mistakes to ask the architect about:** the master bathroom's written measurements are 4 inches short of
   its own drawing (RFI-017), and the closet doors are glass on one table and mirror on a detail of the same sheet
   (RFI-018).

None of this is changed yet. The next step is one Blender rebuild with the list below, if the owner approves it.

## Proposed step 2: one Blender rebuild

Made in `scripts/build_v3.py` and `scripts/room_detail.py`, both masters rebuilt, the proposed checks moved into
`room-expectations.json`, then exported and reimported by [UPDATE_RUNBOOK.md](../UPDATE_RUNBOOK.md). Likely groups:
01, 02, 06, 07, 08 and 09 (six of 14). Before the first reimport from this worktree: the no-change test
`import_house.py --reimport --only 10` (its report must show `source_changed: true` and nothing added or removed).

| # | Change | Finding / check | Owner's choice needed |
| --- | --- | --- | --- |
| 1 | 3" tile base in every room A-6 lists: the half bath, the passage, a stepped one on the stair, the upstairs hall, the four bedrooms, the three walk-in closets, closet 19, the linen closet, the laundry and the bathrooms where not tiled; none in the storage closet | F-29, FN-03…FN-15 | — |
| 2 | Both showers' glass as 2'-6" fixed panels where drawn, leaving the entry open | F-42, B-17…B-20 | — |
| 3 | Wall tile on the shower walls to 8'-0", as a thin tile skin with its own Blender material so Unreal can dress it, cut around the shared shower's window F | A-6, B-25, B-29 | Also the wall behind the WC and bidet, as A-5's elevations draw? (RFI-017) Recommended: yes, as drawn |
| 4 | A generic shower head and valve in each shower, the head on an arm 2'-0" below the ceiling; a linear drain strip where A-5 hatches it | B-26, B-30 | — |
| 5 | Vanities wall-hung with drawer fronts (shared bath four, master two units of two), and the half bath's missing 2'-3 1/2" vanity under its basin | F-44, B-22, B-27, B-28 | — |
| 6 | The laundry sink as a tub on legs about 1'-7" × 1'-10" (scaled 1'-7 1/4" × 1'-9 5/8"); brackets under the wire shelf | F-45, B-23, B-24 | — |
| 7 | Closets: v2's floating oak shelves replaced by a wire shelf with a hanger rod at 6'-0", fixed to the walls along A-1's dashed outlines; shelves in the linen closet | F-48, UF-93…UF-97 | Keep a low shoe shelf? (not drawn; recommended: no) |
| 8 | The passage wall by door 3 up to the ceiling in front of the stair, and to the stair's underside under it | F-46, GF-55 | — |
| 9 | The storage closet's floor as its own piece (for polished concrete, no base) | F-47, GF-56 | Split the carport's floor too, ready for S13? (recommended: yes, same reimport of group 01) |
| 10 | Master bathroom: remove the undrawn 4" wall and set door 7 against the partition (WC wall 3'-1", derived from 5'-4" less A-6's 2'-3" opening; drawn 3'-2 1/2" + 2'-1 1/2") | F-43, B-21 | Follow the drawing (recommended) or keep A-5's written numbers until RFI-017 is answered |
| 11 | Stair: plaster on the steps' undersides and on the upper slab's stair-well edges | D026, F-28 | Add a tile nosing on the steps? (A-7 draws none; recommended: no) |

Not in step 2: bedroom furniture, curtains and the washer and dryer (S16, staging); mirrors the drawings do not show
(`staging` in Unreal if wanted); the stair handrail (RFI-016 open; nothing drawn); product choices (FIN-001).

## Proposed step 3: the looks in Unreal

Through `unreal/lookdev/materials.json` (new instances, room variants by `object_overrides`) and
`unreal/lighting/lighting.json`, after step 2's reimport. Start from the approved S11 look in every room.

| Look | How | Status to ask for |
| --- | --- | --- |
| Bathroom wall tile: large light glazed tile, about 1'-4" courses in a running bond as A-5 draws (size not written; RFI-009) | A house instance for step 2's new material (procedural grid, like the floor) | `proposed` until the owner approves a bathroom |
| Mosaic shower floors (A-6) | A variant of the floor tile on the two shower floors (e.g. 5 × 5 cm), `object_overrides` | `proposed` |
| Mirror | A variant of chrome on the shared bath's mirror | `proposed` |
| Porcelain, chrome, water in the bathrooms | Judge `MI_Porcelain_White` and `MI_Water_Still` here (still `proposed`); chrome is approved | to `approved` with the bathrooms |
| Polished concrete (storage closet; the carport in S13) | A new instance from the concrete master | `proposed` |
| White wire shelving (closets, laundry) | A new instance | `proposed` |
| Stair tile setting-out | A variant so joints follow the treads and risers | `proposed` |
| Closet doors: clear glass (schedule) or mirror (detail) | Glass as now, or a mirror variant on doors 8 and 9 | the owner's choice (RFI-018) |
| Ceiling plaster | Try a finer or weaker bump, as noted at the S11 approval | — |
| Light | The 18 E-1 fixtures in these rooms (13 ceiling lights, 5 wall sconces) in `lighting.json`, off in `day`, on in `day-lights-on` (RFI-007 types assumed, as D030) | with the room stills |

New textures are probably not needed (the tiles are procedural, as the floor is). Any download still needs the
owner's approval, TOOLING_SECURITY.md and an ASSET_SOURCES.md row (D014).

**What this Mac can reach (D008), honestly:** mirrors, glossy tile and shower glass reflect softly and coarsely with
software Lumen, as the S11 notes found for the rear glass doors; there is no Path Tracer on Mac. The upstairs rooms in
DOOR-001's pictures read washed out at the living room's EV 11, so step 4's stills will need their exposure
bracketed room by room (S14 tunes the whole house). Small rooms (the half bath, the closets, the WC) leave little
room for a camera: their stills will be wide-angle.

Step 4: a still per room (about 13), the phase 3 checklist, the owner's approval, the backup and the records.

## Evidence

- [s12-survey-checks.json](../../evidence/v3/s12-survey-checks.json): the 34 proposed checks (B-17…B-30, GF-55,
  GF-56, UF-93…UF-97, FN-03…FN-15), each with its sheet, page, expected value and reasons.
- [s12-survey-audit.json](../../evidence/v3/s12-survey-audit.json): their run on v3.1 (input SHA-256 in the report).
- [s12-survey-findings.jpg](../../evidence/v3/s12-survey/s12-survey-findings.jpg): nine panels, the drawing crops
  behind F-42…F-48 and a side-view diagram of F-46 drawn from the export bounds.
- [A5-master-bath-plan.png](../../evidence/v3/s12-survey/A5-master-bath-plan.png): A-5's master bathroom plan for
  F-43 (rendered at 2.2 px per point).
- Measured from vectors: A-1's shower panels (x 1.422–2.184 m; y 9.526–10.288 m); A-5's master bathroom wall faces
  (177.3, 190.9, 334.9 and 343.9 pt) against its dimension ticks (186.4, 199.8, 249.4, 274.2, 334.9, 343.9 pt) and
  WC wall (190.9–277.5 pt); A-5's laundry sink outline (146.8–190.2 × 552.7–601.4 pt) and elevation 12's vanity
  (1113.3–1174.9 × 266.8–310.1 pt, floor at 242.6 pt); A-1's dashed closet outlines (y 12.472; x 0.609 and y 10.617;
  x 2.463; x 1.828 and y 5.232; y 5.918 and x 7.061 m), each the dashed line's own coordinate; the strips they leave are
  1'-6" deep, except bedroom 3's left strip, 1'-4" from the wall's inner face.
- Source-verified: everything in the findings table. Scaled, not written: the half bath vanity's size, the laundry
  sink's size, the vanities' height off the floor, the wall tile's course height. Not seen in Unreal: F-46 (bounds
  only).

## Validation

- `python3 scripts/run_room_audit.py --spec evidence/v3/s12-survey-checks.json --output evidence/v3/s12-survey-audit.json`
  with Blender 5.2.3 LTS: ran, 11 wrong and 23 missing of 34, as expected before any fix. Keyword checks test presence only
  (one object per room); step 2 adds measured checks for the new pieces. The house's own audit
  (`room-expectations.json`) was not changed and not re-run: v3.1 is unchanged.
- `python3 scripts/check_project.py`: see the commit's run (recorded in the PR).
- Not run: Unreal (nothing to change in step 1), the master audit (no model change), the code-reviewer agent on
  scripts (no script changed; a review agent checked this record's claims against the data before the commit).

## Open questions

- RFI-017 and RFI-018 (new); RFI-002, RFI-007, RFI-009, RFI-011 and RFI-016 stay open.
- The owner's choices in the step 2 table (rows 3, 7, 9, 10, 11).
- F-46 is found from bounds only; confirm it in a picture after the fix.

## Next action

Show the owner the survey and the step 2 list; wait for approval before any build change. Then step 2 in this
worktree: claim the two masters in WORK_IN_PROGRESS.md, change `build_v3.py` and `room_detail.py`, rebuild, move the
accepted checks into `room-expectations.json`, audit, export; in Unreal, first the no-change test
(`import_house.py --reimport --only 10`), then the reimport of the listed groups, mesh rules, look-dev apply and check,
and `verify_house.py --allow "Staging" "Lighting" "Render"`. No claim is held; Unreal is closed and matches backup
`ModelVIII-20261112T191905Z.zip`.
