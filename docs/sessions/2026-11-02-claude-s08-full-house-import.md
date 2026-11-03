# Session: plan S08, full-house export, import and verification

## Identity

- Date/time/timezone: 2026-11-02, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS (background runs only), Unreal Engine 5.8.4. The owner ran every Unreal step by pasting `py` lines into the Output Log.
- Human request and authorized scope: "start plan session S08 (full-house export, import and verification) on a new branch from main. Handle IMPORT-001 … early".
- Branch and starting commit: `agent/claude-s08-full-house-import-2026-11-02`, cut from main at `61cfdf1` (the merge of PR #14). The session ran in a Claude Code worktree (`.claude/worktrees/modelo-viii-s08-export-22a6ad`); the Unreal project and its content live only in the main checkout.
- Files/claims owned: the Unreal content of `unreal/ModelVIII` (new `L_House` level, 14 sub-levels, `/Game/House/Architecture/*` and `/Game/House/Fixtures/*`). The Blender masters were only read.

## Changes

- **IMPORT-001, cause and fix:**
  - Cause: `LevelEditorSubsystem.save_current_level()` always asks revision control to check the level out. That happens even with revision control off (UE 5.8.4 `LevelEditorSubsystem.cpp`, `SaveCurrentLevel`), and the "None" provider cannot, so it reports "Unable to Check Out From Revision Control!" for the level.
  - Every logged message in S03 and S07b came right after that call.
  - The engine source shows the call runs in unattended mode, where the message box is logged and answered OK without showing. The log shows each one closing within 2 ms. The S03 record says the owner clicked OK four times; which boxes those were is not established.
  - Fix: `EditorLoadingAndSavingUtils.save_packages()`, which checks out only when revision control is on (`FileHelpers.cpp`, `InternalCheckoutAndSavePackages`). It is now used by `import_fbx_scene.py`, the new house scripts and `apply_mesh_rules.py`.
  - Result: 0 such messages in the whole S08 Unreal session.
- **Export (`scripts/fbx_export.py`):**
  - New spec options: `include_collections` (every object in those collections, nested included), and `skip_hidden` (hidden objects are listed in the record instead of failing).
  - `scale_reference` is now optional.
  - The re-read check recognises Blender's 63-byte name limit: Blender's FBX reader shortens `P1-014 | cleanout flush with wall, 2 in | Walk-in closet (13), bedroom 3` (72 characters), while the FBX keeps the full name.
  - The powder-room spec re-exported to `work/` gives the same objects, bounds and materials as its committed record, plus two new passing checks.
- **New export: `exports/house-v3.1/`:**
  - `groups.json` lists 14 groups: collections 01–09 and 12–15, plus group 10 (the two porch steps from collection `10 Presentation`, whose ground, driveway, walkway, cameras and lights are left for S15 and Unreal).
  - One spec, FBX and record per group, plus `export-summary.json`.
  - 626 meshes and 4 empties; the 1 m cube is in group 01; the hidden `Front carport beam` was skipped.
  - `scripts/run_house_export.py` exports every group, then checks that no object is in two groups, the cube is in one group, and all records come from one master file.
- **New Unreal scripts:**
  - `scripts/unreal/house_unreal.py`: shared helpers, including the IMPORT-001 save.
  - `scripts/unreal/import_house.py`: the persistent level `/Game/House/Maps/L_House` from the default template (template floor removed, PlayerStart at 70, −700, 110 cm, 1 m inside Door 1), plus one always-loaded sub-level per group, each imported with the house pipeline. It resumes an interrupted run, and `--reimport --only <ids>` reimports groups through their SceneImport assets.
  - `scripts/unreal/verify_house.py`: every record mesh matched once, bounds within 0.5 cm (Y negated), each actor in its own sub-level, asset names, no stray mesh actors, the house's levels saved, the cube, the three slabs' widths and tops, the three toilet facings and the D/E/F window counts.
  - `scripts/unreal/house_screenshots.py`: orthographic plan pictures from a scene capture.
- **`scripts/unreal/apply_mesh_rules.py`:**
  - takes several `--content` folders or `--groups`;
  - gives no collision to the handles of doors whose leaf has none (D019 addendum);
  - saves the levels its mesh changes mark as unsaved;
  - its report key `door_leaf` became `no_collision_by_rule`. The committed apply report comes from the run before the level saving was added, so it has no `levels_saved` key.
- **Records:**
  - BLENDER_TO_UNREAL (full-house procedure), D019 addendum and new D021, BACKLOG, build-plan tracker, UNREAL_PROJECT (opening the project), STATUS, HANDOFF, CHANGELOG, project.json, `exports/README.md`, manifest.
  - Evidence: `exports/house-v3.1/unreal-*.json` and `evidence/unreal/2026-11-02-s08-*`.

## Evidence

- **Export:** `python3 scripts/run_house_export.py` → PASSED, 14 groups, 626 meshes. Each group passed its 14–15 checks: 100 cm per FBX unit, cube 100 cm, geometry names equal to object names, unique Unreal names, re-read within 1 mm, master unchanged. FBX total 2.8 MB.
- **Import (`unreal-import-report.json`):**
  - Interchange returned True for all 14 groups.
  - Assets: 626 static meshes, 44 material instances (14 Blender materials, copied per group) and 14 SceneImport assets. Nothing removed.
  - Level pipeline strategy: `APPLY_EDITOR_CHANGED_PROPERTIES`. No Map Check was run on the imported house; the log's only Map Check lines are automatic ones on the near-empty persistent level.
- **Mesh rules (`unreal-mesh-rules-apply.json`, `-check.json`):**
  - 626 meshes complex-as-simple;
  - 37 translucent meshes with Nanite off (35 glass panes and 2 shower screens);
  - 26 with no collision: the 13 door leaves (Door 4, Door 7, 11 interior doors) and their 13 handles;
  - the read-only check: 0 meshes breaking a rule.
- **Verify, first import:** 17/17, max drift 0.0001 cm over 626 meshes (`unreal-verify-first-import.json`):
  - slabs 767.08 cm wide, with tops at 0, 259.08 and 515.62 cm;
  - toilets: GF bowl−tank (0, −33.53) cm, UF shared (0, +32.82), primary (+37.08, 0);
  - windows D 13, E 2, F 3.
- **Reimport test:** group 10 (porch steps), no Blender change (`unreal-reimport-10-report.json`). No asset added or removed. The rules run afterwards changed nothing (`unreal-mesh-rules-after-reimport.json`). Verify passed 18/18, including the new `house_levels_saved` (`unreal-import-check.json`).
- **Regression:** `pipe001_verify.py` on `L_PIPE001_PowderRoom_v31` passed 8/8 (`evidence/unreal/2026-11-02-s08-pipe001-regression.json`).
- **Walk test (owner, Play in `L_House`):** "walk test fine". The owner checked that floors hold, walls block and the stairs can be climbed. It was not recorded in detail.
- **Pictures:** `evidence/unreal/2026-11-02-s08-house-{overhead,ground-floor,upper-floor}.jpg`, orthographic, 1600×900.
  - The upper floor and the stairs are legible. The overhead view shows the roof.
  - The ground floor is partly hidden by black shadow, because the capture has no bounce light; the powder room and the ground-floor partitions cannot be picked out.
  - So the pictures are not a room-by-room proof. The verify report is the completeness evidence.
- **Warnings, by category (from the editor log of the import):**
  - "nearly zero normals / bi-normals" on 425 meshes (920 lines; IMPORT-002, now house-wide);
  - "degenerate tangent bases" on 3 meshes: `UF_shared_toilet_v2___tank_lid`, `SCALE_REF_1m_cube` and `Kitchen_sink_base_stone_top`;
  - "translucent material on a Nanite mesh" on all 37 glass meshes at import, cleared by the rules run;
  - no other warnings or errors.
- **Name mapping and materials:** `unreal-import-check.json` lists, for each object, its actor label, sub-level, static mesh asset path and material slots. Slots show the 14 Blender material names, sanitized. The 1 m cube has `WorldGridMaterial`, because it has no material in Blender.
- **Backup:**
  - `ModelVIII-20261103T025955Z.zip`, 1,336 files, 89.6 MB, marked as a milestone: the full-house baseline before S09's bulk reimport tests.
  - `--prune` moved `ModelVIII-20261102T203038Z.zip` (S02) to the Trash.
  - Both ran from the main checkout, which holds the content, so the record's `git_head` is that checkout's commit (`cbd73c4`), not this branch's.

## Problems met and how they were handled

- **Unreal would not open the project:** it was launched with only the name `ModelVIII`, so it looked in the engine folder and quit ("Failed to open descriptor file …/UE_5.8/ModelVIII/ModelVIII.uproject"). That is likely the Epic Games Launcher's tile from before the S02 move. Opening the `.uproject` by its full path works; UNREAL_PROJECT.md now says so.
- **Code review before the first run:** it found two bugs that would have stopped the first group. `EditorLevelUtils.make_level_current` takes a LevelStreaming, and `Package.is_dirty()` is not exposed to Python. It also found weak resume logic and an error that could hide the real one. All were fixed before the owner ran anything.
- **Reimport refused:** "unsaved changes in four sub-levels". The rules run's collision and Nanite changes had marked the levels that use those meshes as unsaved. The owner saved them with `save_dirty_packages`, and `apply_mesh_rules.py` now saves the levels it dirties. That path ran once with nothing to change, so its saving is not yet shown on a real change.
- **Pictures:**
  - Moving the level viewport, and then the editor's high-resolution screenshot through a camera, both captured a view before the requested change had been drawn: the ground-floor picture came out as the roof.
  - A scene capture rendered on demand works.
  - Its `hidden_actors` property refuses Python edits ("cannot be edited on templates"), so the script uses `hide_actor_components`.

## Validation

- `python3 scripts/check_project.py`, ruff, the code-reviewer passes and /verify before the commit (see the PR).
- **Second code-review pass, after the last Unreal run:** it found no code bug. Its documentation corrections are applied: the closet doors in D019, the Map Check claim, the picture description, translucent counts, line counts and the untested level-saving. The tidy-ups that followed were not re-run in Unreal:
  - `verify_house.py`: renamed helper, `--allow ""` refused;
  - `house_screenshots.py`: releases its render target, docstring;
  - `run_house_export.py`: clears the old summary first;
  - long docstring lines wrapped.

  The pictures were converted to JPEG (440 KB in all).
- **Group 10 re-exported after the Unreal runs:** `run_house_export.py --only 10` was run to test the summary fix. Each export stamps its time into the FBX, so group 10's committed FBX and record (SHA-256 `9c280e20…`) differ in bytes from the file Unreal imported (`86db0180…`, in the verify reports). Its two meshes' record bounds match the Unreal actors within 0.0004 cm. The other 13 groups' FBX files are the ones Unreal imported.
- Not tested: a Blender edit reimported into the house (S09); objects added, deleted or renamed (S09, PIPE-002); reimport from an FBX path other than the one stored at import (the SceneImport assets store this worktree's paths, see the handoff); walking through every doorway (TOUR-001); the Normals view (IMPORT-002).

## Open questions

- Which visible boxes the owner clicked OK on in S03, given the engine logs show the check-out message as answered automatically. No box appeared in S08.

## Next action

S09: the full-house update loop proof and runbook. First, re-point the SceneImport assets to the main checkout's FBX files (see the handoff).
