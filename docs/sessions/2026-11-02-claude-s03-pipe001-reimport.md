# Session: plan S03, PIPE-001 reimport proof (done with exceptions)

## Identity

- Date/time/timezone: 2026-11-02, evening, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), in per-action approval mode.
  - Blender 5.2.3 LTS ran in the background for the exports and the test copy.
  - UE 5.8.4 ran the import scripts, pasted by the owner into the Output Log. Read-only checks, the test material, the overrides, Simulate-mode traces and one viewport capture went through `unreal-mcp`.
- Human request and authorized scope: "Start S03". The owner pasted the Unreal commands, ran two Play tests and quit Unreal for the archive.
- Branch and starting commit: `agent/claude-s03-pipe001-reimport-2026-11-02`, cut from the S02 branch at `bccd681` (PR #12, stacked on #11 and #10).
- Files/claims owned:
  - no master changed; v3.1 was read only;
  - the throwaway copy `work/s03/Modelo-VIII-v3.1-s03-test.blend` was made and deleted;
  - in the local Unreal project: `L_PIPE001_PowderRoom_v31`, `/Game/House/Architecture/PowderRoom`, `/Game/House/Pipelines` and `/Game/House/Materials/MI_S03_PresentationTest`.

## Changes

- **Route change:** the plan's reimport through the v2 import's SceneImport asset would not prove what S08 needs. That import has unstable mesh names (`Cube_208`) and the default "Apply No Properties" strategy, under which S07b showed a Blender move never arrives. So the powder room was exported again from the v3.1 master and imported fresh, with stable names and the house pipeline. The v2 import stays as history.
- **`scripts/fbx_export.py`:**
  - new spec option `stable_mesh_names`: each exported mesh gets, in memory, its evaluated mesh named after the object, with modifiers cleared;
  - two new checks for it: mesh names equal object names, and so do the FBX geometry names;
  - the record now lists each mesh's name;
  - `--record` overrides the spec's record path, and `run_fbx_export.py` passes it on.
- **New export:** `exports/pipe001-powder-room-v3.1/`. Same selection as PIPE-001, plus `stable_mesh_names` and `use_custom_props` (D018).
- **New Unreal scripts:**
  - `scripts/unreal/import_fbx_scene.py`: new level from the template, import with the FBX scene assets pipeline plus `/Game/House/Pipelines/House_SceneLevel_PreserveEditorChanges`, or reimport the way the editor does. It refuses to run with unsaved levels and writes one report per run.
  - `scripts/unreal/apply_mesh_rules.py`: complex-as-simple collision on every mesh, Nanite off for glass and water slots, and no collision by default on door-leaf meshes.
- **Verify script:** `scripts/unreal/pipe001_verify.py` takes `--record` and `--output`. It checks mesh asset names when the record lists them, and runs the PIPE-001 slab, cube and toilet checks only when those objects are present.
- **New Blender script:** `scripts/make_test_revision.py` saves a copy of the master with objects moved, under `work/` only.
- **Docs:**
  - BLENDER_TO_UNREAL "Reimport procedure";
  - STATUS, HANDOFF, CHANGELOG, BACKLOG (PIPE-001 done, TOUR-001 note), VALIDATION, UNREAL_PROJECT;
  - the plan tracker, the phase-0 result and the S08 brief;
  - project.json (`stage`, `next_milestone`) and the manifest.
- **Archives:** archived after the main test (`ModelVIII-20261102T234628Z.zip`) and after the final check run (`ModelVIII-20261103T000702Z.zip`), 637 files each.
- **Decision and backlog:** D019 (provisional): door leaves get no collision. New backlog items IMPORT-001 (checkout dialogs) and IMPORT-002 (Normals review). PIPE-002 now covers testing added, deleted and renamed objects.

## Evidence

All in `exports/pipe001-powder-room-v3.1/`: `unreal-reimport-check.json` (the summary) and the three `unreal-verify-*.json` reports.

- **Exports:**
  - from master: 12/12 checks;
  - from the test copy (`export-record-test-edit.json`): 12/12, with only the lavatory, faucet and trap changed, by +0.05 m in X;
  - from master again, back to the same FBX path: 12/12.
- **First import:**
  - 30 static meshes, 9 material instances and 1 SceneImport asset;
  - every mesh asset named after its object; reimport strategy `APPLY_EDITOR_CHANGED_PROPERTIES`;
  - verify 7/7, max drift 0.0 cm, including the new name check.
  - 40 normal/tangent warnings on 20 meshes: bevelled Door 7 and Window F parts, toilet parts, the lavatory, the 7.6 mm floor finish and the 1 m cube. The Window F glass was also flagged as translucent on Nanite.
- **Overrides:** `MI_S03_PresentationTest` (BasicShapeMaterial, orange) was set on the lavatory, which Blender moves, and on `Powder room left | wall`, which it does not.
- **Collision:**
  - Play before the rules: the character fell through the floor. After `apply_mesh_rules.py`: it stood, and the walls blocked.
  - First attempt: per-actor NoCollision on the door leaf showed in the editor, but Simulate traces still hit it at 71.4 cm. The cause is `bUseDefaultCollision=true` on imported components, so the rule moved to the mesh's default instance.
  - Simulate traces afterwards:
    - doorway clear at 5 heights and 4 positions across;
    - jambs hit at 70.79 cm and the rear wall at 67.84 cm;
    - the floor hit at z 0.76 cm.
- **Reimport 1 (edit):**
  - verify 7/7 against the edited record at 0.0 cm, with the lavatory at x 284.197 cm, 5.0 cm further than before;
  - assets added and removed: none;
  - both overrides kept;
  - 30/30 meshes still complex-as-simple, Nanite still off on 2, the door leaf still NoCollision;
  - Simulate traces unchanged.
- **Reimport 2 (revert):** verify 7/7 against the master record, with the lavatory back at 279.197 cm. No asset changes. Overrides and rules kept.
- **Door width:**
  - Door 7's clear opening is 63.1 cm.
  - The Third Person capsule has radius 35 cm and half-height 90 cm; the First Person capsule has radius 34 cm and half-height 96 cm.
  - Neither template character can pass the door, which is recorded under TOUR-001 for S12.
- **Lit view:** a viewport capture of Door 7 from the corridor (`work/s03-door7-lit.png`, not committed) shows no visible shading faults. The Normals view mode cannot be set through MCP and was not inspected.
- **Checkout dialogs:** 4 "Unable to Check Out From Revision Control" dialogs appeared, at the import, both reimports and one rules run. The owner answered OK to each.
- **FBX hashes:** every export rewrites the FBX with its export time, so the hashes in the verify reports differ by run (2380d119…, 140d434e…, d4951a8c…). The committed FBX and record (b0b5b657…) are the ones the final reimport read.
- **Final check run, after the review fixes:**
  - `import_fbx_scene.py --reimport … --level …`: done, assets unchanged;
  - `apply_mesh_rules.py --check`: 30 meshes, 0 breaking a rule (`unreal-mesh-rules-check-final.json`);
  - verify: 8/8, including `no_mesh_actors_outside_record` (`unreal-verify-final.json`).
  The blend-mode test counts only the glass as translucent, because Interchange made the water material opaque, so its earlier Nanite-off is harmless.

## Validation

- Exports: `python3 scripts/run_fbx_export.py --spec exports/pipe001-powder-room-v3.1/export-spec.json` passed 12/12 (master, test copy and master again).
- Unreal: the verify script passed 7/7 three times (first import, after the edit, after the revert). The mesh rules and overrides were checked through MCP after each reimport.
- `python3 scripts/archive_unreal.py` then `--verify`: OK.
- **Code-reviewer pass:** 0 critical, 1 high, 8 medium and 6 low findings.
  - **High:** the procedure did not re-run the mesh rules after a reimport, and it overstated what was proven. Fixed: the procedure now re-runs them, and claims are narrowed to moves (S03) and shape changes (S07b). Added, deleted and renamed objects are left to S09.
  - **Medium, fixed:**
    - rule survival is now recorded by a script (`--check`);
    - every script keeps one report per run;
    - reimport requires `--level` and exactly one SceneImport asset;
    - the import builds the pipeline before the level and fails loudly;
    - translucency comes from blend modes;
    - the door policy is recorded (D019);
    - the convex-hull wording is corrected;
    - the status reads 'done with exceptions', with new backlog items;
    - the verify script catches leftover actors;
    - the test-export FBX overwrite is now warned about and written into the procedure.
  - **Low, fixed:**
    - the name check runs only for stable exports;
    - FBX geometry names are compared as sorted lists, and an Unreal name-clash check was added;
    - the HANDOFF sentence;
    - `mkdir(parents=True)`.
  - **Low, accepted:** the holder-name truncation, which fails loudly if it ever happens.
  - The final check run tested the fixed scripts. While testing the new export check, an export with `--record` overwrote the committed FBX, which is the trap the review described; it was re-exported from the master.
- `ruff`, `check_project.py`, `test_handoff_policy.py`, `test_archive_unreal.py` and /verify ran before the commit.

## Open questions

- **Walkthrough pawn:** S12 should define a pawn with a capsule radius of about 28 cm or less, so 2'-0" doors are passable. Alternatively, the owner may prefer doors modelled open. This is an owner choice for S12.
- **Normals view:** S08 or S10 should look at the 40 normal/tangent warnings in the Normals view, by hand in the editor.
- **Cleanup:** delete the superseded v2 import (`L_PIPE001_PowderRoom`, `/Game/House/PowderRoom`) and `MI_S03_PresentationTest` once S08 and S10 replace them.

## Next action

S08, the full-house export and import. Follow the reimport procedure in BLENDER_TO_UNREAL.md, with one stable-names spec per collection (D018), then archive.
