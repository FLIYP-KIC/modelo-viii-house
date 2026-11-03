# Phase 0: foundations (S00–S03)

Read the [plan overview](README.md) first. Each session below is self-contained.

---

## S00: Owner decisions and scope lock

**Goal:** turn the open choices that change the whole build into recorded decisions, so later sessions do not guess.

**Depends on:** nothing. **Owner gate:** yes; the owner answers, and the agent records the answers.

**Context brief:** the repository has the v2 Blender master and a proven one-room FBX import into UE 5.8.4. Several backlog items block a full build: storage (STORE-001), finishes (FIN-001), site (SITE-001) and the drawing conflicts DRAW-001..004. The local Unreal project is `ModelVIII/` at the repository root (Third Person template) and is untracked.

**Tasks:**

1. Walk the owner through each question and record the answer, with date, as a new D0xx entry in docs/DECISIONS.md.
   - **Deliverables:**
     - Video: length, resolution (1080p, 1440p or 4K), frame rate, music/voice.
     - Interactive walkthrough: yes or no.
     - Stills: how many.
     - Audience: sales, client review or permit/coordination.
   - **Accuracy scope:** visible architecture only, or also engineer-sheet elements:
     - visible structure (columns, beams, slab edges) from S-sheets;
     - light fixtures and switches from E-sheets;
     - plumbing fixtures and drains from P-sheets;
     - hidden services excluded unless requested.
   - **Finishes:** use the drawing's "tile selected" sheet, provide product selections, or approve proposed finishes labelled `proposed`.
   - **Site:** real lot (address, north, survey) or an illustrative site. Real solar orientation needs the real site.
   - **Storage (STORE-001):** where Unreal content lives. Options:
     - Git LFS on GitHub (check current quota and cost first);
     - an external drive or cloud folder with dated archives, committing only Config, scripts and evidence;
     - a mix of the two.
   - **Unreal project:** confirm moving `ModelVIII/` to `unreal/ModelVIII/`; keep the name or rename to `ModeloVIII`; add the First Person template pack.
   - **Budget:** paid assets (Fab, furniture models), paid tools, or a rented faster machine or cloud render if 16 GB proves too small. Default: free, CC0 or already-licensed only.
   - **Tool installs:** approve the S01 candidate list or trim it.
2. Mark the plan tracker rows that the answers make unnecessary as `skipped`, with the reason.
3. Update docs/BACKLOG.md items that the decisions resolve.

**Outputs:** docs/DECISIONS.md (new entries), docs/BACKLOG.md, docs/build-plan/README.md (tracker and change log), the four handoff records.

**Verification:** check_project passes. Each decision quotes the owner's answer and date. Nothing is marked `owner confirmed` without that answer.

**Exit criteria:** every question above has a recorded answer, or an explicit "defer to session Sxx" with a default.

**Agent setup:** any model; no tools beyond the repository.

---

## S01: Tool vetting and installation

**Goal:** add the AI tools and skills that make the build faster, but only after each passes docs/TOOLING_SECURITY.md.

**Depends on:** S00 (install approval and budget). **Owner gate:** approval of each install.

**Context brief:** these tools are already in use or pre-reviewed. The register in docs/TOOLING_SECURITY.md has their current status.

- Blender MCP: the add-on is in use.
- Epic's official Claude Code plugin `unreal-engine-skills-for-claude-code` v3.1.2 (GitHub `EpicGames/unreal-engine-skills-for-claude-code-plugin`, commit `0e27bde2b55c`). It pairs with the engine's experimental **ModelContextProtocol** and **AllToolsets** plugins, which ship in UE 5.8 and are off by default.

Until now Unreal was driven by typing `py "<script>"` into the Output Log through screen control, which is slow and fragile.

**Tasks:**

1. For each candidate in the register, run the full review in docs/TOOLING_SECURITY.md:
   - source and maintainer;
   - pinned commit or version;
   - every executable file read;
   - network and file access;
   - MCP tool descriptions checked for hidden instructions;
   - quarantine download;
   - scanners.
   Record the verdict in the register.
2. For approved items:
   - Install the Epic plugin with `/plugin install` from `claude-plugins-official`, pinned to the reviewed version.
   - Enable ModelContextProtocol and the specific toolset plugins needed (done: `EditorToolset` only; `AllToolsets` was refused, D015) in the project only, not engine-wide.
   - Start the server with `ModelContextProtocol.StartServer`.
   - Connect Claude with a local-scope `claude mcp add` entry instead of a generated `.mcp.json` (done: `unreal-mcp` on 127.0.0.1:8100, D015). Never commit a `.mcp.json`.
3. Smoke test: list the level actors over MCP and compare them with `pipe001_verify.py` output.
4. Document safe use:
   - save and commit before MCP sessions;
   - never run with permission-skipping modes;
   - treat `execute_tool_script` as arbitrary code;
   - the server listens on localhost (port 8100 here) and any local process can reach it.
