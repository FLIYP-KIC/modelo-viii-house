# Session: plan S11, the living/kitchen reference room (LOOK-001), paused after step 2

## Identity

- **Date/time/timezone:** started 2026-11-05 14:44, America/Puerto_Rico. Report file names inside `work/` carry UTC times.
- **Agent/tool:** Claude Code desktop app (Claude Opus 5.5), with Unreal Engine 5.8.4 on the owner's M4 Mac mini (16 GB). The owner runs every Unreal step by pasting `py` lines into the Output Log; the agent reads the editor log and reports, and looks at the Unreal window by screen capture.
- **Human request and authorized scope:** "Start S11" on a new branch from main, after PR #18 and #19 were merged at the owner's request.
  - Presentation materials go on imported actors or in the persistent level; imported geometry is never moved or edited in Unreal.
  - Textures and models are free/CC0 only (D014), each downloaded only after the TOOLING_SECURITY.md checks, an ASSET_SOURCES.md entry and the owner's approval.
  - Be honest about the realism this Mac can reach (D008).
- **Owner answers during the session:**
  - furnish now or later: a few `staging` pieces in the living, dining and kitchen during S11; the whole house stays in S16 (D025);
  - start step 1 (the `py` line was run five times; see Evidence);
  - approve the step 2 list, all six items ("Approve the list", 2026-11-06; D026);
  - run step 2's seven Unreal lines one at a time. Line 1 was pasted twice, and the mesh-rules line ran once more by accident before line 4; both are harmless (see Evidence). Then line 7 ran a second time to test the floor flaw, and the owner quit Unreal;
  - stop for today (2026-11-06, about 18:10): "Make sure all of our logs in the repository are up to date. I am going to give chatgpt some time to work on it now and complete some works and steps." The session is paused after step 2 and handed over (see Hand-over).
- **Branch and starting commit:** `agent/claude-s11-living-kitchen-2026-11-05` from main at `da326b9`, in the Claude Code worktree used since S08.
- **Files/claims owned:** claimed in WORK_IN_PROGRESS.md: the v3 and v3.1 masters (rebuilt by scripts only) and the Unreal content of `unreal/ModelVIII` (main checkout). **Released** at the hand-over on 2026-11-06 (the table is back to "None").

## S11 steps

The session works in steps, each with its own owner gate. They map to the plan's S11 tasks (phase-3-realism.md) like this:

| Step | Plan task | What | State |
| --- | --- | --- | --- |
| 1 | Task 1, first half | Inspection: compare the area with A-5 and A-6; the Normals-view check (IMPORT-002) | done |
| 2 | Task 1, second half | Blender detail and the fixes F-27…F-29, both rebuild stages, audits, export, reimport (UPDATE_RUNBOOK.md) | done 2026-11-06 (D026); it found the floor flaw that step 3 starts with |
| 3 | Task 2 | Materials (instances in `materials.json` only), after the floor flaw | next; not started (paused 2026-11-06) |
| 4 | Task 3 | A few `staging` pieces (D025) | — |
| 5 | Task 4 | Light and manual exposure | — |
| 6 | Task 5 | The 1080p stills and clip (Movie Render Queue) | — |
| 7 | Task 6 | Checklist and the owner's look decision | — |

## Changes

