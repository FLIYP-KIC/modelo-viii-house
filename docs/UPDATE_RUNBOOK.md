# Update runbook: a design change from Blender to Unreal

Written and followed in plan session S09 (2026-11-03), on a real change and a test. S10 (2026-11-04) added the look-dev materials (step 5, item 5) and the two-way Nanite rule.

- **Real change:** the carport's glass garage door (D022).
- **Test:** a throwaway copy of the master with a door moved, a wall lengthened, a handle deleted and a wall renamed, reimported and then reverted.
- **What ran in S09:** steps 1–6 and the test procedure, with groups 01, 04 and 06 reimported. Evidence is in `evidence/unreal/2026-11-03-s09/`.
- **What has not run yet:** the rollback, plan pictures, and a reimport of all 14 groups at once (see "Not yet tested").

Follow the runbook literally for every change to the house's geometry.

## What survives an update (proven in S09)

| Unreal-side work | Survives a reimport of its group? | Notes |
| --- | --- | --- |
| Material override on an imported actor, its group unchanged or changed | yes | Only with `import_house.py --reimport`, which opens each group's sub-level on its own (D021). Reimporting with `L_House` open replaced every actor and lost all four overrides (S09 rounds 1–2); the per-sub-level route kept all four (round 3) |
| Material override on an actor Blender moves | yes | Round 3: Door 3 moved back 10 cm and kept its override |
| Material override on an actor Blender renames | **no** | A rename makes a new actor; redo the override on it |
| Lights, props and other actors in the persistent level `L_House` | yes | Put all presentation work there (D021) |
| Collision and Nanite rules on meshes | yes, on existing meshes | New meshes arrive without them: always run `apply_mesh_rules.py` after a reimport. Since S10 Nanite follows the materials both ways: off for translucent materials or slots named glass or water, on for every other mesh |
| Look-dev material overrides (`lookdev_assign.py`, D023) | yes, as any actor override | S10: group 10's 2 overrides kept through a no-change reimport; the proof for changing reimports is S09's. A new or renamed object arrives without one: run `lookdev_assign.py --apply`, then `--check`, after every reimport |
| A material set on a mesh asset | yes, after a no-change reimport (S10) | A reimport that changes that mesh is untested; use actor overrides instead (D023) |
| An imported actor moved in Unreal | not tested on the per-sub-level route | In a single level (S07b) it kept its Unreal position and ignored a Blender move. Never move imported actors |

| Blender change | Arrives in Unreal? |
| --- | --- |
| Object moved | yes |
| Mesh reshaped (wall lengthened) | yes |
| Object added (the garage door) | yes, as a new actor and mesh asset |
| Object deleted | the actor goes; its mesh asset stays until `--delete-orphans` |
| Object renamed | a new actor and asset under the new name; the old actor goes; the old asset stays until `--delete-orphans` |

## Before you start

