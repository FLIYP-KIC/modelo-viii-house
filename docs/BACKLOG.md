# Backlog and unresolved questions

Statuses describe repository evidence, not assumptions about software installed elsewhere. Resolve a row with a drawing/product reference, owner decision or recorded test. Keep its history in a session record.

| ID | Status | Work / question | Evidence / completion condition |
| --- | --- | --- | --- |
| PIPE-001 | Done 2026-11-02 (S03), with exceptions | One-room FBX import and reimport | The v3.1 powder room was imported with stable mesh names and the "Preserve Editor Changed Properties" pipeline. A 5 cm Blender edit and its revert were reimported, each time 7/7 checks at 0.0 cm drift, with no assets added or lost. Material overrides, collision, Nanite and the door rule survived both reimports. The procedure is in BLENDER_TO_UNREAL.md; evidence in `exports/pipe001-powder-room-v3.1/`. Exceptions: walking through Door 7 needs a narrower character (TOUR-001); the Normals view was not inspected (IMPORT-002); added, deleted or renamed objects are untested (PIPE-002, S09) |
| PLAN-001 | Accepted | Full-house build plan (docs/build-plan/) | S00 done 2026-11-01 (D010–D014); tracker rows updated as sessions finish |
| DRAW-005 | Positions tabulated (S05b) and placed in v3 (S06b) | Engineers' sheets: S-1…S-4, E-1…E-3, P-1…P-3, M-1 | 169 visible E/P/M and roof-drainage elements in `evidence/v3/element-positions.json` (`per <sheet>`, ±5 cm); S06 places them. Still unread: E-3 mounting notes, S-3 beams, S-4 notes. RFI-006/007/010/012 open |
| ACC-001 | Fixed in v3 (S06a, S06b) except F-08 (S16) and ST-02 (RFI-003) | v2 accuracy findings F-01…F-21. Part a (F-01…F-13): kitchen return wall, storage closet and carport right bay, pier depth, site grade, two missing door leaves, missing water heater, appliances, P/E/M and roof-drain elements. Part b (F-14…F-21): master bedroom partition, kitchen right run, wall cabinets and backsplash, three fixture offsets, mirrors and laundry shelf, window G, parapets, front slab edge | docs/ACCURACY_FINDINGS.md. v3 (S06a) fixes F-01…F-06 and F-14…F-22 (F-22 found in S06a): 156 ok, 1 wrong (ST-02, RFI-003), 12 missing (F-07, F-09…F-13 in S06b; appliance models F-08 in S16) over 169 checks. After S06b (F-23 porch canopy added; elements placed): 169 ok, 1 wrong (ST-02), 1 missing (PR-09, S16) over 171 checks; resolved when those show ok or are blocked by an RFI |
| TOOL-001 | Done 2026-11-01 (D015) | Vet and install AI/Unreal tooling (Epic Unreal plugin + engine MCP, re-review Blender MCP, scanner) | Verdicts in TOOLING_SECURITY.md; evidence/tooling/2026-11-01-s01-tool-review.json; MCP smoke test matched the PIPE-001 report |
| LOOK-001 | Planned | Living/kitchen realism reference | Owner-visible comparison with PBR finishes, edge detail, realistic lighting and recorded performance |
| DRAW-001 | Unresolved (RFI-001) | Door rough-opening vs leaf sizes | Reconcile A-6 (PDF 7), especially doors 1 and 4, against A-1 and details; no invented resolution |
| DRAW-002 | Unresolved (RFI-002: 15 × 6 7/8" = 8'-7 1/8" vs 8'-6") | Stair rise annotations vs floor-to-floor | Review A-7 and sections; current 15 equal risers reach 8 ft 6 in; guard/underside/headroom remain schematic |
| DRAW-003 | Unresolved (RFI-003) | Front glazing heads and roof/slab junction | Reconcile A-3/A-4 elevations/sections; preserve current uncertainty. S05b tabled three parts: a 19'-6" volume along the right side (A-3, A-4) missing from A-2, the 7'-1" carport opening against S-2's flush slab edge, and the front band height (ACCURACY_FINDINGS.md, part b) |
| DRAW-004 | Unresolved (RFI-004: the m² column uses ×0.3048; correct total 215.52 m²) | Printed area totals disagree | A-1 2,319.87 sq ft vs key-plan 2,313.72 sq ft; square-metre figures also suspect; do not certify quantities |
| SITE-001 | Illustrative, generic PR (D012, D017) | Actual location, north, boundaries, terrain | Build proceeds with a labelled generic Puerto Rico site, ground −0'-8" per A-3; replace it if the owner later supplies an address/survey |
| FIN-001 | Approach decided (D012) | Final finishes, appliance and fixture products | Tile-selection sheet where specified, otherwise `proposed` finishes for owner approval (first: S11); record actual product picks as they arrive |
| DETAIL-001 | Planned | Cabinet uppers, roof drainage/weatherproofing, guards | Source/detail review and modeled scope with explicit exclusions. S05b quantified the A-5 kitchen uppers, bulkhead and backsplash (F-16), mirrors and laundry shelf (F-18), and the A-2 drains, ridge and swales (F-11) |
| TOUR-001 | Planned | Continuous interactive walkthrough | Player start, suitable eye height, openings/stairs collision test, reachable rooms. S03: both template characters are 68–70 cm wide (capsule radius 34–35 cm), wider than Door 7's 63.1 cm clear opening, so the walkthrough needs a narrower pawn (radius about 28 cm). S08: `L_House` has a PlayerStart 1 m inside Door 1. The owner's Play test found floors, walls and stairs working; doorways were not checked one by one. Glass Doors 1–3 stay solid (D019 addendum) |
| TOUR-002 | Planned | Final marketing cinematics (1080p, ~90 s, music only per D010) | Approved look, native frame renders, complete decode and all-shot review; existing video is concept quality |
| PIPE-002 | Update loop proven (S09, 2026-11-03); portability open | Portable supported rebuild/export pipeline | S09 proved the update loop on the full-house layout (groups 01, 04 and 06 reimported), written up in docs/UPDATE_RUNBOOK.md. A real change (the garage door, D022) and a test (a move, a reshape, a delete and a rename) went from the build scripts through a rebuild, the audits, an export that lists the groups to reimport, the reimport, the mesh rules, an orphan clean-up and the check (19/19). Unreal-side overrides and persistent-level actors survived once reimports open each sub-level on its own (D021). Still open: validating the rebuild from a clean checkout on another machine; a reimport whose FBX path differs from the stored one (all S08–S09 reimports ran from the same worktree path); migrating the historical snippets |
| IMPORT-001 | Done 2026-11-02 (S08) | "Unable to Check Out From Revision Control" dialogs during scripted imports | Cause: `LevelEditorSubsystem.save_current_level()` always asks revision control to check the level out, even when it is off (UE 5.8.4 source). The scripts now save with `EditorLoadingAndSavingUtils.save_packages()`, which skips the checkout when revision control is off. Result: 0 messages in S08's import of 14 groups, a reimport and 4 rules runs. The engine logs show the old messages were answered automatically within 2 ms; which visible boxes the owner clicked in S03 is not established |
| IMPORT-002 | Open | Normal/tangent warnings on import | 40 warnings on 20 meshes in S03: bevelled door, window and toilet parts, the lavatory, the 7.6 mm floor finish, and the 1 m cube (no UVs). S08, whole house: "nearly zero normals/bi-normals" on 425 of 626 meshes, and "degenerate tangent bases" on 3 (UF shared toilet tank lid, 1 m cube, kitchen sink base stone top). Inspect in the Normals view, in S10 when real materials arrive; fix in Blender if they show |
| STORE-001 | Done (D013, S02) | Binary storage strategy | Git keeps config/scripts/evidence; Unreal content in dated iCloud Drive archives with recorded hashes. S02 implemented the routine (`scripts/archive_unreal.py`, `unreal/archives.json`, ignore rules) and tested a restore |

Plan sessions that close these items:

| Item | Plan session(s) |
| --- | --- |
| STORE-001, FIN-001, SITE-001 | S00 decisions; STORE-001 applied in S02 |
| PIPE-001 | S03 |
| DRAW-001…004 | S04 (RFI list) and S06 (corrections once answered) |
| PIPE-002 | S09 (update loop, done); portability later |
| IMPORT-001 (done), IMPORT-002 | S08, S10 |
| LOOK-001 | S11 |
| DETAIL-001 | S11–S13 |
| TOUR-001 | S17 |
| TOUR-002 | S19 |

Fixture issues fixed in v2 are recorded in CHANGELOG.md and archive/review-notes/revision-2-audit.md; reopening them requires new evidence, not a generic replacement script.
