# Session: plan S09, the full-house update loop and the glass garage door

## Identity

- Date/time/timezone: 2026-11-03, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS (background runs only) and Unreal Engine 5.8.4; the owner ran every Unreal step by pasting `py` lines into the Output Log.
- Human request and authorized scope: "Start S09 after the update". This came after the owner answered the carport question (a glass sectional garage door, D022) and kept the walkthrough and the accuracy work.
- Branch and starting commit: `agent/claude-s09-update-loop-2026-11-03`, stacked on `agent/claude-rfi-update-2026-11-03` (PR #16, which records D022). The session ran in the Claude Code worktree used for S08.
- Files/claims owned: the Blender master (rebuilt by script), and the Unreal content of `unreal/ModelVIII` (groups 01, 04 and 06 reimported).

## Changes

- **Garage door (D022):** `scripts/build_v3.py` gained `add_boxes`/`boxes_mesh` and `fix_garage_door`, run after the engineer elements so it cannot affect their placement rays.
  - The door has four sections, each a 2" bronze frame around six clear glass lites. It fills the modelled carport opening between the inner faces of the two front columns: 19'-0" × 8'-0" (x 1.5728–7.365 m, 0.0076–2.4384 m high), 4.5 cm deep at y 0.140–0.185 m. The constants are literal in the script; if RFI-003 or RFI-014 moves the opening, they must be updated with it.
  - Provisional under RFI-014; tracks and opener not modelled.
  - Both master stages were rebuilt; a front render is in `evidence/v3/2026-11-03-s09-garage-door-front.jpg`.
- **`scripts/fbx_export.py`:** each exported mesh's record row gained `geometry`, holding vertex and face counts and a SHA-256 of the evaluated world-space vertices (0.1 mm) and faces.
- **`scripts/run_house_export.py`:**
  - compares each exported group with its committed record (added, removed or changed objects) and prints "Groups to reimport in Unreal";
  - flags a group whose FBX on disk no longer matched its record;
  - test mode `--model work/<copy>.blend --records work/<dir>`.
- **`scripts/make_test_revision.py`:** `--stretch NAME AXIS DELTA`, `--delete NAME`, `--rename OLD NEW`; `--move` is no longer required.
- **`scripts/unreal/import_house.py`:**
  - `--reimport` opens each group's sub-level on its own, then reopens `L_House` (see Findings);
  - `--delete-orphans --only <ids>` deletes mesh assets that no record names and no actor uses.
- **`scripts/unreal/verify_house.py`:** `--records <work folder>` for test records; new check `no_orphan_mesh_assets` (19 checks).
- **`scripts/unreal/s09_overrides.py` (new):**
  - `--apply` sets actor material overrides on two walls, the ground floor finish and Door 3's jamb, and adds a point light and a staging prop (engine cube) in `L_House`;
  - `--check` compares with the applied state;
  - `--remove` takes them out.
  - It calls `actor.modify()` before `set_material`, which otherwise does not mark the sub-level as changed.
- **Docs:**
  - new UPDATE_RUNBOOK.md;
  - D021 reimport amendment;
  - BACKLOG PIPE-002;
  - BLENDER_TO_UNREAL;
  - build-plan tracker;
  - exports/README;
  - STATUS, HANDOFF, CHANGELOG, project.json, manifest and `unreal/archives.json`.

## Evidence

All Unreal reports are in `evidence/unreal/2026-11-03-s09/`; the final check is also `exports/house-v3.1/unreal-import-check.json`.

- **Master rebuild:**
  - The trial build's record had 251 changes against the previous 249, the difference being the door's 2 objects, with every other change identical.
  - The real rebuild: v3 `BUILT: 251 changes`, v3.1 `BUILT: 391 meshes renamed`, with box projections 595 → 597.
  - Room audit unchanged on v3 and on v3.1 (169 ok, 1 wrong ST-02, 1 missing PR-09); master audit `PASSED: 25 checks`.
- **Export:**
  - The first export after the rebuild listed `CHANGED group 04: 2 added` and "Groups to reimport in Unreal: ['04']".
  - Two further exports, which added the fingerprints, then reported none, showing that the fingerprints are stable between exports.
- **Round 1 (`round1-*`):**
  - `--apply` saved `L_House` and sub-levels 01, 04 and 06.
  - Reimport of 04: 2 assets added (the door), none removed.
  - Rules: the 2 new meshes, glass with Nanite off, and `levels_saved` `L_House_04_GF_Openings`, the first real run of S08's level-saving. The rules ran again after rounds 2 and 3 (`round2-mesh-rules.json`, `round3-mesh-rules.json`).
  - Verify 18/18.
  - Overrides: the Door 3 jamb override was lost, and the other three were untested because their groups had not been reimported.
- **Round 2, the test (`round2-*`):**
  - The test copy's export listed group 04 (1 removed, 6 changed: the Door 3 parts) and group 06 (1 added, 1 removed, 1 changed).
  - Reimport of 01, 04 and 06: the renamed wall's asset was added.
  - Verify against the test records 18/18 at 0.0001 cm: the deleted handle and the old wall name left no actor, and Door 3 had moved +10 cm.
  - Overrides: all four lost, including the floor's (group 01, no change). The light and the prop survived.
- **Round 3, the fix and the revert (`round3-*`):**
  - The overrides were reapplied, and groups 01, 04 and 06 were reimported from the master with the sub-level opened on its own; no assets were added or removed.
  - `--check` passed, with all four overrides kept and the Door 3 jamb moved −10 cm (the revert arrived).
  - `--delete-orphans` deleted `Under-stair_closet_side___wall_renamed_S09`.
  - `--remove` cleared the overrides and actors.
  - Final verify: 19/19, 628 mesh actors.
- **Messages:** 0 "Unable to Check Out" messages and 0 Python errors in the editor log. The command list and counts are in `editor-log-summary.txt`. The first export after the rebuild, which listed group 04, was read from its console output and is not stored.
- **Backup:**
  - `ModelVIII-20261103T215420Z.zip`, 1,338 files, 89.7 MB.
  - `--prune` moved `ModelVIII-20261102T234628Z.zip` (S03) to the Trash. Kept: the S03-final and S08 milestones, and this archive.

## Findings

- **Reimport with streamed sub-levels:**
  - Interchange (`InterchangeTaskCreateSceneObjects.cpp`, `InterchangeSceneImportAsset.cpp`) looks up the previous actor and factory node by the import level's world package. A streamed sub-level's world is `L_House`, while the SceneImport asset recorded each actor under its sub-level package (`L_House_04_…`).
  - So no actor was found, and each was spawned again and the old one removed. Blender edits arrived, but every Unreal-side change on imported actors was lost.
  - Opening the sub-level on its own makes the lookup match (round 3). The D021 amendment records this.
- **Blender deletes and renames:** Interchange removes the actor but leaves its static mesh asset. Hence the orphan check and `--delete-orphans`.
- **`set_material` and saving:** it does not dirty the sub-level, so the code reviewer's suggested `modify()` was needed for the overrides to be saved.
- **Backup record:**
  - The main checkout (which holds the Unreal content) is still on the branch before S08, so its `unreal/archives.json` lacked the S08 entry.
  - Copying its whole record after archiving dropped that entry, and its `--prune` judged against the short list (it moved nothing).
  - The record was rebuilt from this branch's copy plus the new entry, and pruned again from this checkout.

## Validation

- Three code-reviewer passes:
  - **Before the Unreal run:** it found bounds-only change detection that would have reported "nothing to reimport" after a test, the staging prop failing verify without `--allow`, unsaved overrides from `set_material`, and the order of `--apply`'s checks. All fixed before any Unreal step.
  - **Before commit:** it found no error in the Unreal results, and confirmed every number against the evidence. It found gaps in the runbook, all fixed:
    - a rollback that could not run (`--restore` never overwrites), now written to rename `Content` aside;
    - "groups to reimport" that is relative to the previous export, now with a check before starting, a "record the list" rule and a Git route for rollbacks;
    - claims beyond what ran;
    - missing preconditions (a clean tree, the WORK_IN_PROGRESS claim, the `<repo>` path);
    - the detection blind spots.
  - The same review also led to these changes:
    - `--delete-orphans` now also refuses assets with other referencers and runs only with every house sub-level loaded, and gained `--records`;
    - a failed reopen now raises;
    - a mistyped `--records` folder is refused;
    - `check_project.py` checks every FBX against its export record (CI);
    - new `scripts/test_run_house_export.py` (8 tests, added to CI).
  - These post-run changes were not re-run in Unreal (UPDATE_RUNBOOK.md, "Not yet tested").
  - Noted, not changed: added objects log local-space "after" bounds in `build-v3-record.json`, as all earlier "added" entries do; the export records hold their world bounds.
- Also run: `check_project.py`, `test_handoff_policy.py`, `test_archive_unreal.py`, `ruff`, and /verify.
- **Not tested:**
  - a reimport whose FBX path differs from the stored one (every reimport ran from this worktree);
  - an actor moved in Unreal under the sub-level route;
  - a material set on a mesh asset under the sub-level route;
  - the whole house (all 14 groups) reimported at once.

## Open questions

- RFI-014: the garage door's size, header and headroom. The door is modelled at the 8'-0" opening (RFI-003 default).

## Next action

S10, the look-dev foundation. Before working from another checkout, run a no-change reimport there (HANDOFF).
