# Unreal project

Updated 2026-11-09 (plan S02; content layout and materials updated in S10; staging and lighting in S11). This page is the reference for the Unreal side: where the project lives, its fixed settings, its folder layout, and how to rebuild it from Git and an archive. Decisions behind it: D008 (Mac rendering), D013 (storage and location), D015 (MCP), D018 (export format).

## Location and contents

- **Project:** [unreal/ModelVIII/ModelVIII.uproject](../unreal/ModelVIII/ModelVIII.uproject), Unreal Engine 5.8.4 (`EngineAssociation` 5.8), Blueprint-only.
  - Started from the Third Person template; the First Person feature pack was added in S02 (`/Game/FirstPerson`, `/Game/Weapons`).
  - Before S02 it sat at the repository root as `ModelVIII/`. It was moved whole, with the editor closed; asset references are project-relative.
- **Plugins in the .uproject:** ModelingToolsEditorMode, GameplayStateTree, ModelContextProtocol and EditorToolset (D015). Template defaults and engine-enabled plugins come on top.
  - S07b enabled USDImporter for its test only and removed it again.
- **In Git (D013):** the `.uproject` and `Config/` only.
- **Not in Git:**
  - `Content/`: `.uasset` and `.umap` files are ignored, and `scripts/update_manifest.py` skips them;
  - the generated folders `DerivedDataCache`, `Intermediate`, `Saved` and `Binaries`;
  - hidden tool folders.

  Content lives in the dated iCloud archives listed in [unreal/archives.json](../unreal/archives.json).
- **Per user, not in Git:** `Saved/Config/MacEditor/EditorPerProjectUserSettings.ini` holds the MCP server's auto-start on port 8100 (D015). It moves with the folder. A new machine sets it up again, per TOOLING_SECURITY.md.

## How to open the house and walk it

Added in S20 (2026-12-10) for the handover. Nothing here changes the project unless you save.