1. Check that the working tree is clean or committed (`git status`), so a bad rebuild can be undone with `git checkout`. `run_build_v3.py --force` overwrites the two tracked masters.
2. Claim the masters and the Unreal project in `docs/WORK_IN_PROGRESS.md` (AGENTS.md).
3. Confirm Unreal matches the committed exports. With `L_House` open, run `py "<repo>/scripts/unreal/verify_house.py" --output work/before-<change>.json`; it must pass every check. If it fails, Unreal holds something else, so fix that first.
4. `<repo>` is the checkout whose FBX files the SceneImport assets read. Since S08–S09 that is the Claude Code worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`. A reimport from another checkout re-points them, which is untested (HANDOFF).
5. If Unreal content changed since the newest archive, archive now (step 6). Reimports and `--delete-orphans` have no undo except an archive.

## Steps

### 1. Record the decision

- Write the answer or correction in DECISIONS.md, with its source and date.
- Update its row in RFI.md, ACCURACY_FINDINGS.md or BACKLOG.md.
- A change without a recorded reason does not go into the master.

### 2. Change the build scripts, never the .blend

The master `assets/models/Modelo-VIII-reviewed-v3.1.blend` is built by two scripted stages.

- **`scripts/build_v3.py`** (v2 → v3) holds the architectural corrections and owner design answers, each a `fix_*` step tagged with its finding or decision (for example `fix_garage_door`, D022).
  - It also calls `place_elements.py`, which places the engineer-sheet elements from `evidence/v3/element-positions.json`.
  - New geometry that could block those placement rays runs after `fix_engineer_elements`.
- **`scripts/prepare_export.py`** (v3 → v3.1) sets stable mesh names, UVs and normals. It needs no change for a geometry edit.

### 3. Rebuild and check the master (Blender, run by the agent)

```
python3 scripts/run_build_v3.py --output work/<change>/trial-v3.blend
```

Compare `work/<change>/trial-v3-record.json` with `evidence/v3/build-v3-record.json`: only the intended changes may differ. Then rebuild both stages for real:

```
python3 scripts/run_build_v3.py --force --previews assets/previews
python3 scripts/run_build_v3.py --stage export --force
python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/room-audit-v3.json
python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend --output evidence/v3/room-audit-v3.1.json
python3 scripts/run_blender_audit.py --output evidence/v3/master-audit.json
```

- The audits must not lose an `ok`, and the master audit must stay 25/25.
- Look at the change, in a preview or a render from the front camera, and keep it as evidence.

### 4. Export and find the groups to reimport

```
python3 scripts/run_house_export.py
```

- It exports all 14 groups and compares each with its previous committed record by object name, bounds, a shape fingerprint, materials and parent.
- Its last lines say **"Groups to reimport in Unreal: [...]"**. For the garage door that was `['04']`.
- A group whose FBX on disk no longer matched its record (a test export left it) is listed as well.
- **Write that list into the session record straight away.** The comparison is against the previous export, not against Unreal: running step 4 a second time before step 5 prints "none" while Unreal is still behind. If the list is lost, `git diff --name-only HEAD -- 'exports/**/export-record.json'` names the changed groups since the last commit.
- Every export rewrites all 14 FBX files (their headers carry the export time), so Git shows all of them as modified even when only one group changed. Commit them all; `check_project.py` checks each FBX against its record.
- **Blind spots:** the comparison does not see changes to UVs, normals or a face's material slot, an empty's transform, or the FBX export settings. After such a change, reimport the affected groups by hand.

### 5. Reimport in Unreal (the owner pastes each line in the Output Log, Cmd box)

1. Open the project by its `.uproject` (UNREAL_PROJECT.md), then the house: `py unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/House/Maps/L_House")`.
2. `py "<repo>/scripts/unreal/import_house.py" --reimport --only <ids>`. Each group's sub-level opens on its own for its reimport, then `L_House` reopens. If the reopen fails, the script raises.
3. `py "<repo>/scripts/unreal/apply_mesh_rules.py" --groups exports/house-v3.1/groups.json`.
4. If Blender deleted or renamed anything: `py "<repo>/scripts/unreal/import_house.py" --delete-orphans --only <ids>`.
   - It deletes only mesh assets that no record names, no actor in any loaded house level uses, and no other asset references.
   - It refuses to run unless every house sub-level is loaded.
5. Look-dev materials: `py "<repo>/scripts/unreal/lookdev_assign.py" --apply`, then `py "<repo>/scripts/unreal/lookdev_assign.py" --check`. The same pass
   keeps the Nanite fallback on the two thin floor-tile sheets and the three concrete slabs (groups 01, 02 and 03, LOOKDEV.md
   "Floor tile rendering"): after a reimport of any of them, `--check` must report `floor fallback 5/5 as expected`.
   - The check must say `passed`, with every slot but the 1 m scale cube's carrying an instance.
   - If `--apply` stops on other overrides, find out who set them before using `--force`.
   - A new Blender material has no instance yet: add it to `exports/material-map.json` and `unreal/lookdev/materials.json` (LOOKDEV.md), run `lookdev_build.py`, then apply again.
6. `py "<repo>/scripts/unreal/verify_house.py" --output work/<name>.json`. It must pass every check. Add `--allow "<label>"` for each staging actor with a mesh in the persistent level.
7. Optional, not yet run in S09: `py "<repo>/scripts/unreal/house_screenshots.py"` for plan pictures.