5. Re-review the Blender MCP add-on already in use and record it, since it was installed before this policy existed.

**Outputs:** updated register in docs/TOOLING_SECURITY.md; an operational note in docs/BLENDER_TO_UNREAL.md; a session record with scan output summaries.

**Verification:** the register lists name, source, pinned version/SHA, license, reviewer, date, verdict and uninstall steps. The smoke-test output is quoted in the session record.

**Exit criteria:** each approved tool works in a smoke test, each rejected tool has a reason, and nothing unvetted is installed.

**Agent setup:** strongest model for the code review part. Use Bash and the GitHub CLI for read-only review.

**Result (2026-11-01):** done. See D015, the register in docs/TOOLING_SECURITY.md and evidence/tooling/2026-11-01-s01-tool-review.json.

---

## S02: Unreal project baseline

**Goal:** a clean, documented Unreal project in the agreed place, with settings fixed for the whole build.

**Depends on:** S00, S01, and PR #1 merged (merged 2026-11-01).

**Context brief:** the local project `ModelVIII/` (UE 5.8.4, Third Person, Blueprint) sits at the repository root and holds the PIPE-001 test level `/Game/House/Maps/L_PIPE001_PowderRoom` and assets in `/Game/House/PowderRoom`. unreal/README.md says projects belong under `unreal/`. Generated folders (DerivedDataCache, Intermediate, Saved, Binaries) are git-ignored.

**Tasks:**

1. Close the editor. Move the project to the S00-approved path, normally `unreal/ModelVIII/`.
   - Content references are project-relative, so a whole-folder move is safe.
   - Reopen the project, then rerun `pipe001_verify.py` to confirm nothing broke.
2. Add the First Person feature pack: Content Drawer → Add → Add Feature or Content Pack.
3. Set project settings for the whole build and record each value in a new docs/UNREAL_PROJECT.md:
   - **Lighting:** Dynamic GI and Reflections = Lumen (software ray tracing, D008); Generate Mesh Distance Fields on; Virtual Shadow Maps on.
   - **Exposure and image:** Auto Exposure off by default, using manual exposure set per post-process volume; default anti-aliasing recorded (TSR or TAA on Mac; test both).
   - **Units and scale:** world units stay centimetres.
   - **Nanite:** on for opaque architectural meshes, off for glass and translucent meshes.
   - **Maps:** editor startup map and game default map set to the house level once it exists.
4. Create the content folder layout: `/Game/House/{Maps,Architecture,Materials,Textures,Fixtures,Staging,Lighting,Cinematics}`.
5. Apply the S00 storage decision (STORE-001).
   - With LFS: add `.gitattributes` for `*.uasset` and `*.umap`, plus a lock policy.
   - Without LFS: commit `.uproject`, `Config/` and scripts only, and add a documented archive routine.
6. Update project.json: `unreal_version`, `unreal_project`, and `stage` if it changes.

**Outputs:** the moved project; docs/UNREAL_PROJECT.md; .gitattributes or the archive routine; project.json; updated unreal/README.md.

**Verification:** `pipe001_verify.py` passes 6/6 from the new location. check_project passes. `git status` shows no generated Unreal folders.

**Result, S02 (2026-11-02):** done.

- **Move:** the project is at `unreal/ModelVIII/`. `pipe001_verify.py` passed 6/6 there, with all 30 meshes at the same bounds as the first import (`evidence/unreal/2026-11-02-s02-pipe001-verify-after-move.json`).
- **First Person:** the pack is added (`/Game/FirstPerson`, `/Game/Weapons`).
- **Settings:** checked in the editor and recorded in docs/UNREAL_PROJECT.md. Lumen GI and reflections run on software ray tracing (set explicitly), with distance fields, virtual shadow maps and TSR.
  - **Deferred to S09:** auto exposure off, because with no post-process volumes yet every level would render white, and the TAA comparison.
  - **Nanite:** per mesh, at import (S08).
  - **Maps:** switched to the house level in S08.
- **Folders:** the `/Game/House/…` layout is created.
- **Storage:** without LFS (D013). Git tracks the `.uproject` and `Config/`; `scripts/archive_unreal.py` writes zips with a portable tree hash to iCloud Drive and records them in `unreal/archives.json`. The first archive restored to an identical file tree (empty folders are not archived). The Android file server's security token is kept out of the committed config.

**Exit criteria:** an agent can clone the repository and, following docs/UNREAL_PROJECT.md, reach the same project state, either from Git or from the documented archive.

**Agent setup:** default model. Use Unreal MCP (`unreal-mcp`, 127.0.0.1:8100; D015), keeping console `py` scripts as the fallback. Moving the project keeps `ModelVIII.uproject`'s plugin entries. Copy the per-user `Saved/Config/MacEditor/EditorPerProjectUserSettings.ini` MCP section if `Saved/` does not move.

