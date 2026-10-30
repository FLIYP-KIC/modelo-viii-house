# Session: PIPE-001 Blender-side FBX export test (powder room)

## Identity

- Date/time/timezone: 2026-10-30, evening, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), Blender 5.2.3 LTS for background export runs, Blender MCP add-on v1.8 for read-only inspection of the live session.
- Human request and authorized scope: owner asked to start the next milestone with the bathroom FBX export test. Scope is the Blender half of PIPE-001; Unreal is not installed or configured in this workspace.
- Branch and starting commit: `agent/claude-pipe001-fbx-export-2026-10-30` from main `4ea7aca16a4eb0e13c055ee5e7fcc257d39ad3e3`.
- Files/claims owned: no binary claim. The master .blend was opened read-only in a background process and never saved; its SHA-256 before and after the export is identical.

## Changes

- Added `scripts/run_fbx_export.py` (launcher, same discovery and `--disable-autoexec` pattern as the audit runner) and `scripts/fbx_export.py` (Blender-side). The export is driven by a JSON spec listing name prefixes, exclusions, a 1 m scale reference and FBX settings.
- In memory only, the script converts curve fixtures to meshes (lavatory faucet and waste trap) and adds a `SCALE_REF_1m_cube` at (-2, 6, 0) m, then exports the selection.
- Added `exports/pipe001-powder-room/` with the spec, `Modelo-VIII-v2-powder-room.fbx` and `export-record.json`.
- Updated status, handoff, changelog, backlog (PIPE-001), validation, the Unreal guide and exports/README.md. No geometry, model file, drawing, preview or video changed. project.json pointers are unchanged because the stage (Unreal not started) is unchanged.

## Evidence

- Selection: powder room left/rear/right partitions; the three carport back wall segments forming the room's front wall (segments `wall.002`/`wall.003`, beyond x 4.5 m, excluded by name); Window F (powder room); Door 7 (powder room); GF powder toilet v2 (parent empty and seven mesh parts); GF powder lavatory v2 with faucet and waste trap; ground slab and ground floor finish (full house footprint, kept for the 767.08 cm width check). Cameras, lights, review scenes, the upper slab (which is the ceiling) and the adjoining carport door are excluded. Drawing basis: A-1 (PDF 2) and A-5 (PDF 6). Room extents came from the model, not a new drawing comparison.
- 31 FBX models: 30 meshes plus the toilet's empty parent. Nine material slots are carried by name only; no image textures are used, so nothing is embedded.
- FBX header: version 7400, UnitScaleFactor 100 (centimetres per file unit), UpAxis Y (+), FrontAxis Z (+), CoordAxis X (+), written from Blender settings forward -Z, up Y, "FBX Units Scale". The scale reference measures 100 × 100 × 100 cm in the file.
- Hashes: input model `56ac8340…484ac1`. The FBX hash is in `export-record.json`. Each run produces a new hash because FBX stores an export timestamp, so a re-export is expected to differ byte-wise.
- The FBX metadata includes the absolute local path of the source .blend (Blender's FBX writer records it). This is workstation provenance like the paths already embedded in the existing .blend files, not a credential.
- Settings choice: these are candidate settings for this test, not a validated Unreal preset. Converting coordinates from right-handed Blender to left-handed Unreal is expected to mirror the Y axis (Blender +Y becoming Unreal -Y). This is unverified until an import is checked against a known facing, such as the GF powder toilet, which faces +Y in Blender.

## Validation

- `python3 scripts/run_fbx_export.py --spec exports/pipe001-powder-room/export-spec.json`: passed, 10 checks. They cover: selection prefixes matched, objects visible, curves converted, FBX written, 100 cm unit factor, 1 m reference = 100 cm, FBX model set equal to the export list, and re-import into an empty Blender file with all names present. All 30 mesh bounds re-imported within 1 mm, and the input model was unchanged.
- First run failed one check (`curves_converted_to_mesh`) because of a script ordering bug: names were collected after the curve sources were renamed. Fixed and re-run. The round-trip check was then amended to report its compared count (30 of 30) so a pass cannot be vacuous.
- `python3 scripts/check_project.py`: passed after `scripts/update_manifest.py`. `python3 scripts/test_handoff_policy.py`: passed, 6 tests. The base/head continuity check passed against a temporary, unreferenced commit built from the working tree before the branch commit.
- Not run: Unreal import, reimport, collision, lighting and materials. The Blender re-import proves the FBX file is self-consistent, not that Unreal interprets it identically. No visual render was made because no geometry changed.

## Open questions

- PIPE-001 remains open until the Unreal half is done. It needs the installed UE version and a First Person project under unreal/ (BLENDER_TO_UNREAL steps 1–2), then Import Into Level with Hierarchy Type Blueprint Asset, verification of 100 cm and facing, and an edit → re-export → reimport cycle.
- Unreal sanitizes object names (spaces and `|`). The exact name mapping must be recorded at first import.
- The re-export path is fixed by the spec. A reimport test should overwrite the same FBX path with a small, recorded Blender edit made in a new revision copy, never in the master.
- None added to drawing conflicts.

## Next action

Install or confirm Unreal Engine 5 on the M4 Mac mini, create the First Person project under unreal/, and import `exports/pipe001-powder-room/Modelo-VIII-v2-powder-room.fbx` with File → Import Into Level, Hierarchy Type Blueprint Asset. Record the UE version, the measured cube size (should read 100 cm), the slab width (767.08 cm), toilet facing, materials and the name mapping, then perform the reimport cycle. All files are saved; no binary claim is held; the branch is pushed only if the owner authorizes it.
