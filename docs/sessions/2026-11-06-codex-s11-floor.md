# S11 step 3 — kitchen floor rendering

## Identity

Codex, 2026-11-06, America/Puerto_Rico. The owner requested continuation of Claude's build. Started from Claude's hand-over at `d611e54` on draft PR #20, using local branch `agent/codex-s11-floor-2026-11-06`. This investigation reads the saved project and captures the editor viewport. The viewport comparisons use no binary writes. The group 01 sub-level is claimed in WORK_IN_PROGRESS.md for the scoped correction after both views have been examined.

## Changes

Extended the existing S11 camera script with two opt-in floor comparisons. Both use the recorded kitchen-wide camera and take pictures after each state settles. The global test compares Lit and Base Color. The local test compares Lit with the fallback mesh on the tile only, slab only and both, bracketed by captures of the original settings. The script checks that it restored the local flags and that the maps are clean. The standard room inspection still defaults to Lit and World Normal.

## Evidence

The owner ran `s11_views.py --floor-test` on the populated L_House level in UE 5.8.4. It captured 4/4 pictures at 1920 × 1080. The finish uses MI_FloorTile_Ceramic and reaches 0.762 cm above the slab top. Both meshes have Nanite enabled. The global switch read 1 before and after the run. These are actor bounds, which do not measure every rendered triangle.

From the same viewpoint, the band appears just in front of and alongside the island in the Lit frame with global Nanite enabled. Its straight edge and mottling disappear in the fallback frame. Both Base Color frames show tile and grout in that area. The global comparison changes the entire scene and alone cannot identify the responsible mesh or rendering pass. [Four frames](../../evidence/unreal/2026-11-06-s11-floor/global-comparison.jpg) · [Engine report](../../evidence/unreal/2026-11-06-s11-floor/global-test.json)

The owner ran the local comparison at kitchen-wide. All five frames passed. Tile-only and both-fallback showed continuous tile. Slab-only still had mottled bands. Restoring the starting flags brought the bands back. [Local frames](../../evidence/unreal/2026-11-06-s11-floor/kitchen-wide-local.jpg) · [Report](../../evidence/unreal/2026-11-06-s11-floor/kitchen-wide-local.json)

## Validation

Reviewed the capture, abort and restore paths against the installed Unreal 5.8 engine headers and the existing S11 camera script. The owner executes each reviewed command in the Output Log. Local checks included Python compilation, repository integrity, unit-test discovery (61 tests, one skipped) and simulated capture success/error paths. Blender reconstruction and FBX reimport are outside this render-only comparison.

## Open questions

LOOK-001 remains open. The engine-level mechanism and whether one component can address the symptom in other views require further evidence.

## Next action

Run the local fallback comparison at the same camera in the populated Unreal project. In Output Log → Cmd, use `py "<repo>/scripts/unreal/s11_views.py" --floor-local-test`. Compare all five Lit frames, including the repeated control. Keep the project-wide Nanite setting enabled. Verify any candidate correction at the second affected view before proceeding with finish tuning.
