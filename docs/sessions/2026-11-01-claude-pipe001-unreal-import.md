# Session: PIPE-001 Unreal first import (powder room)

## Identity

- Date/time/timezone: 2026-11-01, afternoon, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Unreal Editor 5.8.4-58902052 (Epic Launcher install at /Users/Shared/Epic Games/UE_5.8) on an M4 Mac mini, 16 GB, macOS 26.5.2. Xcode 26.1.1 (17B100) with Metal Toolchain 17B54. Scripts ran in the editor's Python 3.11.8 through the Output Log console; computer use was used only to type those console commands.
- Human request and authorized scope: owner installed Unreal, created a project and asked the agent to start the import process. Scope is the first Unreal import and its checks; no reimport cycle, collision or look development.
- Branch and starting commit: `agent/claude-pipe001-fbx-export-2026-10-30` at `0902269` (PR #1, still open).
- Files/claims owned: the local Unreal project and its new level/assets. No .blend was opened or changed. Nothing under the Unreal project is committed.

## Changes

- Added `scripts/unreal/pipe001_import.py`: creates `/Game/House/Maps/L_PIPE001_PowderRoom` from the engine's default level template, removes the template's static-mesh actors (floor and sky sphere) and imports the FBX with Interchange scene import and the default scene pipelines, unattended. No scale or rotation is applied.
- Added `scripts/unreal/pipe001_verify.py`: matches each mesh in the export record to one level actor and compares world bounds against Blender's bounds under two Y mappings. It also checks the cube size, slab width and toilet facing, and writes `work/unreal-pipe001-verify.json`. It never saves.
- Added `exports/pipe001-powder-room/unreal-import-check.json` (a copy of that report). `export-record.json` is unchanged; its Unreal section still says `not run` because records are not hand-edited.
- Updated status, handoff, changelog, backlog, the Unreal guide, validation and exports/README. project.json is unchanged: the Unreal project is not in the repository and the reimport proof is pending.

## Evidence

- Environment: UE 5.8 on macOS refuses to start ("Xcode Not Found") without full Xcode, even for a Blueprint project, because it compiles Metal shaders. The Command Line Tools are not enough. Epic lists Xcode 26.1.1 as recommended for 5.8 and 26.4 as incompatible; the App Store offered 27.2, so 26.1.1 was downloaded from Apple's developer site. Xcode 26 also needs `xcodebuild -downloadComponent MetalToolchain`; a test kernel compiled to a metallib afterwards. The first Launcher install attempt failed with IS-0007 because `~/Library/Application Support/Epic/EpicGamesLauncher/Data/Manifests/Pending` did not exist; creating it and removing the 71 MB partial `UE_5.8` folder allowed a clean install.
- Project as created by the owner: `ModelVIII/ModelVIII.uproject` at the repository root (not under unreal/), Third Person template, Blueprint. First open compiled shaders for about three minutes.
- Import: Interchange FBXSDK translator with DefaultFBXOBJSceneAssetsPipeline and DefaultSceneLevelPipeline; translation 0.04 s, import 0.48 s, 30 mesh payloads. It created 30 StaticMeshActors, a `RootNode` actor and a `GF_powder_toilet_v2` actor parenting the seven toilet parts, plus a `SceneImport_Modelo-VIII-v2-powder-room` asset for scene reimport. Assets are in `/Game/House/PowderRoom`. The level and assets were saved.
- Checks, 6 of 6 passed: all 30 meshes matched exactly one actor. With Y negated, every world bound equals Blender's (max drift 0.0 cm at 4 decimals, tolerance 0.5 cm). With Y kept, the drift is 1597.76 cm, so the flip is real. Cube 100 × 100 × 100 cm. Slab width 767.08 cm. Toilet bowl − tank centre = (0, −33.53, −29.26) cm, so Blender +Y appears as Unreal −Y as predicted.
- Name mapping: an actor label is the Blender object name with spaces, `|` and `.` replaced by `_` (for example `Door 7 | powder room | jamb.001` → `Door_7___powder_room___jamb_001`). Static mesh asset names come from the Blender mesh datablock names instead (`Cube_003`, `Cube_208`, `GF_powder_toilet_v2___tank_002`, `Powder_room_left___wall___clean_junction_mesh`). Those names are not meaningful and may shift between exports, so a reimport could create new assets rather than update the old ones. The full mapping is in the report.
- Materials: the nine Blender material names arrived as Unreal material assets with sanitized names and one slot each. The cube has no material and shows WorldGridMaterial. No textures exist.
- Import warnings, 50 in all: degenerate tangent bases on 7 meshes (cube, slab, floor finish, both clean-junction walls, toilet connector and tank); near-zero normals on 19 and near-zero binormals on 23 (thin trim and fixture parts). One invalid-material warning: the translucent glass material is on a Nanite mesh (`Cube_026`, Window F glass), which Nanite does not support. These were not inspected visually.

## Validation

- `pipe001_import.py` then `pipe001_verify.py` in UE 5.8.4: passed, 6 checks; report at `exports/pipe001-powder-room/unreal-import-check.json`.
- Visual: an overhead editor view showed the shell, Door 7, Window F and the slab in place. That is a sanity look, not a shading or material review.
- `python3 scripts/check_project.py` and the policy tests: see the commit's CI run.
- Not run: scene reimport after a Blender edit, collision through Door 7, normals/shading review, light leaks, glass material fix and walkthrough play.

## Open questions

- Project location and template: move `ModelVIII/` under `unreal/` (editor closed) as unreal/README.md expects, and decide whether to keep Third Person or add the First Person pack for the walkthrough. Until then the folder stays untracked; never stage it with `git add -A`.
- Stable asset names: rename Blender mesh datablocks to match their objects in the export copy (or add a spec option) before the reimport test, so reimports update rather than duplicate assets.
- Glass: disable Nanite on the glass mesh or use an opaque/masked stand-in; decide during look development.
- STORE-001 still blocks committing any .uasset/.umap.

## Next action

Owner decides the project location/template. Then run the reimport cycle: make a small recorded edit in a new revision copy of the master, re-export to the same FBX path, reimport through `SceneImport_Modelo-VIII-v2-powder-room`, and rerun `pipe001_verify.py` against the new record. Check collision through Door 7 with Play. All files are saved; no binary claim is held.