1. **Open the project.** Quit any other Unreal window. In Finder, open the repository's main folder, then
   `unreal/ModelVIII/`, and double-click `ModelVIII.uproject`. On this Mac it starts in about 20 seconds; on a new
   Mac, or after a restore, the first start compiles shaders and takes longer. If the Project Browser lists an older
   copy (for example S20's restore test, now in the Trash), use Browse… and pick this file.
2. **Open the house.** Unreal starts on the template's Third Person level (`EditorStartupMap`, kept by D069). Choose
   File > Open Level > `Content/House/Maps/L_House`; its sub-levels load with it (D021). If asked to save the starter
   level, choose Don't Save.
3. **Walk.** Press Play (the green triangle). You start 1 m inside the front door (Door 1). Click in the view; W A S D
   walk and the mouse looks; there is no jump or run (D058). Shift+F1 frees the mouse; Esc stops Play. Optionally,
   the backquote key (`` ` ``), `stat fps`, Enter shows the frame rate. Furniture that stands on the floor blocks the
   walker; bedroom 3's walk-in closet is behind a nightstand, by the owner's choice (D059).
4. **The light.** The house is saved at golden hour, the film's look (S18, S19). Other looks (`day`,
   `day-lights-on`, `morning`, `twilight`) are placed by `lighting_place.py --look <name>` ([LIGHTING.md](LIGHTING.md)).
   That changes the lighting level: quit with Don't Save to keep golden hour, or save and make a backup.
5. **Check it (optional).** In the Output Log's Cmd box:
   `py "<repo>/scripts/unreal/verify_house.py" --allow "Staging" "Lighting" "Render" "Site" "Plants" "Film"`.
   It should report 19 of 19 (S20's restored copy did). The full allow list is needed: without "Site" and "Plants" it
   fails on the site's and plants' 200 actors.
6. **Quit.** Unreal Editor menu > Quit (⌘Q). Choose Don't Save unless you changed something on purpose. After a
   saved change, back the project up (below): `python3 scripts/archive_unreal.py --note "why"`.

The film (91 s), its 11 stills and the S17 walk recording are not in this project: they are files in iCloud Drive,
`Modelo VIII Unreal archives/renders/` ([STATUS.md](STATUS.md), current assets). On another Mac, first restore the
project from its newest backup (below); S20 tested that restore on 2026-12-10 ([session](sessions/2026-12-10-claude-s20-step3.md)).

## Settings fixed for the whole build

| Setting | Value | Where | Note |
| --- | --- | --- | --- |
| Dynamic global illumination | Lumen (`r.DynamicGlobalIlluminationMethod=1`) | DefaultEngine.ini | template default; checked in the editor |
| Reflections | Lumen (`r.ReflectionMethod=1`) | DefaultEngine.ini | template default |
| Lumen ray tracing | software (`r.Lumen.HardwareRayTracing=False`) | DefaultEngine.ini | set in S02, per D008. `r.RayTracing=True` and ray-tracing proxies stay as the template set them; S09 checks whether turning them off saves memory on the 16 GB Mac |
| Lumen detail tracing | `r.Lumen.TraceMeshSDFs=0` (global distance field only) | DefaultEngine.ini | template value; compare with 1 in the first lighting test (S09) |
| Mesh distance fields | on (`r.GenerateMeshDistanceFields=True`) | DefaultEngine.ini | needed by software Lumen |
| Virtual shadow maps | on (`r.Shadow.Virtual.Enable=1`) | DefaultEngine.ini | |
| Static lighting | off (`r.AllowStaticLighting=False`) | DefaultEngine.ini | Lumen only |
| Substrate materials | on (`r.Substrate=True`) | DefaultEngine.ini | template value. S10's masters use the classic material inputs, which UE 5.8 converts to Substrate when it compiles (LOOKDEV.md) |
| Anti-aliasing | TSR (`r.AntiAliasingMethod` 4, engine default) | engine | the plan asks to test TAA against it; that is a lighting-stage test (S09) |
| Auto exposure | manual in `L_House` since S11 step 5 (EV100 11, D030), from the unbound volume in `L_House_Lighting`; the engine default elsewhere | `lighting_place.py` (S11) | turning it off project-wide would render every level without a post-process volume white. `L_LookDev` has its own volume with manual exposure (S10). The whole house's exposure, per area if needed, is S14's |
| World units | centimetres | engine | Blender metres × 100, Y negated on import (PIPE-001, S07b) |
| Nanite | per mesh: off for translucent materials, for slots named glass or water and for the meshes named in `NO_NANITE` (the overhead wires, S15; the cooktop's glass and rings, whose 0.5 mm relief Nanite hid, S16 step 3, D054), on for every other mesh | `apply_mesh_rules.py` (S08; both ways since S10, D023) | not a project switch |
| Startup and default maps | `/Game/ThirdPerson/Lvl_ThirdPerson` | DefaultEngine.ini | switch to the house level once it exists (S08) |
| Android file server | off (`bEnablePlugin=False`, empty `SecurityToken`) | DefaultEngine.ini | set in S02: no Android target, and an empty token stops Unreal writing a fresh one into the committed config. An empty token means no authentication, so if the plugin is ever turned on, set a token locally and never commit it |

## Content layout

`/Game/House/{Maps, Architecture, Materials, Textures, Fixtures, Staging, Lighting, Cinematics}` was created in S02.

- **The house (S08, D021):** `/Game/House/Maps/L_House` and its 14 sub-levels `L_House_<id>_<name>`. Imported assets are in `/Game/House/Architecture/<id>_<name>` and `/Game/House/Fixtures/<id>_<name>`.
- **Look-dev (S10, D023):**
  - `/Game/House/Materials/Masters`: the five `M_Arch_*` masters;
  - `/Game/House/Materials/Instances`: the 15 house instances;
  - `/Game/House/Materials/LookDev`: the sky material and the look-dev helpers;
  - `/Game/House/Textures/PolyHaven/<asset>`: the imported textures;
  - `/Game/House/Maps/L_LookDev`: the review level.

  All of them are made by scripts from `unreal/lookdev/`; see LOOKDEV.md.
- **Staging (S11, D025, D028):** `/Game/House/Maps/L_House_Staging`, assets under `/Game/House/Staging`; see LOOKDEV.md.
- **Lighting (S11 step 5, D030):** `/Game/House/Maps/L_House_Lighting` holds the sun, sky light, exposure volume and the
  reference area's fixture lights and glowing faces; `/Game/House/Lighting` holds `M_Light_Diffuser` and its
  `MI_LightFace_*` instances. The template's sun, sky light and height fog in `L_House` are switched off, not deleted.
  All made by `scripts/unreal/lighting_place.py` from `unreal/lighting/lighting.json`; see LIGHTING.md.
- **Older maps:** `/Game/House/Maps` also holds `L_PIPE001_PowderRoom_v31`, S03's powder room from v3.1, with assets in `/Game/House/Architecture/PowderRoom`. It also holds the first v2 import, `L_PIPE001_PowderRoom`, with assets in `/Game/House/PowderRoom`. That one is superseded, with unstable names and the default reimport strategy, and can be deleted once S08's levels exist.
- **Pipelines:** `/Game/House/Pipelines/House_SceneLevel_PreserveEditorChanges` is the level pipeline with the "Preserve Editor Changed Properties" reimport strategy. `import_fbx_scene.py` creates it on first use and uses it for every house import.
- **Test material:** `/Game/House/Materials/MI_S03_PresentationTest` is the orange override used to prove that overrides survive a reimport. The house does not use it (S09's test overrides were removed, and S10's instances replace it); it can be deleted with the old powder-room levels.
- **Tests:** S07b's test levels and assets are in `/Game/Tests/S07b`.
- **Empty folders:** they are not in the archives, because a zip only carries files. They reappear as S08 imports into them.

## Archive and restore (D013)

```sh
python3 scripts/archive_unreal.py --status      # is the project unchanged since the last archive?
python3 scripts/archive_unreal.py --note "why"  # quit Unreal first; writes the zip and its record
python3 scripts/archive_unreal.py --verify "<zip>"
python3 scripts/archive_unreal.py --prune       # D020: keep the 3 newest and milestones, Trash the rest
```

- **Where:** archives go to `~/Library/Mobile Documents/com~apple~CloudDocs/Modelo VIII Unreal archives/` (iCloud Drive), named `ModelVIII-<UTC time>.zip`.
- **What:** each zip holds the `.uproject`, `Config/`, `Content/` and any `Plugins/`. Left out:
  - the generated folders (DerivedDataCache, Intermediate, Saved, Binaries) at the top of the project or of a plugin;
  - hidden files, and hidden top-level folders.

  Folders with those names deeper inside `Content/` are kept. Symlinks are refused. Files over 2 GiB use ZIP64.
- **Hashes:** each file is hashed as it is written, and the zip is read back before it is kept.
  - The record's **tree hash** (every path with its file hash) is the portable check.
  - The zip's own SHA-256 repeats only with the same Python and zlib.
- **Record:** `unreal/archives.json` gives each archive's size, SHA-256, file count and tree hash. It also gives `git_head` and whether the working tree had changes, because an archive is usually made before its session's commit; the commit that adds the entry is the one to pair it with.
- **After each archive:** run `python3 scripts/update_manifest.py`, then commit `unreal/archives.json` together with `assets/manifest.json`. Otherwise `check_project.py` reports the record as changed. The same applies whenever the editor rewrites a `Config/` file: those files are hash-registered on purpose, so a settings change is always a deliberate commit.
- **Cleanup (D020):** after each new archive, run `--prune`.
  - It keeps the 3 newest archives and every milestone. Make a milestone with `--milestone` at the end of a plan phase, before a bulk change, or before a hand-over.
  - It moves the rest to the macOS Trash, never deleting them outright, and marks their record entries `pruned_utc`.
  - It acts only when the newest archive verifies and the other kept archives are on this Mac.
  - It never overwrites anything in the Trash, and it reports, without marking, any archive iCloud has offloaded.
  - The first milestone is `ModelVIII-20261103T000702Z.zip`, the end of phase 0.
- **When to archive:**
  - after any session that changes Content;
  - before a bulk change;
  - before handing the project to another machine.
- **Space:** check iCloud space now and then with `brctl quota`. On 2026-11-02 it showed about 1.79 TB free.

**To rebuild the project from a fresh clone:**

1. Get the latest archive named in `unreal/archives.json` from the owner's iCloud Drive. The owner shares it deliberately (D013).
2. Run `python3 scripts/archive_unreal.py --restore "<zip>"`. It checks the zip against its record (a renamed copy is found by its hash). Then it unpacks `Content/` (and `Plugins/`) into a temporary folder and moves them into `unreal/ModelVIII/`, so a failed restore leaves nothing behind. It never overwrites, and it warns if the archived `.uproject` or `Config/` differ from the checkout, which means the archive is from another commit.
3. Open `unreal/ModelVIII/ModelVIII.uproject` in UE 5.8.4.
4. Optional: enable the MCP server per TOOLING_SECURITY.md.
5. Open `/Game/House/Maps/L_PIPE001_PowderRoom` and run `py "<repo>/scripts/unreal/pipe001_verify.py"` in the Output Log (Cmd). It should pass 6 of 6.

S02 tested this. The committed `.uproject` and `Config/`, plus the first archive restored into a scratch folder, gave a file tree identical to the working project. Empty folders are the exception: they are not archived.

## Driving the editor

- **MCP:** see BLENDER_TO_UNREAL.md, "Driving Unreal through MCP", for the rules. The server listens only once a project is open; the Project Browser alone has no server.
- **Imports:** MCP cannot import files, because its `execute_tool_script` is sandboxed without the `unreal` module. Imports and other editor-Python scripts run as `py "<script>"` in the Output Log's Cmd box.
- **Launching:** from a terminal, `open -a "/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor.app" --args "$PWD/unreal/ModelVIII/ModelVIII.uproject"`.
- **Opening by hand:** double-click `unreal/ModelVIII/ModelVIII.uproject` in Finder, or use Browse… in the Project Browser. A shortcut that still names the project's location from before S02 (for example the Epic Games Launcher's tile) launches the editor with only the name `ModelVIII`. The editor then looks in its own install folder and quits with "Failed to open descriptor file" (S08).
- **The house:** open `/Game/House/Maps/L_House`. Its 14 sub-levels load with it (D021).
