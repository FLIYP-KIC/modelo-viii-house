# S11 step 3 — kitchen floor rendering

## Identity

Codex, 2026-11-06, America/Puerto_Rico. The owner requested continuation of Claude's build. Started from Claude's hand-over at `d611e54` on draft PR #20, using local branch `agent/codex-s11-floor-2026-11-06`. This investigation reads the saved project and captures the editor viewport. The viewport comparisons use no binary writes. The group 01 sub-level was claimed on PR #20 before the write and released after backup and verification.

## Changes

Extended the existing S11 camera script with two opt-in floor comparisons. Both use the recorded kitchen-wide camera and take pictures after each state settles. The global test compares Lit and Base Color. The local test compares Lit with the fallback mesh on the tile only, slab only and both, bracketed by captures of the original settings. The script checks that it restored the local flags and that the maps are clean. The standard room inspection still defaults to Lit and World Normal.

## Evidence

The owner ran `s11_views.py --floor-test` on the populated L_House level in UE 5.8.4. It captured 4/4 pictures at 1920 × 1080. The finish uses MI_FloorTile_Ceramic and reaches 0.762 cm above the slab top. Both meshes have Nanite enabled. The global switch read 1 before and after the run. These are actor bounds, which do not measure every rendered triangle.

From the same viewpoint, the band appears just in front of and alongside the island in the Lit frame with global Nanite enabled. Its straight edge and mottling disappear in the fallback frame. Both Base Color frames show tile and grout in that area. The global comparison changes the entire scene and alone cannot identify the responsible mesh or rendering pass. [Four frames](../../evidence/unreal/2026-11-06-s11-floor/global-comparison.jpg) · [Engine report](../../evidence/unreal/2026-11-06-s11-floor/global-test.json)

The owner ran the local comparison at kitchen-wide. All five frames passed. Tile-only and both-fallback showed continuous tile. Slab-only still had mottled bands. Restoring the starting flags brought the bands back. [Local frames](../../evidence/unreal/2026-11-06-s11-floor/kitchen-wide-local.jpg) · [Report](../../evidence/unreal/2026-11-06-s11-floor/kitchen-wide-local.json)

The owner repeated the five-frame comparison from kitchen-from-living. Both control frames and the slab-only frame show the patch. Tile-only and both-fallback show a continuous grout grid. This reproduces a tile-component remedy from both previously affected angles. The engine-level reason the Lit pass behaves this way is still open. [Living-room frames](../../evidence/unreal/2026-11-06-s11-floor/living-local.jpg) · [Report](../../evidence/unreal/2026-11-06-s11-floor/living-local.json)

The saved correction is part of `lookdev_assign.py` so the standard reimport procedure can reapply and verify it. On the group 01 tile component only, apply sets `disallow_nanite`, check reads it, and remove clears it. The saved mesh rule, geometry, material values and global Nanite setting retain their prior values. [Apply report](../../evidence/unreal/2026-11-06-s11-floor/floor-apply.json)

## Validation

Reviewed the capture, abort and restore paths against the installed Unreal 5.8 engine headers and the existing S11 camera script. The owner executes each reviewed command in the Output Log. Local checks included Python compilation, repository integrity, unit-test discovery (61 tests, one skipped) and simulated capture success/error paths. Blender reconstruction and FBX reimport are outside this render-only comparison.

After closing Unreal, the repository archive routine packaged the populated project's 1,394 files to `ModelVIII-20261106T224117Z.zip` using the S11 branch registry. A comparison with the preceding milestone by archived path, size and CRC found one changed file, `Content/House/Maps/L_House_01_GF_Shell.umap`. The archive passed `archive_unreal.py --verify`. The D020 prune routine moved one older backup to Trash. [Archive record](../../unreal/archives.json)

After reopening the saved project, the owner ran the following checks in UE 5.8.4.

| Command | Result |
| --- | --- |
| `s11_views.py --modes lit`, twice | 6/6 each. Both kitchen angles show continuous tile. Across the two full-size images, 0.088% of pixels in kitchen-wide and 0.025% in kitchen-from-living differed by more than 24/255 in any RGB channel. [Six views](../../evidence/unreal/2026-11-06-s11-floor/saved-six-views.jpg) · [First capture](../../evidence/unreal/2026-11-06-s11-floor/saved-six-views.json) · [Repeat](../../evidence/unreal/2026-11-06-s11-floor/saved-six-views-repeat.json) |
| `lookdev_assign.py --check` | Saved tile override true, 646/647 slots assigned, zero mismatches. The scale cube is the expected exception. [Report](../../evidence/unreal/2026-11-06-s11-floor/floor-check.json) |
| `verify_house.py --output work/s11-floor-house-verify.json` | All 19 checks passed across 644 mesh actors, including scale, slab datums and all three WC orientations. [Checks extracted from the full report](../../evidence/unreal/2026-11-06-s11-floor/house-checks.json) |

## Open questions

LOOK-001 stays in progress. These captures verify two previously affected camera angles and the six standard views. Continuous walkthrough performance, collision in Play and a fresh group 01 reimport after this component override were not tested this session. Follow the normal apply/check procedure after future reimports. RFI-009 remains open for actual finish products.

## Next action

S11 step 3 continues with the proposed finishes. Compare against the six saved views. Start with the scale and contrast of the pale cabinet oak and isolate a satin-metal proposal to the two kitchen sink bowls, keeping the tap and other fixtures independently assigned. Then inspect the worktop, patchy plaster, dark handle and backsplash course setting-out. Use the existing instance workflow and review the results before taking on staging and lighting.