- **Plan:** D025 (a few staging pieces in S11). phase-3-realism.md: S11 gains the staging task before the light, step 1 names the Normals-view check, and S16 notes D025. The plan change log has the row.
- **Inspection pictures:** `scripts/unreal/s11_views.py` (new, read-only). It opens `L_House` if needed, then for each spot moves the level viewport camera, waits, and takes a HighResShot in Lit and in World Normal. It checks the view-mode enum and the background preference before changing anything, and puts back the camera, view mode, game view and that preference afterwards, each on its own. Six `s11` spots with ids are in `unreal/lookdev/views.json`; `scripts/test_lookdev_data.py` checks their ids and that they sit inside the ground floor.
- **Findings:** ACCURACY_FINDINGS.md gains an S11 review section with F-27 (island depth), F-28 (ceilings) and F-29 (tile base).
- **Records:** BACKLOG (IMPORT-002, LOOK-001), STATUS, HANDOFF (also: the main checkout is at `da326b9`), CHANGELOG, project.json's date, WORK_IN_PROGRESS (claim), the manifest.
- **Step 2, Blender (D026; the full list is in CHANGELOG, 2026-11-06):**
  - `scripts/room_detail.py` (new, pure geometry) shapes the cabinet doors, drawers, handles and toe kicks, the backsplash band and tile, and the tile base. `scripts/test_room_detail.py` (new, in CI) checks it, including that its bounds match the build record and that no handle reaches into another cabinet.
  - `build_v3.py`'s new `fix_reference_room` places them after the engineer elements, with F-27 (island), F-28 (ceilings) and F-29 (tile base). It stops with an error if a slab's empty slot is already in use or a cabinet has no bevel.
  - Two new Blender materials with `proposed` instances (`materials.json`, `material-map.json`, LOOKDEV.md), and a fourth row on the look-dev sample wall (`views.json`).
- **Step 2, build fix:** the objects the build adds get their world matrix at once. Until now, 18 rows of `build-v3-record.json`, for objects added since S06a (the F-16 kitchen cabinets, the jamb returns and others), logged local bounds, and the review scenes clipped those objects using stale positions. Their rows and the review previews changed for that reason too.
- **Step 2, look-dev fix:** `lookdev_graph.clear()` replaces the single `delete_all_material_expressions` call (see Evidence, line 1). `scripts/test_lookdev_graph.py` (new, in CI) checks it against a stand-in with the same half-delete behaviour, and checks that `rebuild()` clears before it builds.
- **Step 2, records:** D026; ACCURACY_FINDINGS (F-27…F-29 fixed); the room audits and expectations; the master audit; the export records; `exports/house-v3.1/unreal-import-check.json` (a copy of `6-verify-after.json`); the Unreal evidence in `evidence/unreal/2026-11-06-s11-step2/`; `unreal/archives.json`; STATUS, HANDOFF, BACKLOG, CHANGELOG; project.json's date; WORK_IN_PROGRESS (the claim now names the v3 master too); the manifest.

## Evidence

