# Handoff to the next agent

Updated: 2026-11-04. Last change: plan session S10, the look-dev foundation. Five shared master materials and 15 house instances are written from `unreal/lookdev/materials.json` (D023, [LOOKDEV.md](LOOKDEV.md)) and set as actor overrides on 628 of the house's 629 material slots. Four Poly Haven CC0 texture sets were approved and checked. `L_LookDev` is the review level, and frame rates were measured (house 31–36 fps near 1080p). See the [S10 session](sessions/2026-11-03-claude-s10-look-dev.md). Before that: plan session S09, the update loop. The glass garage door (D022) went from the build scripts to Unreal, a test move, reshape, delete and rename went through and were reverted, and Unreal-side overrides survive now that each group's sub-level is reimported on its own (D021). The procedure is in [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md); see the [S09 session](sessions/2026-11-03-claude-s09-update-loop.md). Before that: the question-sheet update. RFI-006 was answered by the owner: a glass sectional garage door (D022). RFI-014 (that door's size and headroom) and RFI-015 (six electrical symbols that land on a window or past a wall end) were added, RFI-010 and RFI-001 were sharpened, with a site-risk summary in [RFI.md](RFI.md); see the [session](sessions/2026-11-03-claude-rfi-update.md). S09 should add the garage door as its real Blender change. Before that: plan session S08, the whole v3.1 house in Unreal. 14 FBX groups were imported into `L_House` with one sub-level each (D021): 626 meshes, check 18/18 at 0.0001 cm, IMPORT-001 fixed. See the [S08 session](sessions/2026-11-02-claude-s08-full-house-import.md) and the full-house procedure in [BLENDER_TO_UNREAL.md](BLENDER_TO_UNREAL.md). PR #10–#14 were merged to main on 2026-11-02 at the owner's request. Before S08: the Unreal backup cleanup rule (D020, `archive_unreal.py --prune`); see the [session](sessions/2026-11-02-claude-archive-cleanup-rule.md). Before that: plan session S03, the PIPE-001 reimport proof. The v3.1 powder room was imported with stable names and the preserve pipeline, and a 5 cm edit and its revert were reimported cleanly, with overrides and collision rules surviving (PIPE-001 done). See the [S03 session](sessions/2026-11-02-claude-s03-pipe001-reimport.md) and the procedure in [BLENDER_TO_UNREAL.md](BLENDER_TO_UNREAL.md). Before that: plan session S02, the Unreal project baseline. The project moved to `unreal/ModelVIII/`, the First Person pack was added, settings are in [UNREAL_PROJECT.md](UNREAL_PROJECT.md), and the first iCloud archive is recorded; see the [S02 session](sessions/2026-11-02-claude-s02-unreal-baseline.md). Before that: plan session S07b, the Unreal-side FBX/USD import and reimport test, which confirmed D018 (FBX per collection) and its S08 conditions; see the [S07b session](sessions/2026-11-02-claude-s07b-unreal-format-test.md). Before that: plan session S07a, the export-ready v3.1 master and the provisional export format D018; see the [S07a session](sessions/2026-11-01-claude-s07a-export-readiness.md). PR #1–#9 were merged before it. Before that: plan session S06b, the 169 engineer-sheet elements placed in v3 (v3 room audit 169 ok / 1 wrong / 1 missing; EP-01 ok); see the [S06b session](sessions/2026-11-01-claude-s06b-elements.md). Before that: plan session S06a, the v3 master with the architectural corrections (v3 room audit 156 ok / 1 wrong / 12 missing; master audit 25/25); see the [S06a session](sessions/2026-11-01-claude-s06a-v3-corrections.md). Before that: plan session S05b, the room audit part b (166 checks: 123 ok / 24 wrong / 19 missing; 169 engineer-sheet elements tabulated); see the [S05b session](sessions/2026-11-01-claude-s05b-room-audit.md) and [findings](ACCURACY_FINDINGS.md). Before that: S05 part a, the room audit (95 ok / 8 wrong / 14 missing); see the [S05 session](sessions/2026-11-01-claude-s05-room-audit.md). Before that: S04, the drawing register and RFI list; see the [S04 session](sessions/2026-11-01-claude-s04-drawing-register.md). Before that: S01, tool vetting and installation (D015); see the [S01 session](sessions/2026-11-01-claude-s01-tool-vetting.md). Before that: S00, the owner's scope decisions D010–D014; see the [S00 session](sessions/2026-11-01-claude-s00-owner-decisions.md). Before that: wrote the [full-house build plan](build-plan/README.md) and the [tool security gate](TOOLING_SECURITY.md); see the [plan session](sessions/2026-11-01-claude-full-house-build-plan.md). Before that: first Unreal import of the PIPE-001 powder room FBX, with scripted checks. See [Unreal import session](sessions/2026-11-01-claude-pipe001-unreal-import.md) and the earlier [PIPE-001 export session](sessions/2026-10-30-claude-pipe001-fbx-export.md). Earlier: [bootstrap session](sessions/2026-10-30-codex-repository-bootstrap.md) and [publication verification](sessions/2026-10-30-codex-publication-verification.md).

## Begin here

Read AGENTS.md and STATUS.md, inspect Git state, fetch if possible, and confirm the owner's next task. The repository's current files and project.json replace assumptions from an agent's private memory. Only continue changes the owner has authorized.

**The work now follows the [full-house build plan](build-plan/README.md).** S00 (D010–D014), S01 (D015), S02, S03, S04, S05, S05b, S06a, S06b, S07a, S07b, S08, S09 and S10 are done. **S11** (the living/kitchen reference room, LOOK-001) comes next. Any change to the house's geometry follows [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md); any change to its materials follows [LOOKDEV.md](LOOKDEV.md).

S11 starts from S10's state:

- **The house:** `L_House` with 14 sub-levels (`exports/house-v3.1/groups.json`). Final check 19/19 after S10's work (`exports/house-v3.1/unreal-import-check.json`, a copy of `evidence/unreal/2026-11-03-s10/6e-verify-after.json`; its `materials` lists now show the look-dev instances). The newest archive and last milestone is `ModelVIII-20261104T152614Z.zip` (S10).
- **Materials (D023):**
  - Change values in `unreal/lookdev/materials.json`, then run `py "<repo>/scripts/unreal/lookdev_build.py"`; never edit an instance by hand.
  - Put instances on the house with `lookdev_assign.py --apply`, then `--check`. Its report must say `passed` with 628/629 slots; the 1 m scale cube is the one expected exception.
  - A room variant is a child instance in `materials.json`'s `instances` list, with its `parent` set to the house instance and no `blender` name. `lookdev_assign.py` skips such rows and does not yet take per-object choices; add that before giving one room's surfaces a different instance (LOOKDEV.md, "How to dress a room").
- **After any reimport:** run `apply_mesh_rules.py` (Nanite now follows the materials both ways), then `lookdev_assign.py --apply` and `--check`, then `verify_house.py`.
- **Review level:** `/Game/House/Maps/L_LookDev`, rebuilt by `lookdev_level.py` from `unreal/lookdev/views.json`. Its exposure is manual; `L_House` still has auto exposure and the template's sky light (S11/S14).
- **Frame rates:** `py "<repo>/scripts/unreal/lookdev_fps.py" --setup` once per editor session, then `--spots house` or `--spots lookdev`, then click Play. Baseline: the house 30.8–36.3 fps at 1920 × 956 (as Unreal reported the window), `L_LookDev` 60 fps (probably the editor's frame-rate limit). The setting from `--setup` lasts at least for the editor session; to undo it, set Play → Advanced Settings → New Window Size back.
- **Open from S10:** the Normals-view check of the import warnings (IMPORT-002); the blotchy, bluish walls (sky light and plaster variation); the pale island oak.
- **Textures:** the downloads are in `~/Tools/quarantine/2026-11-03-s10-polyhaven/` (not in Git). Their imported copies travel in the archives. A new texture needs the TOOLING_SECURITY.md checks, an ASSET_SOURCES.md row, the owner's approval and a row in the download record before `lookdev_build.py` will use it.
- **FBX paths:** S08–S10 ran in the Claude Code worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`, so the SceneImport assets store that folder's FBX paths.
  - `import_house.py --reimport` reads each group's FBX from the checkout it runs in.
  - The first reimport from another checkout is untested. Run a no-change `--reimport --only 10` there and check its report (`source_changed: true`, nothing added or removed).
- **Content location:** the Unreal content lives only in the main checkout, which is on main at `660fa42` (S09 merged).
  - Archive there, then copy only the new entry into the working branch's `unreal/archives.json`, and prune from the working branch.
  - The working branch's `scripts/unreal/*.py` are the ones to run: give the worktree's path in each `py` line.
- **Opening the project:** open the `.uproject` by its path; the Launcher's tile is stale (UNREAL_PROJECT.md).

The reimport procedure in BLENDER_TO_UNREAL.md ("Reimport procedure", S03, and "Full-house procedure", S08) covers D018's conditions:

- the "Preserve Editor Changed Properties" reimport strategy, with imported actors never moved in Unreal;
- reimport through the SceneImport asset, the editor's route;
- evaluated meshes exported under their object names;
- collision, set on meshes by `apply_mesh_rules.py` and re-applied after every reimport.

To repeat the Unreal format test:

1. `python3 scripts/run_format_test.py --record work/format-test/format-test-record.json`
2. `python3 scripts/run_format_test.py --edit --out work/format-test/edited --record work/format-test/edited/format-test-record.json`
3. In the editor's Output Log (Cmd): `py "<repo>/scripts/unreal/s07b_format_test.py" --reset`

The USD pass needs the USD Importer plugin, which is now disabled again. Without it, that pass records an error.

The master v3.1 is produced by two scripted stages and should never be hand-edited:

1. `python3 scripts/run_build_v3.py --force --previews assets/previews` builds v3 from v2: the S06a corrections, then the S06b elements (`scripts/place_elements.py`).
2. `python3 scripts/run_build_v3.py --stage export --force` builds v3.1 from v3 (`scripts/prepare_export.py`).

To change geometry, change those scripts and rebuild both stages. Then re-run the room audit on v3.1 and the master audit (`--output evidence/v3/master-audit.json`), and refresh the manifest.

Items marked conflicts (RFI-003, RFI-005, RFI-012, RFI-013) keep their stated defaults; ST-02 stays wrong until RFI-003 is answered. The owner answered OQ-1…OQ-4 (D017). The RFIs can be forwarded to the architect. Unreal can be driven through the `unreal-mcp` MCP server (127.0.0.1:8100); read the MCP safety rules in BLENDER_TO_UNREAL.md first. After that, pick the lowest-numbered session whose dependencies are done, and update its tracker row when you finish. Respect D013: never commit Unreal `Content/`, renders or textures. Before installing or downloading anything, follow [TOOLING_SECURITY.md](TOOLING_SECURITY.md).

The first technical milestone is the **reimport half of the one-room proof** (plan S03), followed by the living/kitchen reference (S11). See [ordered setup](BLENDER_TO_UNREAL.md). The powder room FBX passed its Blender-side checks ([export record](../exports/pipe001-powder-room/export-record.json)) and its first Unreal 5.8.4 import ([Unreal check](../exports/pipe001-powder-room/unreal-import-check.json)). The owner's Unreal project is at `unreal/ModelVIII/` (S02). Git tracks only its .uproject and Config/; content is ignored and archived to iCloud with `scripts/archive_unreal.py` (D013). See [UNREAL_PROJECT.md](UNREAL_PROJECT.md) for settings, archiving and restore. Archive after any session that changes Unreal content (Unreal closed), then run `--prune` (D020), then `python3 scripts/update_manifest.py`, and commit `unreal/archives.json` with `assets/manifest.json`.

## Practical sequence

1. Run `python3 scripts/check_project.py` from the repository root. Inspect the canonical Blender file with `python3 scripts/run_blender_audit.py` if Blender is available. Record any skipped tool checks.
2. Check the installed Blender, UE, operating-system and graphics-tool versions; do not assume the previous Mac environment exists in another agent's workspace. Baseline was Blender 5.2.3 LTS on an M4 Mac mini with 16 GB memory.
3. Start from assets/models/Modelo-VIII-reviewed-v2.blend and its architectural scene. Work in a new revision/copy. Do not start from archive/v1/ or a clipped review scene.
4. Done on the Blender side: `exports/pipe001-powder-room/` holds the FBX, its spec and its record (100 cm unit factor, 1 m cube = 100 cm, 30 meshes round-trip within 1 mm). Re-run with `python3 scripts/run_fbx_export.py --spec exports/pipe001-powder-room/export-spec.json`. Done in Unreal for the first import: in the editor's Output Log (Cmd mode), `py "<repo>/scripts/unreal/pipe001_import.py"` then `py "<repo>/scripts/unreal/pipe001_verify.py"`. Cube 100 cm, slab 767.08 cm, Blender +Y → Unreal −Y confirmed, every mesh matches its Blender bounds. Name mapping is in the report; mesh asset names follow Blender mesh-data names (`Cube_208`), so make them stable before the reimport test.
5. In Unreal, the first import created `SceneImport_Modelo-VIII-v2-powder-room` for scene reimport. Keep Unreal lighting/staging separate. Demonstrate a small Blender edit and reimport while retaining presentation materials; keep before/after evidence. Confirm collision permits door and stair access.
6. Save version/tool settings and evidence. Update the four handoff records, manifest and current pointers if applicable. Submit the branch for review.

## Do not lose these facts

- Three toilets intentionally face different directions; see MODEL_REFERENCE.md. The previous generic orientation caused a real error.
- Some tour geometry is shared between scenes inside one .blend; the two saved .blend files are not linked copies.
- Review scenes are clipped snapshots; regenerate them after architecture changes.
- The existing video is a staged concept assembled from multiple shots, not a continuous playable walkthrough.
- No finish palette, manufacturer fixture set, actual site orientation/survey, or Unreal integration has been approved as final.
- Historical scripts assume old machine paths and in-memory state. The archived snippets are not a complete rebuild recipe. Use the saved v2 model for continuation.

## Repository collaboration state

No ongoing binary editing claim is carried forward by the bootstrap. Read WORK_IN_PROGRESS.md and remote PRs before starting. Publication/private visibility was verified; the GitHub URL is recorded in project.json. The current private-account capability returned a Pro requirement for branch protection. CI and PR rules do not constitute a server-enforced merge block; see REPOSITORY_SETTINGS.md. Session documents deliberately avoid their own final commit hash; use Git history to obtain the actual final commit and CI result.
