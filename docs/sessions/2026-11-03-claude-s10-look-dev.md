# Session: plan S10, the look-dev foundation

## Identity

- **Date/time/timezone:** 2026-11-03 to 2026-11-04, America/Puerto_Rico. The Unreal work ran 2026-11-03 22:08 to 2026-11-04 11:26 local time. Dates in file names and documents are local: this record, D023 and the evidence folder use the start date, and STATUS, CHANGELOG and project.json the finish date. Report file names inside `work/` carry UTC times.
- **Agent/tool:** Claude Code desktop app (Claude Opus 5.5), with Unreal Engine 5.8.4 on the owner's M4 Mac mini (16 GB). The owner ran every Unreal step by pasting `py` lines into the Output Log. The agent read the editor log and reports, and took the pictures with screen capture of the Unreal window.
- **Human request and authorized scope:** "start plan session S10 (look-dev foundation)" on a new branch from main.
  - Presentation materials go on imported actors or in the persistent level. The mesh-asset route had to be tested before relying on it. Imported geometry is never moved or edited.
  - Textures are free/CC0 only (D014), each downloaded only after the TOOLING_SECURITY.md checks, an ASSET_SOURCES.md entry and the owner's approval.
  - The agent was asked to be honest about the realism this Mac can reach (D008).
- **Owner answers during the session:**
  - approve all four Poly Haven downloads;
  - run the mesh-asset test;
  - tile sizes: floor 60 × 60 cm, facade 30 × 60 cm (`proposed` defaults for RFI-008 and RFI-009).