- **Drawings:** A-5 (PDF page 6) kitchen plan and elevations 1–4, read at 7200 px with `scripts/render_pdf_pages.swift`; A-6 (PDF page 7) finish schedule; A-1 (PDF page 2) ground floor. The island crops are `evidence/drawing-crops/A5-kitchen-plan-hi.png` and `A5-elevation-4-hi.png`.
- **What A-5 shows that the model lacks** (for the step 2 list):
  - base cabinets with slab doors, vertical bar handles, a four-drawer stack on the sink run and three drawers between two doors on the island's aisle face, over a recessed toe kick;
  - wall cabinets with doors and handles (a pair of lift-up doors in the middle of the sink wall) and a 1'-6" cabinet over the refrigerator;
  - a 4" band above the worktop under a 1'-8" linear-tile backsplash (the model has one 2'-0" stone panel);
  - the microwave, convection oven and refrigerator, which are N.I.C. and stay `staging` placeholders until S16 (PR-09).
- **Step 1, first picture run** (`work/s11-step1/run1-interrupted/`, 4 of 12; `work/` is not in Git, so runs 1–4 are described here, not stored): the editor was closed during the run (`CLOSE_SLATE_MAINFRAME` at 19:13:28 UTC, after the second spot), so the run wrote no report. The script had changed nothing. Seen in the 4 pictures:
  - Normals view: the kitchen pieces shade smoothly, with no black patches or faceting; the bevelled worktop edges blend correctly.
  - The ground-floor ceiling is the upper slab's underside, `Upper floor slab | 6 in`, whose one material is `Concrete`, so it renders as form-work concrete (`MI_Concrete_Exposed`). A-6 specifies 3/8" smooth cement plaster with white matte paint on ceilings.
  - Near the camera the floor shows a hard-edged band of that concrete. Step 1 put it down to the screen-traced reflection of the ceiling in the 0.35-roughness tile. **Step 2 showed that was wrong:** the band stayed after the ceilings turned to plaster (see step 2, line 7).
  - The worktop reads as plain white plastic; the cooktop's chrome burners read as two discs and two holes.
  - `EditorSetViewportRealtime(True)` raised a handled ensure ("No realtime override was found"); the call was removed from the script.
- **Runs 2–4** (19:37, 19:47 and 21:50 UTC; reports in `work/s11-step1/run*-no-pictures.json`): each issued its first HighResShot and stopped after 20 s with no picture, while the editor dropped to about 3 frames a second. Each picture was written minutes later (19:40, 20:00), when the editor drew again. Cause, from the engine source (EditorEngine.cpp, UE 5.8): with the editor preference "Use Less CPU when in Background" on (the default), every tick adds a realtime override that stops all viewport drawing while the editor is not the front app, and the owner had switched back to the chat app after pasting the line. The script now turns that preference off in memory for the run and restores it afterwards, never saving it.
- **Run 5** (22:13 UTC, `evidence/unreal/2026-11-05-s11/1-step1-views.json` and two contact sheets): `passed`, 12 of 12 pictures in 54 s, with the owner back in the chat app. The preference was on before the run (`throttle_in_background_before: true`). That it, the camera and the view mode were put back rests on the script's restore code, which logs any failure; the report has no separate "restored" flag, and the run logged none. The editor preference files were unchanged by the run (`1-step1-editor-settings.txt`: SHA-256 before and after).
  - **Normals view (IMPORT-002):** no visible shading fault in this area: smooth, even colours on every surface in all six views, with no dark patches, faceting or seams; the bevelled worktop edges and the kitchen sink base's stone top (one of the three "degenerate tangent" meshes) shade cleanly in Lit too. The World Normal view shows normals, not tangent bases, so the tangent warnings are covered only by how the normal-mapped surfaces look in Lit.
  - **Contact sheets:** each shows, left to right and top to bottom, the report's order: kitchen-wide, kitchen-island, kitchen-sink-wall, kitchen-from-living, living-to-dining, dining-wall-base.
  - **Lit view:** the concrete ceiling (F-28) everywhere, and a hard-edged concrete band on the floor near the camera (first taken for its reflection; not one, see step 2, line 7); a bluish cast overall (template sky light, auto exposure); dark speckles in the plaster (dining wall, close up); oak grain coarse and high-contrast; the stainless sinks are mirror chrome and show the oak cabinets above them; the worktop reads as plain white plastic; no tile base at the wall foot (F-29); the ceiling fixtures are plain white boxes.

- **Step 2 export (2026-11-06 13:3x UTC):** `run_house_export.py` printed "Groups to reimport in Unreal: ['01', '02', '03', '09']" (01: 5 tile-base pieces added; 02, 03: the slabs' ceiling material; 09: 9 objects added, 10 changed). 644 meshes, up from 630.
- **Step 2, Unreal line 1, `lookdev_build.py` (17:06:17 and again at 17:06:34 UTC, pasted twice):** both runs `passed`, "6 masters, 20 instances, 10 textures", with `MI_Tile_KitchenBacksplash` and `MI_Metal_CabinetHardware` created and every master's final compile free of errors (reports `work/lookdev-build-materials-20261106T170626Z.json` and `…170642Z.json`). But the reports showed a fault in the S10 script:
  - **Master materials keep orphaned nodes.** The node count of each master grew with each run, M_Arch_Opaque 124 (S10's last run) → 185 → 216, M_Arch_Wood 85 → 127 → 148, M_Arch_Metal 72 → 107 → 125, M_Arch_Ceramic 71 → 106 → 123, M_Arch_Glass 4 → 5 → 6. Cause, from the engine source (MaterialEditingLibrary.cpp, UE 5.8): `DeleteAllMaterialExpressions` deletes from the array it is looping over, so one call removes about half the nodes. The leftovers are not wired to the material's outputs, so the materials rendered as built, but every parameter name now existed twice or more.
  - **"Failed to compile Material … Missing Saturate input / StaticSwitchParameter Missing A or B input" warnings:** 392 in the first run and 401 in the second (an earlier count here said about 280), all logged while the masters were being rebuilt and none afterwards; the S10 run logged none. The likely cause is the duplicated parameter names: when a parameter name appears more than once, Unreal passes its value on to the other nodes with that name (Material.cpp `PropagateExpressionParameterChanges`), and that compiled the half-built graph.
  - **Fix:** `lookdev_graph.clear()` calls the delete until no node is left (and stops with an error if a call removes none), and logs how many it cleared; `scripts/test_lookdev_graph.py` (new, in CI) checks it against a stand-in with the same half-delete behaviour.
  - **Rerun with the fix** (17:13:06 UTC, `evidence/unreal/2026-11-06-s11-step2/1b-lookdev-build-after-fix.json`; the first run is `1a-…`): `passed`, "6 masters, 20 instances, 10 textures". Each master was cleared in 2–7 passes (M_Arch_Opaque's 216 nodes in 7, where the stand-in takes 8, so Unreal's loop removes a little more than half). The node counts are back to S10's (Opaque 124, Wood 85, Metal 72, Ceramic 71, Glass 4), and the run logged no compile warning, which supports the cause above.
- **Step 2, Unreal lines 2–7** (2026-11-06, UTC times). Evidence is in `evidence/unreal/2026-11-06-s11-step2/`, numbered by line, with `editor-log-summary.txt`:
  - **Line 2, reimport** (`import_house.py --reimport --only 01 02 03 09`, 17:16): the four groups were reimported, each sub-level opened on its own.
    - Group 01 gained 5 meshes (the tile base). Group 09 gained 9 meshes (7 handle sets, 2 backsplash tiles) and 2 imported material instances (the two new Blender materials). Groups 02 and 03 kept their asset counts, since only the slabs' second slot is new. Nothing was removed.
    - 160 "nearly zero normals / bi-normals / tangents" warnings were logged on 79 meshes. Unlike the stair session, the new pieces are among them, and so is `Ground_floor_finish` (IMPORT-002).
  - **Line 3, mesh rules** (17:17): 644 meshes in 14 folders, 14 rule changes (the 14 new meshes), 0 breaking a rule. The accidental repeat at 18:54 changed nothing; its report stays in `work/`.
  - **Line 4, look-dev `--apply`** (18:54): `passed`. 646 of 647 slots have an instance (the 1 m scale cube is the expected exception), and 16 changed: the 14 new meshes and the two slabs' new plaster slots. The two new instances were saved after their first use on Nanite meshes.
  - **Line 5, look-dev `--check`** (19:45): `passed`, 646/647, 0 changed, 0 mismatched.
  - **Line 6, verify** (19:46): 19/19 passed, 644 mesh actors, largest drift 0.0001 cm (tolerance 0.5 cm). It is copied to `exports/house-v3.1/unreal-import-check.json`.
  - **Line 7, pictures** (`s11_views.py`, run 1 at 19:46 and run 2 at 21:45): `passed` both times, 12 of 12 pictures in 55 s each. The run 1 contact sheets are `7a-views-run1-lit.jpg` and `-normal.jpg`, in the same order as step 1's.
    - **The step 2 detail shows as built:** doors and drawers with their reveals, bar handles and pulls (the lift-up pair's long pulls included), toe kicks, the backsplash's stone band and linear tile, the 3" tile base, white ceilings, and the island's smaller cabinet under the overhanging top. World Normal is smooth on all of it, with no dark patches or faceting.
    - **For step 3 (materials):** the oak grain is coarse and high-contrast on the new doors; the sinks are mirror chrome; the plaster has dark speckles close up; the worktop reads as plain white; one handle beside the refrigerator reads dark; the backsplash tile courses still have to be checked against the band (`TileOffsetV_cm`). The bluish cast is the template light and auto exposure (step 5).
  - **Floor flaw, found in line 7:** parts of the tile floor render as the slab's form-work concrete, with the board joints and tie holes of `concrete_wall_008`, the texture of `MI_Concrete_Exposed`.
    - **Which parts changes with the camera, and between runs from the same cameras.** In kitchen-wide, run 1 had tile near the camera and concrete beyond it, and run 2 had concrete everywhere. In kitchen-from-living, run 1 had concrete near the camera and run 2 had tile there. In those two Lit pictures, 27.7% and 16.3% of the pixels changed by more than 24 of 255 between runs. In the other four Lit pictures the change was under 2%, and in every World Normal picture it was 1.1% or less. The patch edges run straight across the picture, and between them the floor is a fine dotted mix of tile and concrete (`7b-run1-run2-lit-compare.jpg`: run 1, run 2, and the difference ×4; `7b-floor-kitchen-wide-run1-run2.jpg`).
    - **The geometry as exported is right:** in the v3.1 master and in group 01's exported FBX, `Ground floor finish` is one 8-face box over the whole 7.67 × 15.98 m footprint. Its top is at 0.0076 m facing up; its bottom and the top of `Ground slab | footprint A-1` are both at 0.0 m. In Unreal, verify's check passed, but it compares mesh bounds, not faces or slots.
    - **Not a reflection:** the ceilings are plaster now.
    - **Probably not Nanite's position precision:** automatic precision never goes coarser than 1/16 cm (NaniteEncode.cpp, `AUTO_MIN_PRECISION`). This comes from reading the source, not from a test.
    - **What it looks like:** two surfaces competing at almost the same depth (z-fighting), with the winner changing from frame to frame. Either Unreal draws the finish's top lower than 7.6 mm above the slab, or it drops that face at times; a material or Nanite cause is not ruled out either. None of these is established.
    - **Not caused by step 2:** step 1's pictures show it too.
    - The plan's S11 checklist forbids z-fighting (phase-3-realism.md), so S11 cannot close with it.

## Validation

- `python3 -m py_compile` and `ruff check` on the new script; `python3 -m unittest scripts/test_lookdev_data.py` (8 tests, OK).
- `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py`: PASS.
- No Blender or Unreal content was changed, so no room audit, export, reimport, verify or backup was needed for step 1.
- **Step 2, Blender:** both rebuild stages; room audits 181 ok / 1 wrong / 1 missing of 183 on v3 and on v3.1 (the open two are ST-02 and PR-09, as before); master audit 25/25; export 14 groups and 644 meshes, listing groups 01, 02, 03 and 09 to reimport.
- **Step 2, Unreal:** lines 1–7 as in Evidence. The look-dev check and verify passed (646/647, 19/19).
- **Step 2, checks run before the commit:** `test_room_detail.py` (18 tests), `test_lookdev_graph.py` (4), `test_lookdev_data.py` (8), `test_archive_unreal.py` (17, 1 skipped), `test_run_house_export.py` (8), `test_handoff_policy.py` (6), all OK; `ruff check scripts` clean; `update_manifest.py`, then `check_project.py`: PASS.
- **Step 2, backup:** `ModelVIII-20261106T215346Z.zip` (steps 1 and 2), 1,394 files, 168.9 MB, made from the main checkout after the owner quit Unreal. Only its entry was copied into this branch's `unreal/archives.json`, and the main checkout's copy of that file was restored, so main is clean. `--verify` passed. `--prune`, run from this branch, moved `ModelVIII-20261103T215420Z.zip` to the Trash and marked it pruned. Five are kept: the three newest (one of them the S10 milestone) and the two older milestones.
- **Hand-over backup:** `ModelVIII-20261106T220956Z.zip`, made with `--milestone` before the hand-over (AGENTS.md, D020), Unreal still closed. Its SHA-256 and tree hash equal those of `…215346Z.zip`, so the content was unchanged. `--verify` passed; `--prune` moved nothing. Six are kept: the three newest and three older milestones.

## Code review

**First pass**, on `s11_views.py` before the owner ran it, and on the plan changes. No CRITICAL findings:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | HIGH | The view-mode calls set every pane of the level editor, but only the active pane's mode was read back | The docstring and start line state that the run needs the default single viewport |
| 2 | MEDIUM | If `unreal.ViewModeIndex` were missing, the restore would fail at its first line and skip the rest | Preflight check before any change; each restore step in its own try |
| 3 | MEDIUM | `get_level_viewport_camera_info` can return `(False, …)`, which the check did not catch | Handled |
| 4 | MEDIUM | `editor_set_viewport_realtime(True)` cannot switch Realtime on | Removed (it also raised a handled ensure in run 1) |
| 5–13 | LOW | `_running` not cleared if the report write failed; no stop when Play starts; a weak file-size check; no first-warmup option; ids not validated; level left open unsaid; `work/` not in Git; a possible label in the World Normal pictures (none appeared); warmup bounds | All done except the label, which did not appear |

**Second pass**, after the background-preference change. No CRITICAL or HIGH findings. The preference is the class default object the engine reads each tick, and nothing in its change path writes a config file. One MEDIUM: if the setup after the preference change raised, nothing would be put back. Fixed: the three changes come last, in a guarded block that restores and re-raises. LOW items also done: the timeout message says the request stays queued; the run folder is removed if the run never starts; "keep part of the window visible, do not minimize".

**Third pass**, on the whole staged change before the commit. No CRITICAL findings:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | HIGH | "Step 2" in the docs meant the Blender half of plan task 1, but a plan reader would take it as task 2 (materials); HANDOFF promised a step list the record did not have | The "S11 steps" table maps each step to its plan task; task 1 in phase-3-realism.md names F-27…F-29; the findings column, HANDOFF and CHANGELOG say which half of task 1 |
| 2 | MEDIUM | "No fault from the import warnings" claimed more than World Normal shows (normals, not tangent bases) | Reworded to "no visible shading fault" in BACKLOG, STATUS, HANDOFF, CHANGELOG and here; the contact sheets' order is stated |
| 3 | MEDIUM | The settings-file hashes and runs 1–4 had no committed evidence; the restore had no flag in the report | Hashes in `1-step1-editor-settings.txt`; runs 1–4 marked as described, not stored; the restore claim says it rests on the script's code |
| 4 | MEDIUM | "wrong (provisional reading)" is not a severity used elsewhere | "wrong"; "provisional" stays in the fix cell |
| 5 | LOW | The model name in WORK_IN_PROGRESS and this record | Kept: this session runs on Claude Opus 5.5 |
| 6 | LOW | The claim is broader than step 1 needs | Kept as the session-wide claim, with its 2026-11-08 check-in |
| 7 | LOW | The test fails with a KeyError if `s11` is missing | A clear assertion first |

**Fourth pass**, on step 2's Blender change and export before the owner ran the Unreal lines. It found no CRITICAL or HIGH issue (tests and `ruff` clean; Blender and Unreal not run by the reviewer):

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | MEDIUM | `fix_ceilings` filled the slab's empty slot without checking that no face used it | It stops if a face uses the slot, and checks afterwards that no face is on an empty slot |
| 2 | MEDIUM | A cabinet without a bevel would stop the build with a bare `StopIteration` | A named error ("no bevel modifier") |
| 3 | MEDIUM | The test's v3 bounds were copies nothing tied to the model, and nothing checked that handles clear the other cabinets | `test_bounds_here_match_the_build_record` and `test_handles_clear_every_other_cabinet` |
| 4 | MEDIUM | 18 earlier rows of the build record changed too (the world-matrix fix), but the docs described only the new rows | Said in CHANGELOG and here |
| 5 | LOW | The Blender stand-in colour of the backsplash tile differed from its instance | Aligned: (0.72, 0.70, 0.66) in both |
| 6 | LOW | The tile courses may be cut at the band and under the wall cabinets | Left for step 3 (`TileOffsetV_cm`) |
| 7 | LOW | The sample wall's fourth row may fall outside the look-dev camera | Left until `lookdev_level.py` runs again |
| 8 | LOW | `build_v3.py` is 688 lines, near the 800-line limit | Noted: move S11's glue out before more is added |

**Fifth pass**, on `lookdev_graph.clear()` before line 1 was rerun. It approved the change, with no CRITICAL or HIGH issue. It confirmed from the engine source that the count is exact after each delete, and that the loop ends or raises. Two MEDIUM: a new line over 120 characters (wrapped), and that the report's node counts are the only sign of the fix (the rerun showed them flat at S10's values). Three LOW: a raise mid-clear leaves a half-cleared master, which is acceptable because it fails loudly; no test of `rebuild()` itself (added); a long comment line in the test (wrapped).

**Sixth pass**, over the whole step 2 change before the commit, with every number checked against the reports and the editor log. It found no CRITICAL or HIGH issue, and all checks and tests passed:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | MEDIUM | CHANGELOG, STATUS, HANDOFF and BACKLOG said the floor flaw's geometry "is right, so" the cause is in Unreal's drawing. Verify compares bounds, not faces, and a material or Nanite cause is not ruled out | Reworded to the evidence: the Blender and FBX geometry is right, verify's bounds pass, the cause is not established; this record's flaw notes say the same |
| 2 | MEDIUM | The normals warnings named 79 meshes, not 82 (the count had included two unparsed tangent lines) | 79 in the log summary, here and in BACKLOG |
| 3 | LOW | The plan tracker still showed S11 as `proposed` | "in progress (steps 1–2 of 7 done)" |
| 4 | LOW | CHANGELOG did not say the two v3 review previews were regenerated | Added under "Build fix" |
| 5 | LOW | This record's file name carries 2026-11-05 but holds 2026-11-06 work too | Kept: one record for the session's PR |

## Open questions

- **The floor flaw** (Evidence, line 7): its cause in Unreal. Step 3 starts with one reviewed, read-only test at the kitchen-wide spot:
  - a picture of the base colour buffer, which tells a surface problem from a lighting one;
  - a picture with Nanite switched off for that run only (a console variable, not saved);
  - the floor finish's and the slab's bounds and Nanite settings as Unreal holds them.
- The owner approved the island reading (F-27) as `provisional`: A-5 gives no dimension for the cabinet or the overhang.
- RFI-007 (light fixture types) and RFI-009 (tile products) stay open; S11 uses `proposed` choices.

## Hand-over (2026-11-06)

The owner stopped the session after step 2 and is giving the project to ChatGPT for a while. The state it hands over:

- **Git:** everything is committed and pushed on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20 (not merged; CI passed on the step 2 commit `e66ca50`; this hand-over is the commit after it). main is still `da326b9` and has none of S11.
- **Work from this branch, or a branch made from it, not from main.** main's `exports/house-v3.1/` FBX files are from before step 2, and main's `lookdev_graph.py` lacks `clear()`. A reimport or a `lookdev_build.py` run from main would put the pre-step-2 house back in Unreal, or grow orphan nodes in the masters again.
- **Unreal:** the content is in the main checkout's `unreal/ModelVIII` and holds the step 2 state; Unreal is closed. Its newest backup is the milestone `ModelVIII-20261106T220956Z.zip`. The main checkout's `unreal/archives.json` lacks the two 2026-11-06 entries until PR #20 is merged. After a new backup there, copy only its entry into the working branch's record and prune from that branch, as this session did.
- **FBX paths:** the SceneImport assets store this Claude worktree's FBX paths (`.claude/worktrees/modelo-viii-s08-export-22a6ad`). A reimport from another checkout is untested. Do a no-change `--reimport --only 10` there first and check its report (HANDOFF.md).
- **Claims:** released. Claim in WORK_IN_PROGRESS.md before writing the masters or Unreal content.
- **The owner's working rules for this project** (Identity above), which the next agent should keep:
  - plain language and tables;
  - one `py` line at a time, for the owner to paste into Unreal's Output Log;
  - a code review before any new Unreal script runs and before every commit;
  - a backup after Unreal changes, with Unreal closed;
  - never edit imported geometry in Unreal, the v2 master, or Unreal content in Git;
  - free/CC0 assets only, after the TOOLING_SECURITY.md checks and the owner's approval;
  - merge only when the owner asks.
- **Not kept in the repository:** the scratch scripts used to compare the two picture runs and to probe the floor in Blender. The method and numbers are in Evidence (line 7); the pictures themselves are in `work/` (not in Git) and in the evidence contact sheets.

## Next action

- Step 3: first the floor test above and its fix, made in Blender or through Unreal settings, never by editing imported geometry. Then the materials in `materials.json`, with the step 2 picture notes (oak grain, sinks, plaster speckles, worktop, handle, tile courses). Each Unreal line is reviewed before the owner runs it. Whoever continues (ChatGPT or Claude) should start from the hand-over above and HANDOFF.md.