### 6. Back up and record

1. Quit Unreal. Copy the passing verify report to `exports/house-v3.1/unreal-import-check.json` and into the session's evidence folder. Since S10 its `materials` lists show the look-dev instances on the actors, not the Blender materials.
2. In the checkout that holds `unreal/ModelVIII/Content` (the main checkout), run `python3 scripts/archive_unreal.py --note "<what changed>"`.
3. Copy only the new archive's entry into the working branch's `unreal/archives.json`. Copy the whole file only if both checkouts are on the same commit: in S09 the main checkout's older record lacked the S08 entry.
4. Run `python3 scripts/archive_unreal.py --prune` **from the working-branch checkout**, which holds the merged record. Then run `python3 scripts/update_manifest.py` and `python3 scripts/check_project.py`.
5. Release the claims in WORK_IN_PROGRESS.md. Update STATUS, HANDOFF, CHANGELOG and a session record, then commit.

## Rollback (not yet tested)

**Blender side:**
1. `git revert` the change's commit, then rebuild nothing: the reverted commit restores the masters, records and FBX files together.
2. Step 4 would now print "none", because the records match the reverted state. Find the groups whose records changed with `git diff --name-only <bad commit> HEAD -- 'exports/**/export-record.json'`.
3. Reimport those groups (step 5).

**Unreal side,** to return to an archived state:
1. Quit Unreal.
2. Archive the current state first (step 6), so nothing is lost.
3. In `unreal/ModelVIII/`, **rename** `Content` (and `Plugins` if present) to `Content-before-restore-<date>`. Never delete them.
4. Run `python3 scripts/archive_unreal.py --restore <zip>`. It refuses to overwrite an existing `Content/`, which is why step 3 renames it.
5. Reopen Unreal and run `verify_house.py`. Reimport any group whose FBX changed since that archive.

## Testing an update without touching the master

1. Make a throwaway copy with the edits: `scripts/make_test_revision.py` with `--move`, `--stretch`, `--delete` and `--rename` (see its docstring). It saves under `work/`.
2. Export only the affected groups from it: `python3 scripts/run_house_export.py --only <ids> --model work/<copy>.blend --records work/<test>-records`. The test records stay in `work/`, but the groups' FBX files are overwritten (`check_project.py` fails until they are restored).
3. Reimport (step 5).
   - Verify with `--records work/<test>-records`.
   - Delete orphans with `--delete-orphans --only <ids> --records work/<test>-records`.
4. **Restore:** run `python3 scripts/run_house_export.py` (all groups), which lists the test's groups to reimport. Reimport them, then run the rules, `--delete-orphans` (without `--records`) and verify again. Delete the test records folder.
5. Representative Unreal-side work for such a test: `scripts/unreal/s09_overrides.py --apply`, `--check` after each reimport, then `--remove`.
6. `lookdev_assign.py` has no `--records` option: it reads the committed records, so it stops on a test's renamed or deleted objects ("actors not matched once"). Run it after the restore in item 4.

## Rules that do not change

- **Imported actors:** never move or delete them in Unreal; change the house in Blender.
- **Presentation work:** lighting, staging and cameras go in the persistent level `L_House`. Materials on imported actors survive only through `import_house.py --reimport`.
- **Materials:** only through `unreal/lookdev/materials.json`, `lookdev_build.py` and `lookdev_assign.py` (D023, LOOKDEV.md); never by editing the imported materials or meshes.
- **Mesh rules:** run `apply_mesh_rules.py` after every reimport.

## Not yet tested

- a reimport whose FBX path differs from the one stored at import (another checkout or machine);
- an actor moved in Unreal under the per-sub-level route;
- a reimport that changes a mesh carrying a mesh-asset material (a no-change reimport kept it, S10);
- a reimport of all 14 groups in one run;
- the rollback, and plan pictures since S08;
- the changes made after S09's last Unreal run: `--delete-orphans`' referencer and loaded-level checks, its `--records` option, and the reopen-failure error. The core reimport route ran in round 3.
