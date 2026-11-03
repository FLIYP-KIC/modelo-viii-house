# Blender → Unreal Engine 5 setup and update guide

Status: powder-room import and reimport proven on UE 5.8.4 (S03); the whole house imported and checked (S08, 2026-11-02); design changes reimported group by group with Unreal-side overrides kept (S09, 2026-11-03, [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md)). Checked against Epic documentation on 2026-10-30. Check the exact installed release before following version-dependent menus.

## Ownership

Blender is the architecture master. Unreal holds final presentation materials, lighting, landscaping, walking controls and cinematics. Edit walls/fixtures in Blender → export FBX → reimport in Unreal. Unreal geometry edits do not automatically return to Blender. Blender's MCP connection does not provide Unreal automation on its own.

## Ordered first setup

1. Install the Epic Games Launcher and a stable UE5 release supported by the computer. If prompted for Xcode/Metal tools, match the selected engine release's requirements. On macOS, UE 5.8 will not open any project, Blueprint included, without full Xcode, because it compiles Metal shaders: install Xcode 26.1.1 from Apple's developer downloads (the App Store version may be newer than 5.8 supports; Epic lists 26.4 as incompatible), select it with `sudo xcode-select -s /Applications/Xcode.app/Contents/Developer`, accept the license, and run `xcodebuild -downloadComponent MetalToolchain`. [Download](https://www.unrealengine.com/download), [Mac requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine).
2. Create a **Games → First Person** project, Blueprint, Desktop, **None** variant. Store the project under unreal/. This supplies walking controls. Keep the project version fixed until an intentional upgrade is tested. [First Person template](https://dev.epicgames.com/documentation/en-us/unreal-engine/first-person-template-in-unreal-engine).
3. Work from the current Blender master named in project.json. Create an export copy of one bathroom first. Exclude review cutaways, preserved starter geometry and duplicate staging. Keep walls/floors/ceilings separate. Convert evaluated curve fixtures to mesh in the export copy so taps/pipes are not omitted. Preserve master geometry and stable names.
4. Use Blender File → Export → FBX for selected relevant objects. Record selection rules, modifiers, axes, units and material slots. Include a 1 m reference. Under exports/, add a manifest recording the source .blend SHA-256, scene, object names, export settings, software versions and FBX hash. Do not describe untested export settings as a universal preset. `python3 scripts/run_fbx_export.py --spec <spec.json>` does this from a JSON spec without saving the master; the first spec is exports/pipe001-powder-room/export-spec.json.
5. Use Unreal **File → Import Into Level**. In UE 5.8 this runs Interchange scene import, which places actors in the level and creates a `SceneImport_<file>` asset for reimport; the older **Hierarchy Type: Blueprint Asset** option belongs to the legacy FBX scene importer. `scripts/unreal/pipe001_import.py` does the import unattended and `scripts/unreal/pipe001_verify.py` checks every mesh against the export record (run both with `py "<path>"` in the Output Log's Cmd box). The first import confirmed Blender +Y appears as Unreal −Y. Verify the metre reference is 100 cm, orientation is correct and wall/floor surfaces face properly. Do not scale the master 100×. Current full slab width is 767.08 cm. [Scene import](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-scene-import-in-unreal-engine).
6. Keep Unreal lighting/staging outside the imported house hierarchy. Build final Unreal materials and maintain stable slot mappings; FBX material transfer is basic and cannot reproduce arbitrary Blender shader graphs. Make a small Blender edit, export to the same tracked destination, and reimport through FBX Scene Data. Confirm geometry changes while presentation settings survive. Full hierarchy reimport can replace the Blueprint component list; do not assume edits to that list are preserved. [Reimport behavior](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-scene-import-in-unreal-engine).

   S07b (UE 5.8.4, D018) measured this:
   - With the default scene pipelines ("Apply No Properties"), a reimport updates mesh geometry but leaves actor transforms alone, so an object moved in Blender does not move.
   - Set the level pipeline's reimport strategy to **Preserve Editor Changed Properties** at the first import. Then Blender moves arrive, and Unreal-side material overrides, actor moves and mesh material assignments survive, including on a mesh whose geometry changed. An actor moved in Unreal kept its Unreal transform through the one reimport tested, so a Blender move of it did not arrive. Stage around imported actors; don't move them.
   - Reimport through the `SceneImport_<file>` asset. From Python, call `import_scene` with that asset as `reimport_asset`; `InterchangeManager.reimport_asset()` left the level without its actors.
   - No collision is generated by default.

   **Reimport procedure (proven in S03 on the powder room; evidence in `exports/pipe001-powder-room-v3.1/unreal-reimport-check.json`):**
   1. Export with an export spec that sets `"stable_mesh_names": true`: `python3 scripts/run_fbx_export.py --spec <spec>`. Each mesh is exported under its object's name, so Unreal's static mesh assets are named after the objects and keep those names through reimports.
   2. First import, in the Output Log (Cmd): `py "<repo>/scripts/unreal/import_fbx_scene.py" --fbx <fbx> --level /Game/House/Maps/L_<Name> --content /Game/House/Architecture/<Name> [--player-start X Y Z]`. It imports into a new level with the house pipeline (`/Game/House/Pipelines/House_SceneLevel_PreserveEditorChanges`).
   3. Collision and Nanite: `py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/Architecture/<Name>`.
      - Every mesh gets exact-shape collision ("Use Complex Collision As Simple").
      - Translucent meshes get Nanite off; the script reads the material's blend mode.
      - Door leaves get no collision (D019, provisional). This is set on the mesh: imported actors use their mesh's default collision, so a per-actor setting is overridden when the game starts.
      - `--check` reports without changing anything.
   4. Check: `py "<repo>/scripts/unreal/pipe001_verify.py" --record <export record> --output work/<name>.json`. It checks every mesh's bounds, the Y flip and the mesh asset names.
   5. After a Blender change: re-export to the **same FBX path**, then, with that level open, run `py "<repo>/scripts/unreal/import_fbx_scene.py" --reimport /Game/House/Architecture/<Name> --level /Game/House/Maps/L_<Name>`. Then run `apply_mesh_rules.py` again, because new meshes arrive with the pipeline's defaults (no collision), and run the check against the new record.
      - Blender moves arrived (S03) and mesh-shape changes arrived (S07b).
      - Material overrides, mesh material assignments, collision, Nanite and the door rule set in Unreal survived three reimports.
      - No assets were added or lost.
      - **Not yet tested:** objects added, deleted or renamed in Blender. S09's update-loop proof should test them. The check fails if a mesh actor lingers that is not in the record.
   6. Don't move imported actors in Unreal. One moved there keeps its Unreal position, and a Blender move of it is ignored (S07b).
   7. Quit Unreal and run `python3 scripts/archive_unreal.py` (D013).
   - **Test edits:** never edit the master for a reimport test. `scripts/make_test_revision.py` saves a copy with objects moved under `work/`, to export with `run_fbx_export.py --model <copy> --record <test record>`. That export also overwrites the spec's FBX. Afterwards, re-export from the master without `--record`, check that `export-record.json` matches the FBX, reimport, and delete the copy.
   **Full-house procedure (S08, D021; evidence in `exports/house-v3.1/`):**
   1. Export every group: `python3 scripts/run_house_export.py`. It reads `exports/house-v3.1/groups.json`, runs `run_fbx_export.py` for each group's spec (collections selected with `include_collections`, hidden objects skipped and listed), and checks the groups against each other (`export-summary.json`). `--only 04 07` exports some groups.
   2. Open the project by its `.uproject` (UNREAL_PROJECT.md), then in the Output Log (Cmd):
      - `py "<repo>/scripts/unreal/import_house.py" --player-start 70 -700 110` creates `L_House` and imports each group into its own always-loaded sub-level. A repeat run skips groups already imported.
      - `py "<repo>/scripts/unreal/apply_mesh_rules.py" --groups exports/house-v3.1/groups.json` sets collision and Nanite on every group's meshes. It also saves the levels that marks as unsaved (first run on a real change in S09: `L_House_04_GF_Openings`; `verify_house.py` catches a level left unsaved).
      - `py "<repo>/scripts/unreal/verify_house.py" --output work/<name>.json` checks every mesh against its record, plus the house checks (slabs, datums, toilets, window counts) and that the house's levels are saved.
      - `py "<repo>/scripts/unreal/house_screenshots.py"` writes plan pictures of the whole house and each floor to `work/s08-screenshots/`. Without bounce light, the ground floor is partly lost in shadow.
   3. After a Blender change, follow [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md) (S09). It covers the export that lists the groups to reimport, then `import_house.py --reimport --only <ids>`, which opens each group's sub-level on its own so Unreal-side overrides survive (D021). Then the rules, `--delete-orphans` after Blender deletes or renames, and the check. The reimport reads each group's FBX from the checkout the script is in, so it may differ from the path stored at import; the report records both.
   4. Scripts save without a revision-control checkout, so no "Unable to Check Out" message appears (IMPORT-001). They stop if a level has unsaved changes; save them with `py unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)` if they are known changes.
   5. Quit Unreal, then archive and prune from the checkout that holds the Unreal content (D013, D020).

7. Select **Lumen** for Dynamic Global Illumination and Reflection Method under Project Settings → Rendering. Software Lumen needs mesh distance fields; enable/restart as required. Start with software ray tracing on the baseline M4 Mac. Epic currently lists 16 GB minimum/32 GB+ recommended memory, software Lumen on Apple Silicon, and experimental hardware RT support. Its published Path Tracer setup lists Windows/DirectX 12; do not build the Mac workflow around assumed Path Tracer parity. [Lumen setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine), [Path Tracer requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine).
8. Set up sun/sky and real light-fixture positions, then controlled exposure. Use actual site orientation only when confirmed. Keep walls, floors and ceilings modular; Epic recommends walls at least 10 cm thick to reduce software Lumen light leaks. Do not distort source dimensions to conceal an import/lighting problem. [Lumen technical guidance](https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine).
9. Add collision that leaves doors clear and stairs traversable. Place Player Start at the entry; tune eye height, walking speed and character collision to the actual openings. Test every room with Play, WASD and mouse look. Keep architecture scale fixed when correcting movement problems.
10. Complete one living/kitchen reference using REALISM_BRIEF.md, then carry the approved treatment through the house. For marketing video, animate Cine Cameras in Sequencer, enable Movie Render Queue and render a short 1080p test. Use native output frames at 24/30 fps for the final sequence, then evaluate a higher resolution. Check every shot and decode the finished video. [Movie Render Pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-pipeline-in-unreal-engine).

## Driving Unreal through MCP (since 2026-11-01, D015)

The project enables Unreal's `ModelContextProtocol` server with the `EditorToolset` plugin only. The server starts automatically with the editor on `http://127.0.0.1:8100/mcp`, set in the per-user `Saved/Config/MacEditor/EditorPerProjectUserSettings.ini`. Claude Code reaches it through the local-scope `unreal-mcp` entry, and Epic's `unreal-mcp` skill describes the workflow: `list_toolsets` → `describe_toolset` → `call_tool`.

Safety rules for MCP sessions:

- Save the level and assets before a session, and archive per D013 before bulk changes.
- Keep per-tool approval prompts on, and never use permission-skipping modes while the server runs.
- `ProgrammaticToolset.execute_tool_script` runs Python inside the editor. Use it only for the task at hand and record what it changed.
- The server listens on loopback only, but any local process can call it. Quit the editor when it is not needed.
- `find_actors` also returns engine-internal actors (WorldSettings, Brush, physics, navigation and debug managers). Filter them before comparing counts with import reports.
- If MCP fails, the console `py "<script>"` route still works.

## Repeat for later edits

Claim the model, branch, save a new revision, compare to drawings, run audits, refresh the export mapping, reimport, check affected rooms/materials/collision and regenerate relevant previews. Record source and exported hashes and before/after evidence. Do not replace a whole staged Unreal scene to update one fixture without first testing the narrower reimport path.

Optional bridge add-ons can reduce clicks later. No bridge is required for the initial FBX test, and no add-on compatibility with Blender 5.2/your UE release is asserted here. Choose one only after checking current maintenance, permissions and a repeatable update test.