---

## S03: Finish PIPE-001 (stable names, reimport, collision)

**Goal:** prove the edit → re-export → reimport loop on the powder room before scaling it to the whole house.

**Depends on:** S02.

**Context brief:** the first import passed. Bounds were exact, the cube measured 100 cm, the slab 767.08 cm, and the toilet faces −Y. Open issues:

- static mesh assets are named after Blender mesh data (`Cube_208`, `…tank_002`), which may not survive a reimport;
- the translucent glass sits on a Nanite mesh;
- 49 normal/tangent warnings were logged;
- door collision is untested.

The scene reimport asset is `/Game/House/PowderRoom/SceneImport_Modelo-VIII-v2-powder-room`.

**Tasks:**

1. Add an export option to `scripts/fbx_export.py` and its spec that sets each exported mesh's data name to its object name, in memory only, before export. Re-export, then confirm in the FBX contents that mesh names equal object names.
2. Make a small, recorded test edit in a **new revision copy** of the master, never the master. For example, move the lavatory 5 cm along X.
   - Re-export to the same FBX path.
   - Reimport through the SceneImport asset.
3. Before the reimport, apply a presentation override in Unreal (a material instance on the wall). After the reimport, check:
   - the override survives;
   - the edited object moved by exactly 5 cm;
   - no duplicate assets appeared.
4. Disable Nanite on the glass mesh, or set its material to a supported mode. Look at the warning meshes in Lit and Normals view modes and record the findings.
5. Press Play and walk through Door 7 as the template character. Record whether collision blocks it. Fix collision on the imported meshes if needed (simple boxes for walls; keep doorways open).
6. Generalize the verify script to accept the record path as an argument, so S08 can reuse it.
7. Discard the test revision copy once the evidence is recorded; it is a test, not a design change.

**Outputs:** updated export and verify scripts; `exports/pipe001-powder-room/` with a reimport record; session record with before/after evidence.

**Verification:** after reimport, `pipe001_verify.py` passes against the edited record. Asset names are stable. The override survives. Collision lets the player pass the door.

**Exit criteria:** PIPE-001 is marked done in docs/BACKLOG.md, with the reimport procedure written into docs/BLENDER_TO_UNREAL.md.

**Result, S03 (2026-11-02):** done with exceptions. Evidence: `exports/pipe001-powder-room-v3.1/`.

Two verification items are not met:
- the player cannot pass the door, because the template characters are too wide (S12, TOUR-001);
- the Normals view was not inspected (IMPORT-002).

- **Route change:** the S07b findings changed the route. The old v2 import (`/Game/House/PowderRoom`) used unstable names and the default "Apply No Properties" strategy, so a Blender move could never arrive. The powder room was re-exported from v3.1 instead (`export-spec.json`, `stable_mesh_names`) and imported fresh into `L_PIPE001_PowderRoom_v31` and `/Game/House/Architecture/PowderRoom`, with the house pipeline.
- **Names:** all 30 static mesh assets carry their object's name. The FBX geometry names were checked in the export.
- **Test edit:** the lavatory, tap and trap moved 5 cm in a test copy made with `scripts/make_test_revision.py`, then re-exported to the same FBX path and reimported. The check passed 7/7 against the edited record, with 0.0 cm drift. The orange test material on the lavatory and a wall survived, and no asset was added or removed.
- **Revert:** a re-export from the master and a second reimport also passed 7/7.
- **Glass and normals:** Nanite is off for the window glass and toilet water. 40 normal/tangent warnings remain on 20 mostly bevelled meshes; no fault is visible in the Lit view, and the Normals view was not inspected.
- **Collision:** before the rules, a Play test fell through the floor. `scripts/unreal/apply_mesh_rules.py` sets exact-shape collision on every mesh and no collision on the door-leaf mesh (a per-actor setting does not hold, because of `bUseDefaultCollision`). After it, the character stands and the walls block.
  - Simulate-mode traces confirm the doorway is clear and the frame and walls block.
  - Every rule survived both reimports.
  - The template characters (68–70 cm) are wider than the 63.1 cm door, so walking through it is left to the walkthrough pawn (S12, TOUR-001).
- **Verify script:** `pipe001_verify.py` takes `--record` and `--output`. It checks mesh asset names for stable-name exports, and fails on mesh actors outside the record.
- **Code review:** the three Unreal scripts were hardened after the review, then passed a final run: reimport, rules check 30/30, verify 8/8. Door leaves without collision are recorded as D019, provisional. Added, deleted and renamed objects are left to S09 (PIPE-002), with rules re-applied after every reimport.

**Agent setup:** default model; Blender (background) plus Unreal (MCP or console).