- **Branch and starting commit:** `agent/claude-s10-look-dev-2026-11-03` from main at `660fa42` (PR #17 merged). The session ran in the Claude Code worktree used since S08.
- **Files/claims owned:** the Unreal content of `unreal/ModelVIII` (main checkout). No row was added to WORK_IN_PROGRESS.md, which was a lapse; no other agent or checkout worked on Unreal during the session. No Blender file was touched.

## Changes

- **Material data:**
  - `unreal/lookdev/materials.json` is the single source of the material system: folders, the four Poly Haven sets with their real size and measured averages, five master materials with every parameter's default, range and group, 15 house instances (one per `exports/material-map.json` row), and 3 look-dev helpers.
  - `unreal/lookdev/views.json` holds `L_LookDev`'s layout and the camera spots for frame-rate measurement.
- **New Unreal scripts:**
  - `scripts/unreal/lookdev_graph.py` builds the material graphs from stock nodes. That covers:
    - mapping in metres (UVs, or a world box projection);
    - texture or flat colour with a tint;
    - roughness from the ARM map around a set value;
    - a procedural tile grid with grout and per-tile variation;
    - macro variation;
    - a wood grain switch;
    - metal;
    - thin translucent glass;
    - the unlit HDRI sky.
  - `scripts/unreal/lookdev_build.py`:
    - imports the textures, after checking each file's SHA-256 against the download record;
    - builds the masters and the sky material, stopping on translation errors;
    - writes every instance from the JSON, then reads each value back.
  - `scripts/unreal/lookdev_level.py` builds `/Game/House/Maps/L_LookDev`. It holds:
    - the HDRI sky light and backdrop, with manual exposure;
    - a 6 × 6 m tiled floor;
    - a sample wall of 15 labelled 1 m cubes;
    - a 1 m reference cube, an 18 % grey card and a chrome ball;
    - a camera and a player start.
  - `scripts/unreal/lookdev_assign.py` sets, checks or removes an actor override on every material slot of the house's imported actors.
    - Each slot is matched to its instance through the Blender material name, which must be one the export record lists for that object.
    - `--apply` refuses to replace overrides it did not set, unless `--force` is given.
    - It saves the sub-levels it changed, plus any look-dev instance Unreal marked unsaved.
  - `scripts/unreal/lookdev_fps.py`:
    - `--setup` sets the Play window to 1920 × 1080;
    - `--spots house|lookdev` measures every frame at fixed spots during Play, then writes a report and ends Play.
  - `scripts/unreal/s10_mesh_material_test.py` puts a test material on the porch upper step's mesh asset, checks it, and restores it.
- **`scripts/unreal/apply_mesh_rules.py`:**
  - slots named "glass" or "water" now count as translucent even when their imported material is opaque, because the overrides put the translucent glass instance there;
  - the words match whole words only;
  - the Nanite rule works both ways: off for translucent meshes, back on for every other mesh;
  - a check now also flags "opaque with Nanite off".
- **Tests:** `scripts/test_lookdev_data.py` has 8 offline tests, added to CI. They cover:
  - every map row and every imported material has an instance;
  - parents exist and come first;
  - every value is a known parameter, in range;
  - colours are plausible;
  - every texture is registered and checked;
  - the look-dev level has room, and its floor's UV scale equals its size.
- **Docs:**
  - new `docs/LOOKDEV.md` (the rulebook);
  - D023;
  - ASSET_SOURCES.md, with 4 rows;
  - TOOLING_SECURITY.md (Poly Haven approved per asset);
  - UPDATE_RUNBOOK.md;
  - UNREAL_PROJECT.md;
  - BACKLOG;
  - the build-plan tracker;
  - STATUS, HANDOFF, CHANGELOG, project.json, the manifest and `unreal/archives.json`.

## Textures

- **Source:** four Poly Haven CC0 assets at 2K, all approved by the owner before download:
  - Painted Plaster Wall (2.0 m);
  - Concrete Wall 008 (2.71 m);
  - Oak Veneer 01 (1.83 m);
  - the Kloofendal 48d Partly Cloudy pure-sky HDRI.

  They were fetched from Poly Haven's public file API into `~/Tools/quarantine/2026-11-03-s10-polyhaven/`.
- **Checks:** all 10 files matched Poly Haven's published MD5. `scan_quarantine.py` flagged only the 10 image files themselves. The record is `evidence/lookdev/2026-11-03-s10-texture-downloads.json`, 81 MB in all, not in Git (D013).
- **Measured averages:** each colour map's linear average and each ARM map's roughness average were measured on 256 px copies (sRGB decoded to linear) and stored in `materials.json`. The build sets each instance's tint to its target colour divided by that average, so the photo texture keeps its detail but lands on the chosen colour.
- **Deviation from the plan:** the plan listed seven texture sets. Plaster, concrete and oak are photo textures.
  - The limestone-look floor tile and the facade tile are a flat colour with a procedural grid, because their products are not chosen yet (FIN-001, RFI-008/009).
  - Porcelain and chrome are flat glossy colours, because such surfaces carry no visible texture at these sizes.
  - Photo textures for them can be added in S11–S13 through the same gate.

## Evidence

Unreal reports are in `evidence/unreal/2026-11-03-s10/`, numbered in run order; pictures are in `evidence/lookdev/`.

1. **Before:** `verify_house.py` 19/19, 628 mesh actors (`1-verify-before.json`).
2. **Build** (`2-lookdev-build.json`):
   - 10 textures imported;
   - 5 masters plus the sky material compiled with no translation errors (124, 85, 72, 71 and 4 nodes);
   - 18 instances written and read back.

   No shader compile error appeared in the editor log.
3. **Level:** `L_LookDev` created (`3-lookdev-level.json`). Pictures:
   - the sample wall (`2026-11-03-s10-lookdev-sample-wall.jpg`);
   - a top view of the floor against the 1 m cube (`2026-11-03-s10-lookdev-tile-scale-top.jpg`). Its joints fall at 0 and ±60, 120 and 180 cm, with the cube's edge on the 0 joint: **a 60 cm tile measures 60 cm**.
4. **Overrides on the house** (`4-overrides-apply.json`):
   - 629 slots; 628 got an instance, and the 1 m scale cube is the one expected exception;
   - 628 changed, and no other overrides were found;
   - per instance: aluminium 143, porcelain 151, plaster 103, oak 87, chrome 43, glass 38, floor tile 22, concrete 13, appliance metal 13, worktop 8, water 3, facade tile 2, roof 1, brushed chrome 1;
   - a re-run changed 0 (`4-overrides-apply-rerun.json`).
   - The 44 imported per-group materials are untouched.
5. **Mesh-asset test** (`5a`–`5e`):
   - the engine's basic material went on the porch upper step's mesh asset, slot 0, replacing `Light_limestone_floor`;
   - a no-change reimport of group 10 ran (source unchanged, nothing added or removed);
   - `--check`: **survived**, and the actor override (`MI_FloorTile_Ceramic`) also survived;
   - `lookdev_assign.py --check` passed, 628/628;
   - `--remove` restored the imported material.
6. **Mesh rules and the final check:**
   - The first run with the widened rule turned Nanite off on the three WC water surfaces, as intended, but also on `Roof_finish___drainage_falls_simplified`, whose slot `Roof_waterproofing` contains "water" (`6a-…roof-false-positive.json`).
   - The rule was changed to whole words and made two-way. The check then flagged exactly that roof mesh as "opaque with Nanite off" (`6c`), and the next apply turned its Nanite back on (`6d`).
   - Result: 41 translucent meshes, all with Nanite off; every other mesh has Nanite on; 0 rule breaks.
   - `verify_house.py` passed 19/19 afterwards (`6e-verify-after.json`, also copied to `exports/house-v3.1/unreal-import-check.json`): **the materials moved no geometry**.
7. **Frame rates.** Play in a new editor window, Epic scalability, software Lumen, TSR, screen percentage at the engine default. Warm-up 3 s, then every frame for 5 s at each spot:

   | Spot | 1280 × 730 | 1920 × 956 | Slowest 5 % at 1920 × 956 |
   | --- | --- | --- | --- |
   | House, front, street view | 36.1 fps | 31.4 fps | 40.0 ms |
   | House, front, raised three-quarter | 36.6 fps | 33.6 fps | 37.4 ms |
   | House, ground floor, living toward kitchen | 34.4 fps | 30.8 fps | 40.3 ms |
   | House, upper floor, hall | 41.1 fps | 36.3 fps | 35.1 ms |
   | `L_LookDev`, sample wall | — | 60.2 fps | 20.4 ms |

   - The window was asked for at 1920 × 1080; Unreal reported 1920 × 956 (`get_viewport_size`, in interface units). The likely cause is the screen height; not measured.
   - `L_LookDev`'s median of 61.9 fps is probably the editor's frame-rate smoothing limit (62 fps by default; `t.MaxFPS` was 0), so the room likely has headroom. The house figures are well below it.
   - Frame times include the editor's own drawing.
   - Reports: `7-fps-*.json`.
8. **House pictures** after the overrides, in the editor viewport with the template lighting:
   - `evidence/lookdev/2026-11-04-s10-house-front-three-quarter.jpg`;
   - `evidence/lookdev/2026-11-04-s10-house-living-to-kitchen.jpg`.
9. **Editor log:** 0 "Unable to Check Out" messages, and 0 shader compile errors. The 27 Python error lines are 3 tracebacks, all from `lookdev_fps.py` before its fixes (see Findings). Command list: `editor-log-summary.txt`.
10. **Backup:** `ModelVIII-20261104T152614Z.zip` (milestone: the first look-dev materials on the whole house, the start of phase 3), 1,373 files, 168.4 MB. `--status` from the main checkout: unchanged since this archive. `--prune` moved nothing.

## Findings

- **Unreal Python, UE 5.8.4:**
  - `MaterialEditingLibrary`'s `set_material_instance_*_parameter_value` calls return False even when they work, so `lookdev_build.py` reads every value back instead.
  - A Custom (HLSL) node cannot get its inputs from Python, so the graphs use stock nodes only.
  - The If node's inputs are named "A > B", "A == B" and "A < B"; the texture coordinate input is "UVs".
  - `recompile_material` reports only graph translation errors; Metal shader errors arrive later in the log.
  - `LevelEditorPlaySettings` is not exposed by name. It is loaded by its class path, and its properties are set by their C++ names (`NewWindowWidth`).
  - Python cannot spawn actors into the Play world, so the frame-rate spots move the template's player instead (flying, so it stays put).
  - Choosing "New Editor Window" from the Play menu starts Play at once; arm the measurement first, then click Play.
- **Nanite usage flag:** the first use of an instance on a Nanite mesh switches on its Nanite usage flag, which marks the instance unsaved. 13 of the 15 house instances were left unsaved after the first apply and were saved by a one-line command. `lookdev_assign.py` now saves them itself, but that code was added after both apply runs: its save path has not run in Unreal (the later `--check` found nothing unsaved).
- **Water on Nanite:** the WC water surfaces' imported material was opaque, so they kept Nanite. With the glass instance as an override, Unreal warned "Invalid material used on Nanite static mesh". The widened mesh rule fixed that; see Evidence 6 for the roof false positive it caused and its fix.
- **Mesh-asset route:** a material set on a mesh asset survived a no-change reimport of its group on the per-sub-level route. A reimport that changes that mesh is untested, so actor overrides stay the rule (D023).
- **Owner's view of the house:**
  - every surface now has a real material at the right scale;
  - the walls read blotchy and bluish, from the template's blue sky light and the plaster's strong colour variation;
  - the kitchen island's oak looks pale;
  - there is no ground or site yet.

  Light, sky and exposure, not materials, are now what limits realism (S11, S14).

## Validation

- **Code-reviewer passes:**
  - **Before the first Unreal run:** three CRITICAL issues, all fixed before any Unreal step:
    - a duplicate keyword argument that would have broken every mask node;
    - the If node's input names;
    - setters whose False return would have stopped the build.

    MEDIUM issues from the same pass also led to changes:
    - the shader-error note in the build's message;
    - a race in which Play's world exists a few frames before its player;
    - the guard against replacing overrides the script did not set, with `--force`.
  - **Before commit:** see the next section.
- `test_lookdev_data.py` caught the chrome ball's roughness of 0.0, outside its 0.02–1 range, before any Unreal run. It was set to 0.02.
- **Also run:** `check_project.py`, `test_handoff_policy.py`, `test_archive_unreal.py`, `test_run_house_export.py`, `test_lookdev_data.py`, `ruff`, and /verify.
- **Not tested:**
  - a reimport that changes a mesh carrying a mesh-asset material;
  - the Normals view of the import warnings (IMPORT-002, moved to S11);
  - Path Tracer or offline render quality (Movie Render Queue is S18–S19);
  - frame rates in a packaged build;
  - `lookdev_assign.py --remove` (never run);
  - changes made to the scripts after their last Unreal run:
    - `lookdev_assign.py` saving instances marked unsaved during `--apply`, and its skipping of room-variant rows (pre-commit review);
    - the docstring notes in `lookdev_fps.py` and `s10_mesh_material_test.py` (no code change).

## Pre-commit review

The second code-reviewer pass read the whole change against the evidence before commit. It found no CRITICAL issue and confirmed every count and frame rate against the reports. Its findings and what was done:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | HIGH | `test_lookdev_data.py` read Blender names from `exports/house-v3.1/unreal-import-check.json`. Since S10 that report lists the instances on the actors, so CI would fail the next time the runbook refreshes it | The test now reads the export records, the same names `lookdev_assign.py` matches. The file was refreshed from `6e-verify-after.json`, and the runbook notes what its `materials` now hold |
| 2 | MEDIUM | A room variant as a row without `blender` in `instances` would crash `lookdev_assign.py` (KeyError) and fail a test | `lookdev_assign.py` and the tests skip such rows. LOOKDEV.md and HANDOFF say where a variant goes and how |
| 3 | MEDIUM | STATUS and the runbook said all overrides survived a reimport; only group 10 (2 slots, no change) was reimported | Reworded; S09 remains the proof for changing reimports |
| 4 | MEDIUM | `lookdev_assign.py`'s saving of unsaved instances during `--apply` never ran in Unreal | Marked untested above |
| 5 | MEDIUM | This section pointed to the PR instead of recording the findings | This table |
| 6 | MEDIUM | The glass instance and the Nanite rule pick their slots differently: by material and by slot name | New test: a glass-master instance's Blender name must contain "glass" or "water" as a word, and only those may. Documented in LOOKDEV.md |
| 7 | LOW | The 1920 × 956 cause and the 60 fps editor limit are inferences, not measurements | Reworded as probable in every document |
| 8 | LOW | `lookdev_fps.py --setup` has no undo | Its docstring, LOOKDEV.md and HANDOFF say how long it lasts and how to undo it |
| 9 | LOW | `s10_mesh_material_test.py` edits an imported mesh asset's material | Its header now marks it a one-off test, not part of the workflow |
| 10 | LOW | Dates mix 2026-11-03 and 2026-11-04 | The convention is stated under Identity |

## Open questions

- RFI-008 and RFI-009, the facade and floor tile products: the tile sizes are the owner's `proposed` defaults.
- Auto exposure is still on in `L_House`. Manual exposure is set only in `L_LookDev`. The house's exposure is set in S11 for the reference room and in S14 (lighting design) for the whole house.

## Next action

S11, the living/kitchen reference room (LOOK-001): owner look approval on lighting, exposure and finishes. Start with the Normals view (IMPORT-002) and a calmer sky light, then tune the plaster's variation and the island oak.
