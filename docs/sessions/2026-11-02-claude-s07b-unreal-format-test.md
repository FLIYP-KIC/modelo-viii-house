# Session: plan S07b, Unreal-side FBX/USD format test

## Identity

- Date/time/timezone: 2026-11-02, morning, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS ran in the background for the exports. Unreal Editor 5.8.4 ran the test script; the owner pasted it into the Output Log. Read-only checks and the USD cleanup went through the `unreal-mcp` server on 127.0.0.1:8100.
- Human request and authorized scope: "S07b, Unreal is open". During the session the owner approved:
  - enabling the USD Importer plugin for the test, and disabling it again unless USD won;
  - switching this session from bypass permissions back to per-action approval, as BLENDER_TO_UNREAL.md's MCP rule requires.
- Branch and starting commit: `agent/claude-s07b-unreal-format-test-2026-11-02`, cut from the S07a branch at `90e6a10` (PR #10, not yet merged).
- Files/claims owned: no master or binary model changed; v3.1 was read only. In the owner's local, untracked Unreal project, the session wrote:
  - `/Game/Tests/S07b`;
  - the `ModelVIII.uproject` plugin list: USDImporter added, then removed.

  `/ModelVIII/` was added to the local `.git/info/exclude` so it cannot be staged by accident.

## Changes

- **New script:** `scripts/unreal/s07b_format_test.py`, run in the Unreal editor. Three passes, each in its own level:
  - FBX with the default scene pipelines;
  - FBX with the level pipeline's reimport strategy set to "Preserve Editor Changed Properties";
  - USD through the USD Importer's stage importer.

  For each pass it records the first import, then makes the six `UNREAL_EDITS`, each on an object whose Blender change is known. It copies the Blender-edited export over the source file and reimports. For each edited object it records whether the Blender change arrived and whether the Unreal edit survived. It stops first if a level outside `/Game/Tests/S07b` has unsaved changes.
- **Blender side:** `scripts/format_test.py` and `scripts/run_format_test.py` gained `--edit`. It applies three edits in world space, in memory:
  - `Powder room rear | wall` moved +10 cm in X;
  - `Under-stair closet left | wall` moved +10 cm in X;
  - `Kitchen stair wall | wall`'s mesh raised 5 cm.

  The edited copy goes to `work/format-test/edited/`. Both scripts write `source-objects.json` and `edits.json` beside the exports, and the launcher guards keep the plain and edited copies apart.
- **New evidence:** `evidence/v3/unreal-format-test.json`. It is the final run's report without the per-actor rows, plus input hashes and the list of earlier runs.
- **Docs:**
  - DECISIONS D018 confirmed, with S08 conditions;
  - STATUS, HANDOFF, CHANGELOG, BACKLOG (PIPE-001), VALIDATION;
  - BLENDER_TO_UNREAL (reimport strategy and route), TOOLING_SECURITY (USD row);
  - the plan tracker and change log, the phase-1 result and the phase-2 S08 brief;
  - project.json stage and the manifest.
- **Unreal project (local, not in Git, D013):**
  - kept `/Game/Tests/S07b/Maps/L_S07b_FBX` and `L_S07b_FBX_PRESERVE`, their content folders and `Pipelines/S07b_SceneLevel_PreserveEditorChanges` as references for S03 and S08;
  - deleted the USD level and its 99 assets before the plugin is unloaded.

## Evidence

From `evidence/v3/unreal-format-test.json`, final run 2026-11-02T16:47:23Z, engine 5.8.4-58902052.

| | FBX, default | FBX, Preserve Editor Changed Properties | USD, stage importer |
| --- | --- | --- | --- |
| First import | 92 of 92 matched once; bounds within 0.005 cm with Y negated (Y kept: 2481.6 cm off); 92 static meshes, 10 material instances, 1 SceneImport asset; 92 of 92 slot names = Blender materials; 22 of 22 parents; UVs on all; collision `CTF_USE_DEFAULT`, 0 simple shapes | same | 1 actor with meshes (`root`, 74 static mesh components); 64 static meshes, 20 material instances, 1 texture; 0 objects matched |
| Raised mesh + Unreal mesh-slot material | raise arrived (+5.0 cm); material kept | same | edit not possible (0 matching actors) |
| Moved wall + Unreal override | move **not** arrived (0.0); override kept | move arrived (+10.0 cm); override kept | as above |
| Moved wall + Unreal 50 cm move up | Blender move not arrived; Unreal move kept | Blender move **not** arrived; Unreal move kept | as above |
| Unedited-in-Blender objects with Unreal edits | override, move and mesh material kept | same | as above |
| Whole level after reimport | 103 actors before and after, no duplicates; 92 of 92 asset paths unchanged; unedited objects within 0.005 cm | same | 12 entries for 9 actors (3 repeated entries, `root` among them); 68 static meshes, 30 material instances |

- **Mesh asset names:** 54 of 92 equal the object names (sanitised). The 38 bevelled meshes carry `_001`…`_003` (`Kitchen_island_001`), matching the FBX geometry names `Kitchen island.001` (D018 condition).
- **USD mesh count:** Blender reads 92 meshes back from the same `.usdc` (S07a round trip), so the drop to 74 components and 64 meshes happens in Unreal's USD importer. The cause was not investigated.
- **Log:**
  - bevelled meshes logged "nearly zero normals/bi-normals" warnings;
  - `Kitchen_sink_base_stone_top_001` logged degenerate tangents;
  - each FBX import and reimport raised an "Unable to Check Out From Revision Control" dialog for the level, with revision control disabled, and the owner clicked OK.
- **Earlier runs**, listed in the evidence file:
  - run 1 hit a missing Python method;
  - run 1 also found no USD translator in Interchange; it lives in the separate, experimental InterchangeOpenUSD plugin;
  - in run 3, `InterchangeManager.reimport_asset()` on the SceneImport asset left the level without its actors. The editor's Reimport (`AssetDefinition_InterchangeSceneImportAsset.cpp`) uses `import_scene` with `ReimportAsset` set, and later runs use that;
  - runs 2–4: `--reset` left `.umap` packages until levels were deleted explicitly;
  - run 5 was complete, but the code review showed its Unreal edits were all on objects Blender did not change, and that no USD edit had been made. The edit cases were redesigned and run 6 is the record.

## Validation

- **Blender exports:** `python3 scripts/run_format_test.py --record work/format-test/format-test-record.json` and `python3 scripts/run_format_test.py --edit` both RAN. The FBX/USD Blender round trips match S07a's. Exactly the three edited objects' bounds changed, as intended.
- **Launcher guards:** `--out work`, a plain export into `work/format-test/edited` and `--edit` with the baseline record are each refused.
- **Unreal:** `py ".../scripts/unreal/s07b_format_test.py" --reset` completed all three passes in the final run.
- **Code-reviewer pass:** it found one high issue, four medium ones and several low ones. All are fixed or stated:
  - the docs overstated the USD reimport loss (no USD edit was ever made);
  - the USD component count was misreported;
  - unsaved levels could be discarded silently;
  - the edits did not cover a changed mesh with an Unreal material, or a transform conflict;
  - metrics were not gated on a failed reimport;
  - smaller items: no tolerance check, enum and pipeline text in the evidence, duplicated edit constants, rotation-unsafe edit maths, partial launcher guards, mesh-only duplicate counts.

  The script was then rerun, and the docs follow the final run. A second review confirmed those fixes and found four low items:
  - fixed: the tolerance flag ignored unmatched objects (the recorded run matched 92 of 92, so its value is unchanged);
  - fixed: the USD wording 'root listed twice' became '3 repeated entries';
  - fixed: 'keeps its Unreal position through every reimport' became 'in the one reimport tested';
  - stated, not changed: the six edited objects are judged by their change, not their absolute bounds.
- **Automated checks:**
  - `ruff check scripts/`: all checks passed;
  - `python3 scripts/check_project.py`: PASS;
  - `python3 scripts/test_handoff_policy.py`: 6 tests OK;
  - the manifest was refreshed (74 files).
- **Not done:**
  - the full-house export (S08);
  - collision settings;
  - avoiding the checkout dialogs in unattended runs;
  - InterchangeOpenUSD (experimental, not enabled).

## Open questions

- **Checkout dialogs:** can the "Unable to Check Out" dialogs be suppressed for scripted imports, for example through an editor setting for checkout on modification? This needs an answer before S08 runs unattended.
- **Test levels:** keep `/Game/Tests/S07b` for S03, or delete it before S02's archive (D013)?

## Next action

S02 (Unreal project baseline) and S03 (finish PIPE-001; reuse S07b's reimport route and pipeline setting), then S08 under D018's conditions. Restart the Unreal editor once, so the USD Importer plugin unloads.
