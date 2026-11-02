# Session: plan S02, Unreal project baseline

## Identity

- Date/time/timezone: 2026-11-02, afternoon, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), in per-action approval mode while the Unreal MCP server was up. UE 5.8.4 was driven through `unreal-mcp` (127.0.0.1:8100) for checks and folders; the owner did the UI steps and pasted the verify script.
- Human request and authorized scope: "Start S02". During the session the owner:
  - quit Unreal for the move;
  - added the First Person pack in the editor;
  - approved the first archive to iCloud Drive (D013).
- Branch and starting commit: `agent/claude-s02-unreal-baseline-2026-11-02`, cut from the S07b branch at `6ac5263` (PR #11, stacked on PR #10).
- Files/claims owned:
  - the owner's local Unreal project, moved and committed in part (`.uproject` and `Config/`);
  - the new iCloud Drive folder `Modelo VIII Unreal archives`.

  No Blender model changed.

## Changes

- **Move:** `ModelVIII/` → `unreal/ModelVIII/`, with the editor closed. The stale `/ModelVIII/` line was taken out of the local `.git/info/exclude`.
- **In Unreal:**
  - the First Person pack (owner, via Add Feature or Content Pack);
  - `/Game/House/{Maps, Architecture, Materials, Textures, Fixtures, Staging, Lighting, Cinematics}` (MCP `create_folder`).
- **Config/DefaultEngine.ini:**
  - `r.Lumen.HardwareRayTracing=False` (D008);
  - Android file server `bEnablePlugin=False`, with `SecurityToken=` empty. Unreal had rewritten a fresh token on exit, because it generates one only when the value is the `[AUTO]` default.
- **Git rules:**
  - `.gitignore` now ignores `unreal/*/Content/`, `*.uasset` and `*.umap`;
  - `scripts/update_manifest.py` skips them;
  - the manifest now registers the `.uproject`, the 5 Config files and `unreal/archives.json`.
- **New scripts:**
  - `scripts/archive_unreal.py`: archive, verify, restore and status. It leaves out generated folders (top level and plugin level only) and hidden files. It hashes files as it writes them, reads each zip back, writes the record atomically, restores through a temporary folder and warns when the archived Config differs from the checkout. The editor must be closed.
  - `scripts/test_archive_unreal.py`: 13 tests (one slow ZIP64 test runs with `RUN_SLOW_TESTS=1`), now a CI step.
- **Docs and records:**
  - new: docs/UNREAL_PROJECT.md, `unreal/README.md`, `unreal/archives.json`, `evidence/unreal/2026-11-02-s02-pipe001-verify-after-move.json`;
  - updated: project.json (`unreal_version` 5.8.4, `unreal_project`, `stage`), STATUS, HANDOFF, CHANGELOG, BACKLOG (STORE-001 done), the plan tracker and change log, and the phase-0 result.

## Evidence

- **Settings, read in the editor through MCP `SearchCVars`:**
  - `r.DynamicGlobalIlluminationMethod` 1, `r.ReflectionMethod` 1;
  - `r.GenerateMeshDistanceFields` 1, `r.Shadow.Virtual.Enable` 1;
  - `r.Lumen.HardwareRayTracing` 0, `r.AntiAliasingMethod` 4 (TSR);
  - `r.DefaultFeature.AutoExposure` 1.
- **First Person pack:** present, with `BP_FirstPersonCharacter`, `BP_FirstPersonGameMode` and `Lvl_FirstPerson` under `/Game/FirstPerson`, plus `/Game/Weapons`.
- **PIPE-001 check from the new location:** `pipe001_verify.py` at 2026-11-02T17:38:27Z passed 6/6, with max drift 0.0 cm, cube 100 cm and slab 767.08 cm. All 30 objects' bounds are identical to `exports/pipe001-powder-room/unreal-import-check.json`.
- **Archive:** `ModelVIII-20261102T203038Z.zip`, 594 files, 77,177,881 bytes, SHA-256 `55cb2d25…5d4d`. `--verify` passed.
  - A first archive two minutes earlier held two stray `.ruff_cache` files. An earlier lint run had started inside the project folder. The cache was deleted, hidden folders are now skipped, and that zip went to the macOS Trash, so it is recoverable.
- **Restore test:** the committed `.uproject` and `Config/` copied to `work/s02-restore-test`, plus `--restore` of the archive (588 content files), gave a tree hash identical to the working project. That covers the file tree only: the 9 empty folders, including 7 of the new `/Game/House` ones, are not archived. The scratch folder was removed afterwards.
- **After the review fixes:** the existing archive still passes `--verify`, and `--status` reports the project unchanged, so the new collection rules select the same 594 files. The record's `git_commit` field was renamed `git_head`, with `git_tree_had_changes: true`, to match the script.
- **iCloud:** `brctl quota` showed about 1.79 TB free. The local disk had 124 GB free.

## Validation

- `python3 scripts/test_archive_unreal.py -v`: 13 tests OK, including the ZIP64 test run once with `RUN_SLOW_TESTS=1`. No coverage tool is installed, and none was added (TOOLING_SECURITY.md).
- **Code-reviewer pass:** 0 critical, 2 high, 6 medium and 9 low findings.
  - **High:**
    - a file over 2 GiB crashed the zip without ZIP64 and left a `.partial`;
    - folders named Saved, Intermediate or Binaries inside `Content/` were silently dropped.
  - **Medium:**
    - the record was hashed from disk after zipping;
    - every archive tripped `check_project` until the manifest was refreshed;
    - symlinks in excluded folders aborted the archive;
    - restore was not atomic and did not compare Config;
    - `.gitignore` and the manifest disagreed on plugin Content;
    - the recorded commit was misleading.
  - All high and medium findings are fixed, and most low ones: atomic record write, friendly errors, lookup by hash, determinism wording, `create_system`, the 'identical project' wording, `.DS_Store` in the manifest, the Android token note and new tests.
  - Left as noted: template duplicates in `DefaultEngine.ini` and `DefaultEditor.ini`; `r.RayTracing` (S09); and append conflicts in `archives.json` between branches, handled by merging in order.
- `ruff`, `check_project.py`, `test_handoff_policy.py` and /verify ran before the commit.
- **Plan items deferred or left as they were:**
  - **Auto exposure** stays on until S09. With extended luminance range, turning it off fixes exposure near EV100 1, so every existing level renders white until a post-process volume sets exposure.
  - **TAA against TSR:** to be compared in S09.
  - **Startup and default maps:** switched to the house level in S08.
  - **Nanite:** set per mesh at import in S08.
  - **`r.Lumen.TraceMeshSDFs=0`:** the template value is kept, and S09 compares it with 1.

## Open questions

- **Old Unreal recents list:** Unreal's recent-projects list still names the old root path. Opening from the new path updates it. Nothing else depended on the old path; the MCP settings moved with `Saved/`.
- **`/Game/Tests/S07b`:** it is in the first archive. Keep it for S03, or delete it in a later session?

## Next action

S03: finish PIPE-001. Mesh asset names, the reimport loop on the powder room using S07b's route and the "Preserve Editor Changed Properties" setting, and door collision. Archive again after it.
