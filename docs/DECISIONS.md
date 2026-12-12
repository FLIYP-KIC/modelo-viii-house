# Decision record

Add dated decisions with context, evidence and consequences. Supersede explicitly rather than deleting earlier reasoning. A proposed decision is not owner approval.

## D001 — use the supplied design (owner confirmed, prior conversation)

The PDF filename says Santa Isabel, while title blocks identify Montecentro, Carolina, September 2024. The owner explicitly said to use this design. Preserve both identities. Actual lot location and orientation remain unconfirmed.

## D002 — preserve the plan-derived unit basis (established in v1/v2)

A-1 vectors were interpreted at 18 PDF points per foot. Geometry uses metres with Imperial display, unit scale 1. Use the documented slab width and datums as regression checks. Printed area totals conflict and were not used to scale geometry. See MODEL_REFERENCE.md.

## D003 — room-specific fixture direction (v2 correction)

The shared generic toilet orientation was wrong in two rooms. V2 uses explicit facing vectors, source references and corrected geometry for each WC. New fixtures must be compared individually with plan/elevation evidence.

## D004 — Blender master and Unreal presentation (recommended workflow, 2026-10-30)

Keep architecture in Blender and presentation materials, lighting, landscaping, interaction and cinematic sequences in Unreal. Use a tested export/reimport path before optional bridge tools. This is the planned workflow, not evidence of a completed integration or an owner-approved final finish scheme.

## D005 — shared repository memory (owner requested, 2026-10-30)

The owner requested a new private GitHub repository with rules and documents usable by other AI agents. AGENTS.md is canonical policy; provider entry files direct agents there. Status, handoff, session records, changelog, decisions and evidence travel with every PR. Credentials, provider-private chat history and machine configurations do not.

## D006 — preserve original evidence, supply safe entry points (bootstrap, 2026-10-30)

Keep original script snippets and v1 outputs as an explicitly historical archive. Do not claim a reproducible pipeline that was never established. Provide new repository-relative, non-mutating auditing commands; a supported rebuild/export pipeline is a separate future task.

## D007 — binary storage and update review (bootstrap, 2026-10-30)

Current assets are small enough individually for ordinary Git; register hashes and prohibit text merges. No Git LFS storage service is configured at bootstrap. Before adding large Unreal assets, select and document an appropriate LFS/storage arrangement with its access and cost implications. Keep generated caches and image sequences out of Git. Default subsequent shared changes to branches/PRs; CI is not a guarantee of enforced branch protection.

Publication verification on 2026-10-30 confirmed private visibility. The branch-protection API returned HTTP 403 requiring Pro for this private repository. Retain privacy and the documented/CI-checked working agreement; do not make the repository public or buy an upgrade as an implicit workaround. See REPOSITORY_SETTINGS.md.

## D009 — full-house build plan and tool security gate (owner requested, 2026-11-01)

The owner asked for a complete, session-by-session plan to bring the whole house from the Blender master into Unreal Engine as a realistic, cinematic, 1:1 representation of the architect's and engineers' drawings. The plan must be readable by any AI agent. The owner also required a security check before anything downloaded is used on the computer.

Adopted:

- **docs/build-plan/** is the shared roadmap: 21 sessions, S00–S20, in five phases, with dependencies, owner gates, exit criteria, invariants and a change protocol. The session contents are proposals until S00 records the owner's scope decisions. AGENTS.md remains the canonical policy.
- **docs/TOOLING_SECURITY.md** is mandatory before installing or using any skill, plugin, MCP server, add-on, CLI tool or downloaded asset. It defines trust tiers, a read-before-download review, quarantine download, scans, least privilege, a register of verdicts and re-review on every update.

Consequences:

- Accuracy and realism are tracked separately, with tolerances.
- The engineers' sheets (S, E, P) enter scope through S04/S05.
- Nothing new is installed until S01 completes its reviews with owner approval.

## D010 — deliverables and audio (owner confirmed, 2026-11-01, plan S00)

- **Deliverables:** a cinematic video, an in-editor first-person walkthrough and a set of still images. No packaged or shareable walkthrough app, so S17 step 4 is not needed.
- **Video:** 1080p, about 90 seconds. Frame rate defaults to 24 or 30 fps, chosen in S18.
- **Audio:** music only, with no voiceover. Use the existing synthesized v2 score or a free/CC0 track registered in ASSET_SOURCES.md.
- **Stills:** the owner did not set a count. Default: four exterior views plus one per main room, confirmed with the storyboard in S18.

## D011 — 1:1 scope includes the engineers' sheets (owner confirmed, 2026-11-01, plan S00)

Model, where they would be visible in the finished house:

- light fixtures (E sheets);
- plumbing fixtures and drains (P sheets);
- exposed structure (S sheets).

Hidden services (conduit, pipe runs, reinforcement) stay out of scope. Positions taken from diagrammatic E/P sheets carry the ±5 cm tolerance and `per E-x` / `per P-x` labels from the build plan.

## D012 — finishes and site (owner confirmed, 2026-11-01, plan S00)

- **Finishes:** use the drawing set's tile-selection sheet where it specifies a finish. The agent proposes everything else, labelled `proposed` until the owner approves it (LOOK-001 in S11 is the first approval). FIN-001 stays open for actual product selections.
- **Site:** illustrative. A believable Puerto Rico setting, labelled illustrative in docs and video title cards. Sun direction and terrain are not claimed to be real. SITE-001 stays open; real lot data can replace the illustrative site later.

## D013 — Unreal storage and project location (owner confirmed, 2026-11-01, plan S00; resolves STORE-001)

- **Git:** holds the `.uproject`, `Config/`, scripts, export specs and records, and small evidence. Unreal `Content/` (.uasset/.umap), textures, renders and image sequences stay **out of Git**.
- **Archives:** Unreal content is archived as dated archives in iCloud Drive. A SHA-256 and date for each archive is recorded in the repository, so agents can verify and restore a known state. S02 sets up the archive folder, the ignore rules and the routine, and checks free iCloud space.
- **Project:** move `ModelVIII/` to `unreal/ModelVIII/`, keeping the name, and add the First Person feature pack. The PIPE-001 test level and assets move with it.
- **Consequence:** another machine or agent cannot open the Unreal content from Git alone. It needs the latest archive, which the owner shares deliberately. iCloud Drive is the owner's own account; the private drawings themselves stay in the private repository.

## D014 — budget and tool approvals (owner confirmed, 2026-11-01, plan S00)

- **Budget:** free/CC0 only. No paid assets, paid tools, rented machines or cloud rendering. Blender MCP generators that cost credits stay off. If 16 GB of memory limits quality, optimise (texture sizes, sub-levels, render settings) rather than buy.
- **Tools approved for vetting and, if they pass docs/TOOLING_SECURITY.md, installation in S01:**
  - Epic's `unreal-engine-skills-for-claude-code` plugin, plus the engine's ModelContextProtocol and AllToolsets plugins (project-only);
  - a formal re-review of the Blender MCP already in use;
  - an MCP/skill security scanner, provided its data handling is checked first and no private content leaves the machine without separate consent.

## D015 — S01 tool configuration (owner approved, 2026-11-01, plan S01)

The owner approved each install step after the reviews (evidence/tooling/2026-11-01-s01-tool-review.json).

- **Unreal MCP:** the Unreal project enables only `ModelContextProtocol` and `EditorToolset`. `AllToolsets` is refused because it would add an outbound MCP client and game toolsets the build does not need. The server auto-starts on **127.0.0.1:8100**, since port 8000 belongs to Docker Desktop on this Mac. That setting is per user, in `Saved/Config`, not in Git.
- **Claude Code:** connects through a local-scope `unreal-mcp` entry, with Epic's plugin installed at local scope. No `.mcp.json` is committed.
- **Blender MCP:** pinned to `mcp-for-blender@2.2.6`, with its anonymous telemetry turned off in both the Claude Code and Claude Desktop configs.
- **Scanning:** Snyk agent-scan is not adopted because it needs an account and uploads skill and tool text. The offline `scripts/scan_quarantine.py` is the standard scanner instead.

Consequence: other machines need the same per-user steps (docs/TOOLING_SECURITY.md register, "Notes" column). Agents may now drive Unreal through MCP instead of screen control, under the safety notes in docs/BLENDER_TO_UNREAL.md.

## D016 — clarification of D012's finish source (S04 finding, 2026-11-01; owner confirmed the same day, OQ-4)

D012 says to use "the drawing set's tile-selection sheet". The full read in S04 found no such sheet. The drawings instead give:

- the **A-6 finish schedule** (PDF page 7): material types per room. Ceramic tile floors with 3" tile bases, mosaic at showers, shower walls tiled to 8'-0", polished concrete in the carport and storage, smooth cement plaster with white matte paint on walls and ceilings. No products are named.
- a **"tile selected by developer"** note for the front facade's upper volume (A-3, PDF page 4).

Until the owner answers OQ-4, the build reads D012 as: use the A-6 finish schedule's material types and the A-3 facade-tile note where the drawings specify them, and propose products, labelled `proposed`, everywhere else. This changes no owner choice; it corrects the description of the source. See docs/DRAWING_REGISTER.md and docs/RFI.md (RFI-008, RFI-009).

## D017 — owner answers to the S04 questions (owner confirmed, 2026-11-01)

- **OQ-1, A/C:** model the visible A/C equipment from M-1 (PDF page 12) as correctly sized generic units, labelled `per M-1, generic`. That covers wall-mounted air-handler heads in the living area and bedrooms, and roof condensing units with exposed conduit. This extends D011's visible-elements scope to the mechanical sheet.
- **OQ-2, site:** the illustrative site (D012) is a **generic Puerto Rico setting**, not modelled on the Montecentro location in the title blocks. Ground is set at −0'-8" below the first floor per A-3. Sun direction and terrain remain illustrative, and SITE-001 stays open for real lot data.
- **OQ-3, appliances:** show the N.I.C. appliances at their drawn positions as generic models labelled `staging`: cooktop, microwave, convection oven, refrigerator, washer and dryer.
- **OQ-4, finishes:** follow the A-6 finish schedule's material types (D016 confirmed). Specific tiles and colours are proposed for owner approval, starting with the S11 reference room.

The architect RFIs (RFI-001…010) remain open with their stated defaults.

## D008 — Mac rendering baseline (recommendation checked 2026-10-30)

Start with Lumen software ray tracing on the M4/16 GB environment and test a modest scene first. Epic lists software Lumen support on Apple Silicon; hardware RT support is experimental in current Mac documentation. Epic's documented Path Tracer requirements list Windows/DirectX 12. Re-check the installed UE release before choosing rendering features. Blender Cycles/Metal is another final-render option; Unreal is not required for photorealism. Sources are linked in BLENDER_TO_UNREAL.md.

## D018 — export format and grouping (provisional 2026-11-01, plan S07a; confirmed by the Unreal test 2026-11-02, plan S07b)

**Choice: FBX, one file per numbered collection, imported with Interchange scene import (File → Import Into Level) and a scene pipeline whose reimport strategy is "Preserve Editor Changed Properties".**

S07a's Blender-side test (`python3 scripts/run_format_test.py`, record `evidence/v3/format-test-record.json`) exported 92 meshes from v3.1, both ways. They are collection 06 plus collection 09, which holds the 22 parented fixture parts; 30 of the 92 carry custom properties. Each file was re-imported into an empty Blender session:

| | FBX | USD |
| --- | --- | --- |
| Object names | 92 of 92 kept exactly | 90 of 92 rewritten to letters, digits and underscores (`Door 7 \| powder room \| handle` → `Door_7___powder_room___handle`) |
| Mesh-data names | 54 of 92 kept; the 38 meshes with a Bevel modifier came back with `.001`-style suffixes from the exporter's evaluated copies | rewritten |
| Material names | kept | rewritten (`Interior_pale_oak`) |
| UV values, parents (22), custom properties (30), bounds (within 1 mm) | all kept | all kept |

The FBX run used PIPE-001's settings with `use_custom_props` turned on. PIPE-001's spec had it off, and S08 should turn it on.

- **Why FBX:** it keeps Blender's names and matches the import path PIPE-001 already verified in UE 5.8.4 (scale, Y flip, Interchange). Per collection keeps each reimport small and lets sessions update one part of the house.
- **Condition:** because Unreal asset names follow mesh-data names (PIPE-001, confirmed in S07b), the S08 export must apply modifiers into meshes that carry the original names. It must not let the exporter's temporary `.001` copies through.
- **Unreal test (S07b, UE 5.8.4, `scripts/unreal/s07b_format_test.py`, record `evidence/v3/unreal-format-test.json`):** the same 92 meshes were imported into scratch levels under `/Game/Tests/S07b`.

  Six Unreal-side edits were made, each on an object whose Blender change is known:
  - a material override on a wall Blender moves 10 cm, and on an unchanged wall;
  - a 50 cm move up on a wall Blender also moves 10 cm, and on an unchanged wall;
  - a material on the mesh asset of the wall whose mesh Blender raises 5 cm, and of the unchanged kitchen island.

  The scene was then reimported from the Blender-edited file:

| | FBX, default scene pipelines | FBX, "Preserve Editor Changed Properties" | USD (USD Importer plugin's stage importer) |
| --- | --- | --- | --- |
| First import | 92 actors, one per object, labelled with the object name (`\|` and spaces become `_`); bounds within 0.005 cm with Blender Y negated; 92 static meshes, 10 material instances named after the Blender materials; slot names = Blender material names; 22 of 22 parents; UVs on all 92 | same | one actor, `root`, with 74 static mesh components named `<prim>_0`; 64 static meshes; 20 material instances (`MI_…` plus `…_TwoSided` copies). Blender reads 92 meshes back from the same file, so the drop to 74 happens in Unreal's importer; the cause is not established |
| Blender mesh raise (+5 cm), on a mesh with an Unreal material | arrived; the material stayed | arrived; the material stayed | the edits could not be made: no per-object actors |
| Blender move (+10 cm), on an actor with an Unreal material override | **not applied**: the default strategy, "Apply No Properties", leaves actor transforms as they were; the override stayed | arrived; the override stayed | as above |
| Blender move (+10 cm), on an actor also moved 50 cm up in Unreal | not applied; the Unreal move stayed | **not applied**: the Unreal move stayed. The editor-changed transform wins over the Blender move | as above |
| Unreal edits on unchanged objects | all kept | all kept | as above |
| After reimport | 92 of 92 asset paths unchanged; 103 level actors before and after; unchanged objects within 0.005 cm | same | the level's actor list held 12 entries for 9 actors, with `root` among the repeated ones; 4 more static meshes and 10 more material instances |

USD loses on actor structure (no per-object actors to stage or edit), names, and the extra assets its reimport creates. Interchange's own USD translator is a separate plugin, InterchangeOpenUSD, which is experimental in 5.8.4 and was not tried. The USD Importer plugin was enabled only for this test, with the owner's approval, and disabled again.
- **Conditions for S08:**
  - Set the scene level pipeline's `ReimportPropertyStrategy` to "Preserve Editor Changed Properties" at the first import. Interchange stores the pipeline with the import, so later reimports reuse it.
  - Under that strategy, an actor whose transform was changed in Unreal kept it through the reimport tested: a Blender move of the same object did not arrive. That was one reimport, with the Unreal move vertical and the Blender move horizontal. Stage by adding Unreal-side actors or materials, not by moving imported actors.
  - Reimport the way the editor does (Reimport on the `SceneImport_<file>` asset). From Python that is `import_scene` with the asset as `reimport_asset`. `InterchangeManager.reimport_asset()` on that asset reimported the meshes but left the level without any imported actors.
  - Static mesh asset names follow FBX mesh names. 38 of the 92 came in with `_001`…`_003` suffixes (`Kitchen_island_001`) from the exporter's evaluated copies.
  - No collision was generated: 0 simple shapes, default trace flag. S08 or S12 must add collision.
  - Interchange put up "Unable to Check Out From Revision Control" dialogs for the level, even with revision control off. Each needs an OK, so an unattended import must avoid or answer them.

## D019 — door leaves without collision (provisional, 2026-11-02, plan S03; for the owner to confirm in S12)

The model's doors are closed: Door 7's leaf fills its opening. For the walkthrough to pass through doorways, `scripts/unreal/apply_mesh_rules.py` gives every mesh named "… door leaf" no collision by default. Walls, jambs and frames keep exact-shape collision.

- **Consequence:** the player walks through every closed door, exterior doors included, and could leave the house through the closed front door.
- **Where it is set:** on the static mesh's default collision, not on the actor. Imported actors use their mesh's default collision (`bUseDefaultCollision`), so a per-actor setting is overridden when the game starts (found in S03).
- **To revisit in S12 (TOUR-001):** model doors open, or keep exterior doors solid, if the owner prefers. That change goes in the rule's word list or in the Blender model.
- **Addendum (S08, 2026-11-02):**
  - The same door's handle meshes also get no collision, or they would stand alone in the opening.
  - Across the house that is 13 door leaves (Door 4, Door 7 and 11 interior doors) and their 13 handles.
  - Doors 1–3 (main entrance, rear four-panel, carport entrance) and the glass closet doors (Closet 8 and Closet 9) have no "door leaf" mesh, so they keep their collision and cannot be walked through.
  - The bedroom 2 closet door and the bedroom 3 and master wardrobe doors do have leaves, so they are among the 11 interior doors without collision.

## D020 — Unreal backup retention (owner request, 2026-11-02)

Backups are needed whenever Unreal content changes (D013), so they pile up. About 78 MB each in 2026-11. The rule for keeping them:

- **Keep:**
  - the **3 newest** archives;
  - every archive marked as a **milestone**: made with `--milestone` at the end of a plan phase, before a bulk change, or before handing the project to another machine.
- **Prune the rest** with `python3 scripts/archive_unreal.py --prune`, run after each new archive:
  - it acts only when the newest archive verifies against its record and every other kept archive is on this Mac;
  - it moves the others to the macOS Trash, so they stay recoverable until the Trash is emptied. It never deletes them outright and never overwrites anything already in the Trash;
  - it reports, and leaves unmarked, an archive whose zip is not on this Mac (offloaded by iCloud or deleted);
  - it marks their entries in `unreal/archives.json` with the date pruned, keeping the history (name, hash, size, note).
- **First milestone:** `ModelVIII-20261103T000702Z.zip`, the end of phase 0 (S00–S03 done).

## D021 — the house's level layout in Unreal (S08, 2026-11-02; within D018)

- **Persistent level:** the house is one persistent level, `/Game/House/Maps/L_House`, made from the default template (sky, sun, fog, and a PlayerStart 1 m inside Door 1). Lighting, staging, cameras and anything else Unreal owns go here.
- **Sub-levels:** one always-loaded sub-level per export group, `L_House_<id>_<name>`, holding only that group's imported actors. Its assets go in `/Game/House/Architecture/<id>_<name>` or `/Game/House/Fixtures/<id>_<name>`.
- **Groups:** `exports/house-v3.1/groups.json` lists the 14 groups:
  - one per numbered collection, 01–09 and 12–15;
  - group 10, the two porch steps from collection `10 Presentation`. Its ground, driveway and walkway are site work for S15, and its cameras and lights belong to Unreal.
- **Why:** a group can be reimported, hidden or checked on its own, and presentation work never edits a level that a reimport writes.
- **Tested:** the plan's fallback, one level with outliner folders, was not needed. Import, rules, check and a group reimport worked with sub-levels (S08); reimports keep Unreal-side overrides only with the route under "Reimport" below (S09).
- **How:** scripts set the group's sub-level current before an import (`import_house.py`), because Interchange places new actors in the current level.
- **Reimport (S09, 2026-11-03):** a reimport opens the group's sub-level on its own, then reopens `L_House` (`import_house.py --reimport`).
  - Interchange finds each previously imported actor by "<world package>.<level>.<actor>", using the import level's world. A streamed sub-level's world is `L_House`'s, but the actors were recorded under their sub-level's package.
  - With `L_House` open, no actor was found, so every actor of a reimported group was replaced. The Blender moves, reshapes, deletes and renames still arrived, but all material overrides set in Unreal were lost, even on a group with no change (S09, rounds 1–2).
  - With the sub-level opened on its own, all four overrides survived, including one on an actor Blender moved (round 3). The layout stays as above; the one-level fallback was not needed.
- **Consequence:** materials are imported per group: 44 material instances for 14 Blender materials. S10 should assign shared master materials, rather than edit those copies.

## D022 — the carport has a glass sectional garage door (owner confirmed, 2026-11-03; answers RFI-006)

- **Answer:** the owner confirmed the carport closes with a garage door of transparent glass panels. Each panel is hinged to the next, so the door rises overhead like a normal sectional garage door. This matches the T-1 marketing rendering and E-1 note A's carport motor junction box. It replaces RFI-006's default of an open carport.
- **Still for the architect (RFI-014):**
  - the door's size and header: A-3 draws a 7'-1" opening under a 1'-0" band, while S-2 draws no beam (RFI-003);
  - the headroom its tracks and opener need;
  - the motor position;
  - the glass type.
- **In the model:** the door is added in plan session S09 through the build scripts, closed, filling the modelled opening between the carport's two front columns: 19'-0" wide by 8'-0" high (5.79 × 2.43 m; RFI-003's default height; A-3's 7'-1" stays an RFI-014 question). It has clear glass in a `proposed` dark bronze frame. Its size is provisional until RFI-014 is answered. Tracks and opener are not modelled.
- **Also confirmed the same day:** the owner keeps D010's three deliverables (cinematic video, in-editor walkthrough, stills) and the 1:1 accuracy work (D011). The walkthrough's collision work (D019, TOUR-001) therefore stays in scope.

## D023 — the look-dev material system (S10, 2026-11-03; owner set the tile sizes; the looks stay `proposed` until S11)

- **Source of truth:** `unreal/lookdev/materials.json` holds every master, instance and value; `scripts/unreal/lookdev_build.py` writes them into Unreal and reads them back. A value changed by hand in the editor is lost at the next build. The rulebook is [LOOKDEV.md](LOOKDEV.md).
- **Masters:** five shared masters, `M_Arch_Opaque`, `M_Arch_Wood`, `M_Arch_Metal`, `M_Arch_Ceramic` and `M_Arch_Glass`. They take `exports/material-map.json`'s names rather than the plan's `M_Metal`/`M_Wood`/`M_Ceramic`. Water is an instance of the glass master (`MI_Water_Still`), not a sixth master.
- **On the house:** one instance per Blender material, put on each imported actor's slot as an override by the re-runnable `scripts/unreal/lookdev_assign.py`.
  - S09 proved actor overrides survive reimports. The 44 imported per-group materials stay untouched for comparison (D021).
  - Material changes on mesh assets are not used. One survived a no-change reimport in S10, but a changing reimport is untested.
  - After every reimport, run `lookdev_assign.py --apply`, then `--check` (UPDATE_RUNBOOK.md).
- **Tile sizes (owner, 2026-11-03):** floor tile 60 × 60 cm with 3 mm joints, facade tile 30 × 60 cm with its long side horizontal. These are `proposed` defaults until RFI-008 and RFI-009 name the products. Tiles are a procedural grid, so a size change is a one-line edit.
- **Nanite rule, both ways:** `apply_mesh_rules.py` turns Nanite off on meshes with a translucent material or a slot named "glass" or "water" (whole words), and back on for every other mesh. Translucent overrides do not change a mesh's own material, so the slot name has to count.
- **Textures:** CC0 only (D014), each approved by the owner and checked (TOOLING_SECURITY.md), at 2K unless a close-up needs 4K. `lookdev_build.py` refuses a file whose SHA-256 is not in the download record. Files are not in Git (D013).
- **Why:** later sessions only choose values in one file, the update loop keeps working, and nothing touches imported geometry.

## D024 — stair corrections from the owner's walkthrough (owner approved, 2026-11-04)

- **Trigger:** on the Unreal walkthroughs the owner saw something standing on the stair landing and an opening at the top of the second flight. The check against A-1 and A-7 confirmed both and found a missing guard (ACCURACY_FINDINGS.md, stair review).
- **Answer:** the owner asked for all three to be fixed before S11:
  - F-24, the closet wall top lowered under the landing;
  - F-25, the missing 3'-2" wall piece added;
  - F-26, a guard wall added between the flights.
- **Interpretation (provisional, RFI-016):**
  - A-7 draws the divider as a solid 4" element with no material, so it is modelled as a plastered wall like the house's block walls.
  - The hall-end guard stays v2's bronze rail, although A-7 may draw it solid too.
  - No handrail is modelled.
- **Route:** the update runbook, as for D022: the build scripts, both rebuild stages, the audits and the export, then a reimport of the changed Unreal groups with the look-dev materials reapplied.
- **Why:** these are drawing corrections, so the model follows the drawings. The guard's look stays open until RFI-016 is answered.

## D025 — a few staging pieces in the S11 reference room (owner approved, 2026-11-05)

- **Trigger:** before S11 started, the owner asked whether to furnish the house before the realism tests.
- **Answer:** the owner chose the middle path: a few `staging` pieces in the living, dining and kitchen during S11. Furnishing the whole house stays in S16.
- **Scope:** about 8–10 free CC0 models: a sofa, coffee table, rug, an armchair or side table, plants, a dining table with chairs, a few worktop items, and island stools if the island has a seating side. Each passes TOOLING_SECURITY.md and gets an ASSET_SOURCES.md row and the owner's approval before download. They live only in Unreal, in a staging sub-level under `/Game/House/Staging`, never in the Blender master. S16 keeps or replaces them.
- **Order:** a new S11 task between the materials and the light, so the exposure is set with the furniture in place. The piece list and style go to the owner first.
- **Unchanged:** the appliances stay Blender placeholders until S16 (PR-09), and S16 still owns the whole-house staging and its approval.
- **Why:** empty rooms read as unreal, and furniture changes the bounce light and exposure. Without it the look approval would be judged on pictures that undersell the finished room.

## D026 — the S11 step 2 Blender detail list (owner approved, 2026-11-06)

- **Trigger:** S11 step 1 compared the living, dining and kitchen with A-5 and A-6 and found three drawing errors (F-27…F-29) and kitchen joinery the model lacked. The owner approved the list of six changes on 2026-11-06 ("Approve the list").
- **Answer, in the Blender build (`scripts/room_detail.py`, called by `build_v3.py`):**
  1. F-27: the island's top keeps the drawn 5'-2" × 3'-4" outline; the cabinet under it is 5'-0" × 2'-0", 1" in from the aisle edge and both ends, leaving a 1'-3" seating overhang on the family-room side. `provisional`: A-5 shows it in its linework without a written dimension.
  2. F-28: the slabs' downward faces (the ceilings, house-wide, carport included) take `Warm white plaster`; no geometry moves. The stair-well edges of the upper slab stay `Concrete` (S12).
  3. F-29: a 3" base in the floor tile, 12 mm proud of the plaster, along the walls of the living, dining and family rooms and the kitchen return. The other rooms A-6 lists follow in S12.
  4. Base cabinets (sink run, right base, tall cabinet, island): doors and drawers with 3 mm reveals, vertical bar handles and horizontal pulls, a 4" toe kick set back 3", laid out from A-5 elevations 1–3. The tall cabinet's microwave and oven zone (N.I.C.) is one plain panel until S16 (PR-09).
  5. Wall cabinets: doors with handles, the two lift-up doors over the sink with long pulls, and the doors of the right-wall cabinets and the cabinet over the refrigerator. The door between the last drawn pair and the corner is not drawn (elevation 1 is cut at the right base) and follows the pairs.
  6. Backsplash: a 4" stone band on the worktop, then 1'-8" of linear tile up to the wall cabinets, flush, so the receptacles on it stay where the engineer sheets put them.
- **Two new Blender materials,** `Kitchen backsplash tile` and `Cabinet hardware`, each with its own `proposed` instance (`MI_Tile_KitchenBacksplash`, `MI_Metal_CabinetHardware`), so S11 step 3 can set their looks in `materials.json` without another Blender change. Their first values are stand-ins: a glazed 30 × 7.5 cm stack-bonded tile and brushed stainless steel; neither product is specified (RFI-009).
- **Unchanged:** every cabinet keeps its v3 bounds, so the K checks still measure the drawn outlines (K-01…K-04 now measure the island's top). The fridge, microwave and oven stay staging (PR-09). Nothing is edited in Unreal: the change arrives by a reimport of groups 01, 02, 03 and 09 (UPDATE_RUNBOOK.md).
- **Why:** the reference room is judged in close views; flat boxes, a concrete ceiling and a full-depth island would undersell it and misstate the drawings.

## D027 — the sink base is open under the bowls (F-30, owner approved, 2026-11-09)

- **Trigger:** S11 step 3's pictures (finding F-30): the sink base rebuilt in D026 is a solid body up to 0.8687 m, while the two sink bowls go down to 0.7772 m, so the body's top shows as an oak floor about 5 cm down in both bowls. The owner approved the fix on 2026-11-09 ("Yes, fix it").
- **Answer, in the Blender build (`scripts/room_detail.py`, called by `build_v3.py`'s D026 joinery step):** the sink base's body is cut away under the bowls: from 1 cm below the bowls' bottom up to the body's top, over the bowls' combined footprint plus 1 cm, as a real sink cabinet is open there. The bowls' bounds are read from the model at build time.
- **Unchanged:** the cabinet's bounds, fronts, handles and toe kick, the stone top and the bowls; nothing is visible from outside the closed cabinet. The change arrives by a reimport of group 09 (UPDATE_RUNBOOK.md).
- **Why:** the reference room's sink is seen close up; a 5 cm bowl with a wooden floor misstates the fixture.

## D028 — the S11 staging list and route (owner approved, 2026-11-09; amends D025)

- **Trigger:** S11 step 4 (plan task 3, D025). Free CC0 furniture is scarce: Poly Haven's sofas, dining sets and stools are classic or antique and would fight the pale oak, white marble and white walls, and it has no rugs; ambientCG and Sketchfab offered nothing suitable. The owner approved "the mix" on 2026-11-09.
- **Answer:** a warm modern style (pale oak, white, black metal, light woven fabric, plants in terracotta) from two routes, every piece labelled `staging`:
  1. **Nine Poly Haven CC0 models** (2K glTF): `modern_arm_chair_01`, `side_table_01`, `coffee_table_round_01`, `potted_plant_01`, `potted_plant_02`, `ceramic_vase_01`, `potted_plant_04`, `wooden_bowl_01`, `wooden_cutting_board`.
  2. **Simple pieces built by script** where no suitable CC0 model exists: a 3-seat sofa, an oak dining table with four chairs, two counter stools at the island's seating side, and a rug. They are made in Blender by their own script into their own export, never in the house master, and use two Poly Haven CC0 fabric textures (`cotton_jersey` for the sofa, `hessian_380` for the jute rug) plus the house's oak and dark-metal instances.
- **Unchanged from D025:** each download passes TOOLING_SECURITY.md and gets an ASSET_SOURCES.md row; everything lives in Unreal in a staging sub-level under `/Game/House/Staging`; S16 keeps or replaces it.
- **Why:** the reference room's look approval needs furniture that belongs in this house; mismatched antiques would undersell it as much as empty rooms.

## D029 — the site's location for the sun, and the assumed orientation (owner supplied, 2026-11-09; partly answers SITE-001)

- **Trigger:** S11 step 5's lighting plan used Santa Isabel town's coordinates as an illustrative site. The owner approved the plan and gave the exact neighbourhood as a map link: "For the location this is the exact neighborhood."
- **Answer:** the sun is worked out for **Urbanización Hacienda Isabel, Santa Isabel, Puerto Rico, 18.034° N, 66.368° W** (`unreal/lighting/lighting.json` → `site`). That is the map pin rounded to 0.001° (about 100 m); the rounding moves the sun by under 0.01°.
- **Orientation, assumed:** in the satellite view (2026-11-09) the subdivision's streets run east–west, turned about 6° clockwise (±2°), and its houses face the streets. The lighting assumes a house on the north side of its street: the front faces 186° (south), the rear 6°, and the living and dining side windows 276° (west). A house across the street faces the other way, which is a one-value change (`plan_y_bearing_deg` 186). This stays an assumption until the owner names the lot.
- **Unchanged:** the illustrative ground, neighbours and planting (D012, D017; S15). SITE-001 stays open for the lot, its orientation, boundaries and terrain. The side windows are drawn only as corner-lot options (RFI-005). On an interior lot a neighbour would shade them, which the scene does not model yet.
- **Why:** at 18° N the sun's height and direction follow from the place, the date and the time. The real neighbourhood makes the daylight honest, apart from the lot's unknown orientation.

## D030 — the S11 reference area's light and exposure (owner approved, 2026-11-09; plan S11 task 4)

- **Trigger:** S11 step 5. The owner approved the lighting plan with the site changed to the neighbourhood (D029), chose the exposure from two brackets ("EV 11 (natural)"), walked through the lit area in Play, and approved it ("Approve the look").
- **Answer, `proposed` until the look decision (LOOK-001):**
  1. **Sun:** an atmosphere-sun directional light at 128,000 lux outside the atmosphere. It is set for 15 February 2026 at 3:30 pm AST: azimuth 237°, 38° up, from the south-west, through the side and front windows.
  2. **Sky:** a real-time-capture sky light (intensity 1) of the template's sky atmosphere and clouds, with its lower half from the sky's own ground. The template's sun, sky light and height fog are switched off, not deleted.
  3. **Exposure:** manual, **EV100 11**, from one unbound post-process volume. The first estimate, EV 8.5, was about 2.5 stops too bright for these white, well-glazed rooms.
  4. **Fixtures:** the six E-1 ceiling outlets of the living, dining, family room and kitchen. They are assumed 12-inch LED flush mounts: 1,100 lm each (the kitchen 1,600 lm), 3000 K, rect lights with glowing faces (RFI-007). The everyday look `day` has them off; `day-lights-on` has them on.
- **Route:** `unreal/lighting/lighting.json` → `scripts/unreal/lighting_place.py` → sub-level `L_House_Lighting` ([LIGHTING.md](LIGHTING.md)). Nothing in the house's imported groups changes (house check 19/19).
- **Why:** physically based units and a fixed exposure give a believable daylight interior that stays consistent across views. The deliverables of step 6 render from it.

## D031 — the S11 stills and clip, and what comes before more video (owner approved, 2026-11-11; plan S11 task 5)

- **Trigger:** S11 step 6. The owner approved the render plan on 2026-11-10 ("Approve the plan"), reviewed a draft, chose "Lets keep the current clip for now. I want to make the house better before we take the time to do video walk throughs of the home", asked for the final render ("Yes, final render") and approved it ("Approve").
- **Answer:**
  1. **Route:** Movie Render Queue, switched on per editor session with `-EnablePlugins=MovieRenderPipeline` (the .uproject is unchanged); cine cameras and level sequences in their own always-loaded sub-level `L_House_Cinematics` and `/Game/House/Cinematics/S11`, placed and checked by `scripts/unreal/render_s11.py` from `unreal/cinematics/s11_renders.json`; 8-bit PNG frames; the MP4 made with macOS AVFoundation (`scripts/encode_clip.swift`), which decodes every frame back. Unreal cannot write MP4 on a Mac, and FFmpeg is not installed (TOOLING_SECURITY.md).
  2. **The approved deliverables,** from the `day` look (D030), 1920 × 1080: a wide still (20 mm, from the family room's back corner), a close still of the wooden bowl on the marble (50 mm f/8, focused at 1.19 m) and a 12 s clip at 24 fps (24 mm, 2.30 m with an 85° turn, eased). Stills average 64 passes, the clip 16 per frame.
  3. **Order of work:** improve the house (furniture first, starting with the empty family room) before more walkthrough video. The clip's path is kept for now; a better 14 s path is recorded in the [session](sessions/2026-11-10-claude-s11-renders.md).
- **Unchanged:** the house's imported groups (house check 19/19 with `--allow "Staging" "Lighting" "Render"`). The look stays `proposed` until step 7 closes LOOK-001; the final marketing film is still TOUR-002 (S19).
- **Why:** the stills and clip record the reference area at the quality this Mac can reach today, and the owner's reference pictures show that furniture, lighting, finishes and the outside view, not more render time, are what is missing.

## D032 — the S11 family room: a lounge and a bar shelf (owner approved, 2026-11-11; STAGE-001, by the D028 route)

- **Trigger:** after step 6 the owner asked for furniture in the empty room next to the kitchen ("Can we add like a bar section there? or some tables that would fit nice?"). Three layouts were drawn to scale; the owner chose B ("B: lounge + bar"), approved its furniture list ("Approve the list"), and approved the room in Unreal ("Approve the room").
- **Answer:**
  1. **Layout B** ([plan](../evidence/unreal/2026-11-11-s11-family-room/family-room-b-plan.png)): a lounge facing the TV/data outlet that E-1 draws on the right wall: a 2.44 m TV console with a 65" TV on it, the living room's 2.10 m sofa with its back to the dining room, a coffee table and a jute rug; a bar shelf (oak drawers, black metal frame, counter 1.13 m) on the rear wall between the windows, with wine bottles on its top shelf, a bowl and a cutting board; a succulent and a vase. Walkways 1.02 m from the island, 1.24 m from the dining chairs and 1.12 m to the bar.
  2. **Sources:** five Poly Haven CC0 models (TV console, coffee table, bar shelf, wine bottles, vase; ASSET_SOURCES.md); the TV built by script (`staging_pieces.tv`, screen `MI_Staging_Screen`), since no free modern TV exists; the sofa, rug, succulent, bowl and cutting board reuse models already in Unreal. No floor plant: there is no corner for one without narrowing a walkway.
  3. **Route:** as D028: `unreal/staging/staging.json` → `scripts/unreal/staging_place.py` → sub-level `L_House_Staging`; every piece `staging`. The staging import pipeline now forces static meshes and skips animations (the TV console's file animates its doors).
- **Unchanged:** the house's imported groups (house check 19/19, 644 meshes). The wide still of D031 was rendered before the room was furnished; its camera, in this room's back corner, keeps 0.58 m from the bar shelf. Re-rendering it is the owner's choice. S16 keeps or replaces the staging.
- **Why:** the owner found the room empty; a lounge facing the drawn TV outlet gives it a clear use, and the bar shelf answers the request for a bar in the oak and black metal already in the house.

## D033 — the half bath's door 7 moves to the right wall (owner approved, 2026-11-11; F-31)

- **Trigger:** at the start of S11 step 7 the owner reported: "the bottom bathroom door/wall doesn't look right. There is an opening where maybe the door should be? or part of the wall is missing." A-1 and A-5 were compared with the model and a three-panel figure sent; the owner chose "Yes, fix it first" (before the step 7 checklist).
- **Answer (F-31):** door 7 stands in the half bath's right wall, in the 2'-3" opening after 2'-3" of wall, hinged at the rear and opening into the bath; the rear wall, facing the living room, is solid across. The living room's tile base follows the new wall. Made in `scripts/build_v3.py` (`fix_powder_door`) and `scripts/room_detail.py`; both masters rebuilt; groups 01 and 06 exported and reimported in Unreal (house check 19/19); the owner approved the door in Unreal ("Approve the door"). Room-audit checks GF-44…GF-48 now test which wall holds the door and its hinge side.
- **Unchanged:** the bath's size, fixtures and window; the master WC's copy of door 7 (F-06); every other object. The passage beside the bath (A-1's 3'-2") and its tile base wait for S12 with the other rooms (F-29).
- **Why:** the drawing is the source for the house's geometry; the door in the wrong wall made the bath open to the hall and closed to nothing, which a buyer would read as an error.


## D034 — the S11 reference area's look is approved: LOOK-001 (owner approved, 2026-11-11; plan S11 task 6)

- **Trigger:** S11 step 7. Fresh editor pictures of the living, dining, kitchen and family room (11 views in Lit, 9 also in World Normal; the half bath's door from both sides) and the approved clip went through the phase 3 review checklist. The results, a sheet of every view and close-ups of what still looks unreal were sent to the owner, who answered "Approve the look".
- **Answer:**
  1. **The approved look,** the template for the rest of the house (S12–S16): white matte plaster walls and ceilings, a 60 × 60 cm light limestone-look ceramic floor with 3 mm joints and a 3" tile base, honed white marble-look worktops and backsplash band, a glazed 30 × 7.5 cm linear backsplash, satin pale oak joinery, dark bronze aluminium frames, clear glass, a polished chrome faucet with satin stainless sinks and burners, and brushed stainless handles; daylight from the sun and sky at a fixed EV100 11 with the E-1 ceiling lights (D030); staging by the D028 route (D025, D032); renders by D031's route.
  2. **Status:** the 10 instances judged in the area are `approved` in `materials.json` (`MI_Plaster_WarmWhite`, `MI_FloorTile_Ceramic`, `MI_Worktop_Stone`, `MI_Tile_KitchenBacksplash`, `MI_Wood_PaleOak`, `MI_Aluminium_DarkBronze`, `MI_Glass_Clear`, `MI_Metal_Chrome`, `MI_Metal_Chrome_Kitchen`, `MI_Metal_CabinetHardware`), and so is the light (`lighting.json`). The other 8 stay `proposed` until a room that shows them is approved: concrete, facade tile, roof, ground, appliance metal, brushed chrome, porcelain and water. Furniture stays `staging`.
  3. **What approval does not mean:** products and tile sizes stay open (FIN-001, RFI-008, RFI-009); the site, the orientation and the fixtures stay assumptions (D029, RFI-007).
- **Follow-ups the checklist noted, not blocking:** the ceiling plaster reads grainy up close; worktop and table edges are square (no rounding, DETAIL-001); the refrigerator and cooktop are plain placeholders (S16, D017); reflections in the rear glass doors are coarse and stepped up close, and contact shadows under small furniture are faint (software Lumen, S14); the outside is a placeholder ground (S15). House-wide, outside this decision: seven doors do not match A-1, and 15 of the 16 doors have a 5 cm open slit above the frame (F-32…F-39).
- **Unchanged:** nothing in Unreal or in the imported groups (pictures only; the project matched backup `ModelVIII-20261112T011107Z.zip` afterwards).
- **Why:** the owner judged the area at the quality this Mac reaches (D008); fixing the look now lets every later room reuse it instead of being judged from scratch.

## D035 — the seven doors move to where A-1 draws them, and every door's frame reaches the ceiling (owner: "Fix the doors now", 2026-11-12; DOOR-001, F-32…F-39)

- **Trigger:** S11 step 7's door check (F-32…F-39) was sent to the owner with the look decision; the owner answered "Fix the doors now".
- **Answer:**
  1. **Bedroom 3 (F-32, F-33):** its door and its walk-in closet's door stand in the two rear walls at the hall end, each in a 2'-8" opening x 2.591–3.404 m, hinged by the hall wall: bedroom 3's door opens into the bedroom, the closet's into the closet. The hall wall is solid from the master bedroom's wall to bedroom 3's rear wall; the closet's rear wall stops at x 2.591 m (A-1's 4'-4"); its three shelves stop 8 cm short of the opening, as they stopped short of v2's wall end.
  2. **Master bedroom (F-34):** its door 4" to the right, x 3.658–4.470 m between a 4" wall each side, hinged by the walk-in closet's wall.
  3. **Four doors rehung (F-35…F-38):** door 3 from its right jamb, the master bath's and the laundry's from their rear jambs, bedroom 2's closet door from its right jamb. Only the handles move: frames and leaves are symmetric boxes.
  4. **The gap over the doors (F-39):** A-6's doors schedule gives every door an 8'-0" rough opening, up to the slab; the doors are 7'-10" (door 4: 8'-0"). The 15 frame heads that stopped at the door now reach the slab's underside, so the 2" reads as the frame's head, as A-6 has it, not as wall.
  5. Made in `scripts/build_v3.py` (`fix_bedroom_3_doors`, `fix_master_bedroom_door`, `fix_door_hands`, `fix_door_heads`); both masters rebuilt; groups 04, 06, 07, 09 and 14 exported. Room-audit checks GF-49…GF-54 and UF-60…UF-89 now test which wall holds each moved door, its opening, its hinge end and every door's head.
- **Consequence:** E-1's 3-way hall switch E1-095 now stands at its drawn place on the hall wall (y 10.01 m): v2's wall ended 0.7 m short, so the placement had slid it to the wall's end.
- **Unchanged:** every door's size and leaf; the swing side is not modelled (the leaves are closed); the other nine doors.
- **Noted, not changed:** A-1 draws a dashed outline in bedroom 3's walk-in closet that keeps the door's swing clear and leaves strips along the closet's left and front walls, where the shelves probably belong; v2's shelves are along the rear wall. Left for S12, when the upstairs rooms are dressed.
- **Why:** the drawing is the source for the house's geometry; doors in the wrong wall or hung from the wrong side, and a slit of light over every door, would read as errors to a buyer.

## D036 — the master walk-in closet's door moves 3" back and the laundry door's opening widens to 3'-0" (owner: "Fix both now", 2026-11-12; DOOR-001, F-40, F-41)

- **Trigger:** with DOOR-001 reimported in Unreal and waiting for approval, the owner asked: "Are all the doors in the exact locations that are written in the shopdrawings?" Every hinged door's swing arc on A-1 was measured against the model: 10 of 14 sit in their drawn openings to within 2 mm; the master WC door follows A-5's written chain (F-06) and door 1 is RFI-001; two did not match (F-40, F-41). Offered fixing both now or approving and fixing later, the owner answered "Fix both now".
- **Answer:**
  1. **Master walk-in closet (F-40):** its door stands in the partition's rear line, 3" behind the master bedroom's door, as A-1 draws it; F-14 had moved only the wall.
  2. **Laundry (F-41):** the opening is the 3'-0" written on A-1 and on A-5's laundry blow-up plan, hinged at the rear as F-37 left it; the corridor wall ends 4" sooner and the leaf is 2'-9.8" (door 5's 2'-10" less the frame's fit).
  3. Made in `scripts/build_v3.py` (`fix_master_wardrobe_door`, `fix_laundry_door`); both masters rebuilt; group 07 exported. Room-audit checks UF-90…UF-92.
- **RFI-011 (open):** its working assumption changes from "ten type-6 doors as drawn on A-1, door 5 not modelled" to "the laundry door as A-1 draws and dimensions it: a 3'-0" opening, which fits door 5". A-1 still tags it 6; the architect's answer decides the door type.
- **Unchanged:** every other door; the laundry's hinge end; no switch or outlet moved.
- **Why:** the owner wants the doors exactly where the drawings put them; A-1's written 3'-0" and its drawn lines are the source.
- **Approved:** after group 07's reimport (house check 19/19) and nine lit pictures, the owner approved all the doors, D035's and these: "Approve the doors" (2026-11-12). Backup `ModelVIII-20261112T191905Z.zip`.

## D037 — the S12 step 2 interior detail list (owner: "Approve the list", 2026-11-12; F-29 continued, F-42…F-48)

- **Trigger:** S12 step 1's read-only survey ([session](sessions/2026-11-12-claude-s12-survey.md)) proposed one Blender rebuild with eleven rows, five of them with a choice and a recommendation. The owner answered "Approve the list", which takes the recommended option in each.
- **Answer, in the Blender build (`scripts/interior_detail.py`, called by `build_v3.py`'s `fix_interiors`):**
  1. **Tile base (F-29 continued):** a 3" base in the floor tile, 12 mm proud, in the half bath, the passage inside door 3, the upstairs hall, the four bedrooms, the three walk-in closets, closet 19, the linen closet, the laundry and both bathrooms where not tiled; a stepped base on the stair and its landing. None in the storage closet (A-6).
  2. **Showers (F-42):** each glass is a 2'-6" fixed panel where A-1 and A-5 draw it, the entry open.
  3. **Wall tile:** a 10 mm tile skin, a new Blender material `Bathroom wall tile`, on the showers' walls to the ceiling (A-6: to 8'-0") and, as A-5 elevations 5 and 9 draw (the owner's choice, recommended), on the wall behind the WC and the bidet; cut around windows E and F.
  4. **Shower fittings:** a generic head on an arm 2'-0" below the ceiling, a valve plate and a linear drain in each shower (A-5; no product, FIN-001).
  5. **Vanities:** the shared and master vanities wall-hung with drawer fronts and pulls (A-5 elevations 5, 9); the half bath gets the 2'-3 1/2" wall-hung vanity of elevation 12, its basin raised onto it (F-44).
  6. **Laundry (F-45):** the sink as A-5 draws it, a 1'-7 1/4" × 1'-9 5/8" tub on four legs, rim 2'-10"; its stone rim goes; brackets under the wire shelf.
  7. **Closets (F-48):** v2's twelve floating oak shelves go; a wire shelf at 6'-0" with a hanger rod (A-6 details 3–6) along A-1's dashed outlines, fixed to the walls, in the three walk-in closets and closet 19; four linen shelves (heights provisional). No low shoe shelf (not drawn; recommended).
  8. **Passage (F-46):** the storage closet's left wall reaches the ceiling in front of the stair and tread 14 under it.
  9. **Floors (F-47):** the storage closet's and the carport's floors become their own pieces in a new Blender material `Polished concrete floor` (A-6); the carport's is split now, ready for S13 (recommended). The tile floor keeps its name.
  10. **Master WC (F-43):** the undrawn 4" wall and S06a's jamb return go; door 7 moves 4" to the partition after a 3'-1" WC wall (5'-4" less A-6's 2'-3" opening); the switch E1-102 moves with the wall it stood on to the partition. RFI-017 stays open for the architect.
  11. **Stair:** plaster on the second flight's undersides and on the upper slab's four stair-well edges; the steps stay square, as A-7 draws them (no nosing; recommended); RFI-002 and RFI-016 stay open.
- **New material, white wire shelving:** `Wire shelving` for the closets' shelves and rods and the laundry's shelf and brackets. Each new Blender material has its own `proposed` Unreal instance (`MI_Tile_BathWall`, `MI_Concrete_Polished`, `MI_Metal_WireShelving`); step 3 sets their looks.
- **Checks:** the survey's proposed checks move into `room-expectations.json`, with B-03 and UF-56 changed to what elevation 12 and the drawn WC wall now measure.
- **Unchanged:** every other object; the doors' sizes and the other fifteen doors; the toilets' facings; the rooms' sizes. Groups 01, 02, 06, 07, 08 and 09 are reimported by the update runbook.
- **Why:** the owner approved the survey's list; the drawings are the source for the house's geometry and finishes.

## D038 — the front facade's frame stops at the master bath (owner: "Yes, fix it first", 2026-11-13; F-49)

- **Trigger:** S12 step 2's code review found that v2's `White frame lower fascia` and `White frame left return` (roof group 03) run through the master bath, behind its front wall, which projects 1'-0" beyond the bedroom's (A-1, UF-31): a 1'-1" ledge, 10" deep, across the shower's floor along its front wall and a 4" × 10" column in its corner (F-49). Asked whether to fix it before the Unreal update, the owner answered "Yes, fix it first".
- **Answer, in the Blender build (`fix_bath_facade_frame`, `interior_detail.py`):** of the fascia's five boxes, the three on the bedroom's facade stay; the ledge in the bath (x 1.4224–3.1496 m) and a zero-width box at x 1.27 m go; the left return is removed. Room-audit check UF-99. Group 03 joins the reimport.
- **Unchanged:** the frame on the bedroom's facade, the upper fascia (above the roof slab), anything visible from outside. The frame's facade design stays S13's.
- **Why:** the shower must be usable as drawn; the pieces were v2 modelling errors hidden behind the bath's front wall.
- **Approved in Unreal (D037 and D038):** after the reimport of groups 01, 02, 03, 06, 07, 08, 09, 13 and 14 (house check 19/19, 666 meshes, look-dev on 676/677 slots) and twenty lit pictures, the owner approved the changes: "Approve the changes" (2026-11-13). The three new instances stay `proposed` until step 3 sets their looks.

## D039 — the S12 interior looks (owner, one decision at a time, 2026-11-13)

- **Trigger:** S12 step 3. The looks proposed in the S12 survey ("Proposed step 3") were put to the owner in ten plain-language decisions before any change ([session](sessions/2026-11-13-claude-s12-looks.md)).
- **Answers:** (1) the bathroom wall tile keeps the stack bond, 60 × 40 cm, set out from the shower floors ("Keep stacked"; A-5 draws a running bond, which the master cannot draw); (2) a 5 × 5 cm mosaic on the two shower floors; (3) the storage closet's polished concrete kept and judged on its still; (4) plain white shelves, no painted wire; (5) a silvered-mirror variant on the shared bath's mirror first, a reflection capture only if its still is still black; (6) porcelain and still water kept and judged on the stills; (7) one piece per stair tread and riser; (8) closet doors 8 and 9 stay clear glass (RFI-018 open); (9) a smoother plaster bump on the ceilings only; (10) the 18 E-1 fixtures of the S12 rooms: 13 ceiling lights (1,100 lm, 800 lm in the two walk-in closets and the storage closet) and 5 wall sconces (450 lm, modelled as a small down-light), 3000 K, off in `day`, on in `day-lights-on` ("Approve the lights").
- **How:** data only, no Blender rebuild and no new Unreal script: four room variants with `object_overrides` and two changed instances in `unreal/lookdev/materials.json`; a `wall_sconce_led` fixture type and 18 rows in `unreal/lighting/lighting.json`; one look-dev sample-wall row in `views.json`; `test_lighting.py` now expects every interior fixture lit (the porch, carport and front-wall lights wait for S13).
- **Step 4 (2026-11-16):** (11) on the first stills the shared bath's mirror still rendered black at a grazing angle: "Accept it for now" (software Lumen, D008; no reflection capture); (12) the shower mosaic did not show: building each room variant straight from its master was tried ("Build direct") and undone, as it changed nothing; (13) with `r.Nanite 0` the mosaic and the chrome drains appeared: Nanite drew the group 02 upper floor finish (a 16 m × 8 mm tile sheet) over the 2 cm shower floors, so that sheet now draws with its fallback mesh, as S11 did for the ground floor ("Yes, same fix"; `lookdev_assign.py`'s `FLOOR_FALLBACKS`). On 36 day and 36 lights-on stills the review checklist passed, with notes (LOOKDEV.md), and the house check passed 19/19.
- **Approval (2026-11-16):** "Approve, concrete later". `approved`: `MI_Tile_BathWall`, `MI_Porcelain_White`, `MI_Water_Still`, `MI_Metal_BrushedChrome`, `MI_Metal_WireShelving` and the four room variants, and the 18 S12 lights. `MI_Concrete_Polished` stays `proposed`: on its still it read as a formed concrete wall laid flat, not a polished floor; S13 sets it with the carport.
- **Status:** approved as above. Fixture types stay assumptions (RFI-007); tile sizes and products stay open (RFI-009); RFI-018 (closet doors) stays open. Backup `ModelVIII-20261116T204744Z.zip`.

## D040 — the S13 step 2 exterior detail list (owner: "Approve the list", 2026-11-17; F-50…F-59)

- **Trigger:** S13 step 1's read-only survey ([session](sessions/2026-11-17-claude-s13-survey.md)) proposed one Blender rebuild: F-50, F-51, F-52, F-53, F-54, F-55 and F-57, with F-56 (the roof's falls) only if the owner wanted it. The owner answered "Approve the list" and did not ask for the falls.
- **Answer, in the Blender build (`scripts/exterior_detail.py`, called by `build_v3.py`'s `fix_exteriors`):**
  1. **Front frame (F-50):** the frame's top band is one box from the front plane (the slabs' edges) back to the 19'-6" volume's face, 16'-11"–18'-0" on the roof slab (16'-6"–18'-0" with the slab's edge below it), x 1.270–4.978 m; the two parapet pieces it replaces are trimmed. A-3's 1'-8" left member stands on the carport fascia and the slab, from the front plane to the bath's front wall. The bottom band and the 19'-6" volume stay as they are (RFI-003).
  2. **Exposed concrete (F-51):** the model's 6" right wall already ran to y 0 at the front, so its stretch in front of the volume, 1'-0" deep from 9'-6" up, became its own piece, `Exposed concrete panel | right front`, concrete on its outer face only. Nothing stands proud of the facade (the survey's 4" fin would have lain inside that wall).
  3. **Slab edges (F-52):** every vertical face of the ground, upper and roof slabs takes the plaster.
  4. **Windows and glass doors (F-53, F-54):** A-6 detail 1's written sightlines (head 3 13/16", sill and jambs 3 5/8", 5 5/16" where sashes or a sash and a fixed light meet), 3 3/4" deep, 1" in from the outer face, 1/4" glass; window A's mullion only between its two upper sashes (A-6: one fixed light below); window D's two equal sashes with a 2 1/2" meeting rail (detail 2, scaled); windows A and B, whose drawn heads are 1" and 2" above the roof slab's underside (EL-10, DRAW-003), keep those tops hidden in the slab and show their head and drip below it; a sloped exterior sill (1/2" over the 1" reveal) and a 1/2" head drip on every window; doors 1–3 take the frame, their handles stay beside their stiles. RFI-019 stays open.
  5. **Door 1 (F-55):** a 1 1/4" pull bar 3'-0" long, 2'-6"–5'-6" above the floor, as A-3 and A-6 both draw it (their vectors; the survey's scaled 3'-9" was wrong).
  6. **Drains (F-57, F-58):** a 3" leader outlet 2" above each of the 8 splash blocks; A2-003 and A2-008, which floated at the floor's level, sit on the ground and the walkway (A2-008 also 3 cm out of the carport's pier).
  7. **Overlaps (F-59, found in the step 2 pictures):** the tiled volume no longer runs through the right wall, the roof slab's edge, the parapet or the master bedroom's front wall, and its right return no longer through the parapet; the floor finishes' outer edges sit 1 mm inside the walls' faces. Nothing moves; the flicker of two surfaces in one place goes, and the 6 5/8" strip on the right side where tile and plaster lay together below the parapet shows the wall's plaster.
- **Not done:** the roof's falls (F-56): the roof stays flat, labelled simplified.
- **Checks:** the survey's ten checks move into `room-expectations.json` (EX-04, EX-05 and EX-10 measure the pieces as built) with seven more (EX-11…EX-17); `test_exterior_detail.py` (18 tests) runs in CI.
- **Unchanged:** every opening's size and position, the doors' sizes, the rooms, the levels, the garage door, the toilets' facings. No object is removed or renamed; 39 objects are added. Groups 01, 02, 03, 04, 05 and 13 are reimported by the update runbook.
- **Why:** the owner approved the survey's list; the drawings are the source for the house's geometry; F-58 and F-59 are model errors with no design choice in them.
- **Approved in Unreal:** after the reimport of groups 01, 02, 03, 04, 05 and 13 (house check 19/19, 705 meshes, look-dev 717/718 slots, floor fallback 2/2) and eleven exterior pictures, the owner answered "Approve the changes" (2026-11-17). Backup `ModelVIII-20261117T182036Z.zip`.

## D041 — the S13 exterior looks and lights (owner, one decision at a time, 2026-11-17)

- **Trigger:** S13 step 3. Six looks put to the owner one at a time in plain language, with a recommendation; the developer's T-1 rendering (light grey textured walls, a white frame, a garage door of dark tinted glass in a black frame) was the reference.
- **Answers:**
  1. **Polished concrete** (the carport and the storage closet, `MI_Concrete_Polished`): "Download a texture" (not the recommended no-download grey). From four ambientCG candidates shown as previews the owner picked **Concrete 034** (smooth trowelled, soft mottling, 110 × 55 cm, CC0). Downloaded, checked and registered under TOOLING_SECURITY.md (`evidence/lookdev/2026-11-17-s13-texture-downloads.json`, ASSET_SOURCES.md); a light warm grey (0.42 linear) with a polished sheen (roughness 0.28).
  2. **Exposed concrete** (the right front panel, F-51; also the splash blocks, the driveway's indicative extension and the water meter's box): **smoother and lighter** (not the recommended formed look): Concrete 034, matte, 0.45 linear.
  3. **Facade tile** (RFI-008, still open): **60 × 120 cm light-grey stone-look tile**, long side horizontal, 2 mm joints (recommended), provisional.
  4. **Roof coating:** **white reflective elastomeric** (recommended).
  5. **Garage door:** **dark tinted glass in a black frame** (recommended), two room variants on the door alone; the windows keep clear glass and bronze.
  6. **Exterior lights** (E1-024, E1-034…E1-037): **the same assumed fixtures as inside** (recommended): four 12-inch LED ceiling lights at 1,100 lm and the pier's LED wall light at 450 lm, 3000 K, off in `day`, on in `day-lights-on` (RFI-007).
- **One script change:** Concrete 034 is a 2:1 photo, so the opaque masters gain `TextureAspect` (V repeat over U repeat, default 1: every other material is unchanged), filled from the texture set's `aspect`.
- **After the first pictures (2026-11-18):** the carport floor showed the 1.1 m photo repeating faintly, and the garage door's tinted glass came out lighter than T-1 (the carport shows clearly through it). Offered refining both, the owner answered **"Keep as they are"**; both are recorded as known limits in LOOKDEV.md.
- **Status:** the changed and new instances stay `proposed` until the owner approves them on the step 4 stills.
- **Why:** the owner's choices; the drawings leave these finishes to the developer or unspecified, and T-1 is the developer's own look.

## D042 — the slabs draw without Nanite, and the exterior is approved (owner: "Approve the looks", 2026-11-18)

- **Trigger:** S13 step 4. A thin dark line ran along the side and rear walls at the upper floor's level. Close-ups showed a slit about 2 cm tall at the top of the upper slab's edge; the model has no gap there, and with `r.Nanite 0` the slit was gone on every wall.
- **Answer:** the ground, upper and roof slabs join the two thin floor sheets in `lookdev_assign.py`'s `FLOOR_FALLBACKS`: their components draw the fallback mesh (`disallow_nanite`), and every other mesh keeps Nanite. `--check` now reports `floor fallback 5/5`. Same-camera comparisons show the ceilings unchanged. No geometry changed.
- **Approved:** on six exterior stills, the five outdoor lights switched on and the review checklist, the owner answered "Approve the looks": `MI_Concrete_Polished`, `MI_Concrete_Exposed`, `MI_FacadeTile_Proposed`, `MI_Roof_Waterproofing`, `MI_Glass_Tinted_GarageDoor`, `MI_Aluminium_Black_GarageDoor` and the five outdoor lights are `approved`. Approval is of the look, not of a product: RFI-007, RFI-008, RFI-014 and RFI-003 stay open.
- **Accepted limits (D041):** the carport floor's faint 1.1 m repeat and garage glass lighter than T-1.
- **Why:** the slit was a rendering fault on geometry that is correct, so the fix belongs in Unreal's settings, not in the model. S13's exit criterion is an exterior with no unlabelled provisional elements.

## D043 — the S14 lighting list (owner: "Approve the list", 2026-11-24; F-60)

- **Trigger:** S14 step 1, the lighting survey ([session](sessions/2026-11-24-claude-s14-survey.md)), proposed an eight-item list for step 2.
- **Answer:** the owner approved it as proposed:
  1. **F-60:** closets 8 and 9's frame heads reach the roof slab's underside, as F-39 did for the doors (`fix_door_heads`), with UF-100 and UF-101 in the room audit; group 07 reimported.
  2. **Three new looks** in `lighting.json` on the same date (15 February): `morning` (9:00 am, lights off), `golden-hour` (5:30 pm, lights on) and `twilight` (6:45 pm, every light on) (LOOK-002); each exposure picked by the owner from a bracket.
  3. **An inside and an outside exposure** for each look (day: EV 11 inside, EV 14 outside), with a short blend at the openings.
  4. **White balance and tone curve** stay Unreal's defaults (6500 K, the filmic curve), written down in LIGHTING.md; the doubled `ExtendDefaultLuminanceRange` line in DefaultEngine.ini goes.
  5. **A light-leak pass** in pictures, any leak fixed in Blender.
  6. **Speed and memory** with all 29 lights on; Lumen settings change only with before/after numbers.
  7. **Source rows** in LIGHTING.md for every light, the sun and the sky; stills labelled "orientation assumed".
  8. **Stills per key time** for the owner's lighting review (plan S14's gate).
- **Why:** plan S14's tasks; the drawings (A-6) set the closet fronts' height; the times of day follow listing-photo practice (LIGHTING.md, LOOK-002). The orientation and the fixture types stay assumptions (D029, RFI-007).

## D044 — the S14 lighting approved: the exposures, the 8 m reach and the review (owner, 2026-11-24 to 26)

- **Trigger:** S14 step 3 ([session](sessions/2026-11-26-claude-s14-step3.md)): brackets of the three new looks, a light-leak pass, speed with every light on, and the stills for plan S14's lighting review.
- **Answers:**
  1. **Step 2's pictures** ("Approve the changes", 2026-11-24): the closet fix (F-60) and the outside exposure.
  2. **Exposures**, each from a one-stop bracket (twilight two stops), inside / outside EV100: `morning` B, 11 / 14 as estimated; `golden-hour` B inside and C outside, 10 / 13.5 (one stop darker outside, so the warm walls do not wash out); `twilight` B both ways, 5 / 6 (one stop brighter than the estimates).
  3. **The ceiling lights' reach** 15 m → 8 m ("Try the shorter reach", then "Keep the 8 m reach", 2026-11-26): about 30 % faster with every light on (13.9–28.7 fps against 10.5–22.1), every S14 view within 3 % of its brightness.
  4. **The lighting** ("Approve the lighting", 2026-11-26) on the review sheets: every S14 view at the four times of day.
- **Why:** plan S14's gate; D043's list. A one-stop step is about what a photographer would change; the reach's falloff window changes the light by under 5 % within 3 m of a fixture. Lumen and shadow settings are unchanged; with every light on, the interiors stay slower than with none (PERF-001).

## D045 — the S15 site from the owner's lot on public maps (owner: "Yes, approve the list", 2026-11-27)

- **Trigger:** S15 step 1, the site survey ([session](sessions/2026-11-27-claude-s15-survey.md)), from the owner's map pin; S15 step 2 ([session](sessions/2026-11-27-claude-s15-step2.md)).
- **Answers:**
  1. **The facing:** the carport opens onto the new street to the north (the owner, answering "Does your carport open onto the new street to the north?"). `plan_y_bearing_deg` 6 → 188: the front faces about 8° (north), the rear 188°, the carport side (+X) 278° (west), the porch, living and dining side (−X) 98° (east). D029's assumption (front to the south) ends; the looks keep their dates and times (15 February), so the front has no direct sun in them.
  2. **The step 2 list,** as proposed in the survey record: the site's basis, the facing, the ground, standard paving, block walls, CC0 surface textures asked for one by one, and pictures before step 3.
- **What it means:**
  - **Basis:** the ground is the USGS 3DEP 1 m lidar of 2023–25 around the pin (public domain), graded where the new street and its lots go; the existing neighbours come from OpenStreetMap and the lidar. Everything is labelled "from public maps, not surveyed". The street, the neighbours' lots, the walls and the lot sizes are `proposed`. This replaces D012/D017's "illustrative" for the ground, the street and the existing houses (SITE-001).
  - **Layout** (`unreal/site/site.json`): the property line 10'-0" in front of the carport (A-1, P-1), a 1.15 m sidewalk, a 1.5 m planting strip holding the P-1 meter, valve and cleanout, a 6" curb and an 8 m street; 11 m wide lots (a placeholder) 24.35 m deep, the rear line 13 m behind the pin; the street follows its graded bed's long profile (about 1.4 m up to the east end, 2.6 m down to the west end), each lot flat at its own level, the house's lot at the house's grade.
  - **Paving:** a broom-finished concrete driveway the carport's width, falling 5 % to the sidewalk, with an apron and a curb cut clear of the meter; the master's indicative walk from the sidewalk to the porch steps.
  - **Walls:** 1.8 m plastered block walls between the lots from the house's front line back, and at the rear, where they retain the drop to the existing yards; the front left open, as drawn.
  - **Privacy:** the pin's coordinates stay out of the repository (`.local/site-pin.json`, git-ignored, on the owner's Mac); the heights are committed without them.
  - **Built:** `scripts/site_detail.py` (pure Python) and `scripts/site_build.py` make two `.glb` models in house coordinates; Unreal places them with the S11 staging placer (`--staging unreal/site/site.json`) in their own sub-level, `L_House_Site`. The house is not touched.
- **Why:** the owner's lot is known; public 1 m lidar and map data give the real ground, street grid and neighbours, and the drawings fix the front yard. A survey or the developer's lot plan would replace the placeholders.

## D046 — the S15 site's far land and sea from public heights (owner: "Approve, real land", 2026-11-30)

- **Trigger:** S15 step 2 in Unreal ([session](sessions/2026-11-27-claude-s15-step2.md)): the pictures showed the 440 m lidar ground ending 220 m from the lot, with Unreal's dark sky below the horizon past it. Asked "How should I close the ground's edge?" with the choice of real land farther out (one more download from the same USGS service, at most 5 MB) or a plain flat ground to the horizon ([far-land session](sessions/2026-11-30-claude-s15-far-land.md)).
- **Answers:** "Approve, real land": step 2's ground, paving and walls are approved as pictured, and the edge is closed with real land.
- **What it means:**
  - **Data:** `scripts/fetch_site_far.py` took the USGS 3DEP bare-earth heights at 20 m cells over 21.5 × 21.5 km around the pin (one answer of 4.3 MB, compressed; the service's own best source at that cell size, since the 1 m lidar raster is not drawn at 20 m). The sea is the cells without a height that join the square's edge (16 % of it; the highest land on the shore is 1.4 m). Stored as `assets/site/terrain-far.*`, without coordinates.
  - **Model** (`site_far`, `scripts/site_far.py`): rings of that land out to 9.5 km on every side, starting on the ground's own outer row (no crack), 20 m apart near it and 2 % of their distance farther out; the two surveys' median difference along the joint (−0.15 m) is removed and their local difference fades out over 200 m; a skirt carries the outer edge out to 200 km, its heights averaged along the edge, and sinks land less than 30 m above the sea under it within 2 km; one flat sea plane at sea level under it all. 57,002 vertices; one UV unit is 1 km on it.
  - **Unreal:** placed with the ground in `L_House_Site` by the same line; `staging_place.py` now sets a piece's own component settings (here, out of distance-field lighting: a 400 km mesh's distance field is far too coarse to shade the house with) and allows float32's rounding on very large bounds. Two `proposed` stand-ins: `MI_Site_FarGround` (the dry ground's colour, so the joint does not show) and `MI_Site_Sea`.
- **Approved:** the owner answered "Approve" on the Unreal pictures of the far land (2026-11-30, [sheet](../evidence/unreal/2026-11-30-s15-far/s15-far-site-sheet.jpg)).
- **Why:** the owner asked for public elevation data from the start (S15 step 1); the real land puts the hills of the Cordillera to the north and the Caribbean to the south where they are, and no view from the lot or above it reaches the end of the ground.

## D047 — S15 step 3: neighbours, street details and plants (owner: "Approve the list", 2026-12-01)

- **Trigger:** S15 step 2 and its four textures approved and backed up; asked "Do you approve the step 3 list?" ([session](sessions/2026-12-01-claude-s15-step3.md)).
- **Answers:** "Approve the list", with every default.
- **What it means:**
  - **Houses on the new street:** simplified copies of this house on the 29 other lots (its outer shape, carport opening and glass door, front and rear windows, parapet; no interiors), mirrored on alternate lots, in three or four paint colours. `proposed`: the developer's real models are not known.
  - **The existing houses behind (Hacienda Isabel):** plain plastered blocks with flat roofs on their OpenStreetMap footprints, two storeys assumed (about 6 m). The survey's map answer (2026-11-27) may now be kept in the project, only as shapes in house metres, without coordinates, credited "© OpenStreetMap contributors" (ODbL); this changes the survey's "no map data committed".
  - **Street details:** concrete power poles with overhead wires, a cobra-head street light on every second pole (lit only in the `twilight` look), a fire hydrant; script-built, `proposed`.
  - **Plants:** five Poly Haven CC0 models, each download asked for first: `jacaranda_tree` (shade tree in some neighbours' yards), `island_tree_02` (dry-forest trees on the empty land), `searsia_lucida` (scrub; shrubs along lot walls), `periwinkle_plant` (front beds), `grass_medium_01` (tufts on the empty land). Placed by script, the same every run, as instances. The owner's lot: periwinkle in the front beds, the lawn as approved, no tree. No palms for now.
  - **Order:** neighbours, then street details, then plants, the same eight views and the owner's approval after each; memory read after each part (the far plants thinned first above about 15 GB). Then step 4.
- **Why:** the owner asked from the start for the house to sit in a neighbourhood with Puerto Rico's plants (S15 step 1); the defaults keep the editor within the Mac's 16 GB and mark everything not drawn as `proposed`.

## D048 — the S15 site approved: neighbours, street details, plants and the stills (owner, 2026-12-01)

- **Trigger:** S15 steps 3 and 4 ([step 3](sessions/2026-12-01-claude-s15-step3.md), [step 4](sessions/2026-12-01-claude-s15-step4.md)): the three parts of D047's list in Unreal, each with the eight S15 views, then the final stills, the review checklist, speed and memory.
- **Answers:**
  1. **The neighbours** ("Approve", after the privacy note on the OpenStreetMap outlines; the mapped outlines kept).
  2. **The street details** ("Approve"; offered brighter street lights): the 5,000 lm heads kept, lit only at `twilight`.
  3. **The plants:** the five Poly Haven downloads, each "Yes, download it"; with the editor at 16 GB against D047's 15 GB, "Fewer far plants now" (the scatter halved, 165 plants); then "Approve". After a restart the editor holds 9–12 GB with everything loaded.
  4. **Step 4's list** ("Approve the list", no summer-afternoon look) and **the site** ("Approve the site", 2026-12-01) on the 24 stills in `day`, `golden-hour` and `twilight` and the checklist (passed with notes).
- **Why:** plan S15's gate and D047's list. Everything on the site stays `proposed` and "from public maps, not surveyed": the lots' width, the street, the neighbours (copies of this house), the existing houses' outlines, the poles, lights and hydrant, the plants. Speed with the site: as before by day, 13–18 % slower outside at twilight.
- **Correction (2026-12-02):** answer 2 was given on a wrong figure (the street lights were said not to brighten the road; they do, 56 against about 20 of 255 under the near one), and the dashed wires (LOOK-004) and dark foliage (LOOK-005) were found only after answer 4 ([step 4](sessions/2026-12-01-claude-s15-step4.md)). The owner is told and asked.
- **Answer 2 asked again (2026-12-03, at S16's start; [session](sessions/2026-12-03-claude-s16-survey.md)):** shown the crop of the road under the near light at twilight and told the right figure (a soft patch about two and a half times as bright as the road around it), the owner was asked to keep the street lights or change them (dimmer, brighter or off). Answer: **"Keep as built"**. The three 5,000 lm cobra heads stay as they are, lit only in `twilight`; `lighting.json` `site_fixtures` is unchanged and nothing changes in Unreal.

## D049 — the S15 look fixes approved: wires a pixel wide, cut-out leaves (owner: "Approve the fixes", 2026-12-03)

- **Trigger:** LOOK-004 (the wires read dashed) and LOOK-005 (the plants read very dark), found after D048. The owner answered "Yes, fix them first" (before S16) and "Yes, download them" (five Poly Haven transparency maps, 1.35 MB); then, on the pictures, speed and memory from the house's Unreal project, "Do you approve both fixes, with the periwinkle kept as Poly Haven made it?" ([session](sessions/2026-12-02-claude-s15-look-fixes.md)).
- **Answer:** "Approve the fixes".
- **What it fixes:** the wires are a model of their own (`site_wires`, no Nanite, no shadow, no part in the bounced light) drawn by `M_Site_Wire`, which widens a wire with distance to about 1.2 pixels (at most 6 cm more radius); the five plants' leaves are cut out by the transparency maps and let light through (`M_Plant_Foliage`, five `MI_Plant_*`, set per mesh slot from plants.json `materials`); `site_street` is retired. The periwinkle keeps Poly Haven's own yellowed leaves. The new materials stay `proposed`, like the rest of the site.
- **Why:** the 24 stills, at full size, showed continuous wires from the street and the air and lighter, see-through foliage; speed unchanged (26.6–35.6 fps by day, 13.4–23.9 at twilight) and memory unchanged (9.0 GB after a restart). The 24 final stills are retaken and the project is backed up (milestone `ModelVIII-20261203T222742Z.zip`).

## D050 — the S16 step list: furnishing the upper floor, the appliances, the stills (owner: "Approve the list", 2026-12-03)

- **Trigger:** S16 step 1, the read-only survey ([session](sessions/2026-12-03-claude-s16-survey.md)); asked "Do you approve the S16 step list, with its defaults?"
- **Answer:** "Approve the list", with every default.
- **What it means:**
  - **Ground floor:** the S11 staging (D028, D032) stays as approved.
  - **Upper floor:** the master bedroom with a king bed (76 × 80 in); bedrooms 1–3 as bedrooms with queen beds (60 × 80 in), bedroom 2 with a desk corner; nightstands with lamps, dressers, a lounge chair in the master; towels and bath mats in the three bathrooms. No curtains. Bedside lamps are objects only, not lit (speed, PERF-001).
  - **Appliances (F-08, PR-09):** better generic models in the Blender master at the drawn places (a 36" French-door refrigerator, the island cooktop, a 30" wall oven with a 30" built-in microwave in the tall cabinet, opened for them, a front-load washer and dryer), in brushed stainless, labelled `staging` (D017). Group 09 follows the update runbook, starting with the no-change test from the S16 worktree.
  - **Sources:** most pieces built by script (D028's route); a few Poly Haven CC0 accents, each shown and asked for (name, source, size) before download. Fab is not used.
  - **Order:** step 2, the staging brief with each room drawn to scale (the owner approves it); step 3, the appliances; step 4, the furniture; step 5, placement in Unreal room by room; step 6, the stills, checklist, memory and frame rates, the backup and the staging approval (the plan's gate). Re-rendering the S11 wide still stays optional.
- **Why:** plan S16 and D025 ("furnishing the whole house stays in S16"); D017 asks for the N.I.C. appliances as generic `staging` models; the free library has no modern bed or appliance, and built pieces are light on the Mac's 16 GB. Everything placed is virtual staging, labelled `staging`, not part of the drawings.

## D051 — the S16 staging brief approved, with wall art added: Puerto Rican paintings (owner, 2026-12-04)

- **Trigger:** S16 step 2, the staging brief with seven plans to scale ([session](sessions/2026-12-03-claude-s16-step2.md)); asked "Do you approve the staging brief?"
- **Answer:** "I approve this brief and want to add wall art pieces". Asked which rooms and what kind of art: **"Bedrooms, ground floor, hall"** and **"Puerto Rican paintings"**.
- **What it means:**
  - **The brief stands as written**, with its positions (`evidence/v3/s16-step2/layout-proposal.json`) and its four defaults: no kitchen hood (E-1's box E1-023 only), the outlet rule (one free receptacle in every room; beds and dressers stand in front of the rest), bedroom 1's bed under the rear window pair, a TV only in the master.
  - **Wall art is added:**
    - The bedrooms: one piece in each, above the bed, and two in the master. Bedroom 1's piece hangs on its entry (left) wall, because its bed is under the windows.
    - The living, dining and family rooms: one piece each. The approved ground-floor staging (D028, D032) changes only by the art, and those rooms are re-shot in step 6.
    - The upstairs hall: one piece.
  - **The art:** public-domain paintings by Francisco Oller (1833–1917) and José Campeche (1751–1809).
    - The images come from museum open-access collections or Wikimedia Commons, and each download is asked for first (name, source, size).
    - Frames are thin black metal or pale oak with a white mat, in the approved style. Every piece is labelled `staging`.
  - **Next:** the selected paintings and their places (wall, size, height) are drawn and shown to the owner for approval, as an addition to step 2. Then step 3, the appliances.
- **Why:** the owner's request. The two painters are Puerto Rico's classic masters, and their work fits a house the owner has set in a real Santa Isabel neighbourhood among Puerto Rico's plants (S15, D045–D046). Their paintings are long out of copyright, so no licence question arises.
- **Correction in step 3 (2026-12-05, [session](sessions/2026-12-05-claude-s16-step3.md)):** the brief's heights for the wall oven (0.66–1.40 m) and the microwave (1.45–1.93 m) did not match A-5 elevation 2, which draws them in the tall cabinet's panel between its bottom drawer (to 0.44 m) and its upper doors (from 1.63 m). The model follows the drawing: the oven 0.44–1.16 m, the microwave 1.16–1.62 m. The brief's microwave would have run 0.30 m into the upper doors. Reported to the owner; no other position in the brief changed.

## D052 — the nine paintings and their places approved, and downloaded (owner: "Approve and download", 2026-12-05)

- **Trigger:** the wall art's proposal: nine public-domain paintings by Oller and Campeche from Wikimedia Commons, each placed and checked ([session](sessions/2026-12-04-claude-s16-art.md), `evidence/v3/s16-art/art-proposal.json`); asked "Approve these nine paintings and their places, and download them?" with the files, their source (`upload.wikimedia.org`) and their sizes (10.9 MB in all).
- **Answer:** "Approve and download".
- **What it means:**
  - **The paintings, frames and places stand as proposed.** Step 4 copies them into `staging.json`; every piece is labelled `staging`.
  - **The nine files are downloaded** into `~/Tools/quarantine/2026-12-04-s16-wall-art/`, outside the repository. Each file's size and SHA-1 match the Commons record ([record](../evidence/v3/s16-art/art-downloads.json)). They are read only with `python3 -I`.
  - **A museum visitor's photo is cropped to the painting where needed**, and the crop is recorded (*L'Étudiant*: slivers of its frame at the lower corners).
- **Found on download:** *Hacienda Esmeralda at Santa Isabel* (1) and *Monte de los Cabros* (6) are Oller's oil paintings on round ceramic plates. Their photos show the glaze's shine and a dark ring from the raised rim. A rectangle cannot be cropped from them without losing much of the picture. How to frame them, or whether to replace them, goes back to the owner ([session](sessions/2026-12-05-claude-s16-art-download.md)).
- **Why:** the owner's approval. The download was asked for first, as D051 and AGENTS.md require.

## D053 — the two round painted plates are kept round, in round windows in the white mat (owner: "Keep them round", 2026-12-05)

- **Trigger:** on download, paintings 1 (*Hacienda Esmeralda at Santa Isabel*, living room) and 6 (*Monte de los Cabros*, master bedroom) turned out to be Oller's oil paintings on round ceramic plates (D052, [session](sessions/2026-12-05-claude-s16-art-download.md)). Asked "How should the two round plate paintings be shown?", with "Keep them round" or "Replace both".
- **Answer:** "Keep them round".
- **What it means:**
  - Both paintings stay, in D052's places and square pale-oak frames. The white mat has a round window instead of a rectangular one, as the museum mounts them ([plates](../evidence/v3/s16-art/s16-art-plates.png)).
  - Step 4 fits an ellipse to each plate, because the photos are slightly oblique. The window sits just inside the rim and keeps *Monte de los Cabros*'s signature whole.
  - The glaze's shine and the rim's dark ring stay. They are in the photos, and removing them would mean repainting the pictures.
  - Nothing is replaced or downloaded.
- **Why:** the owner's choice. The living room keeps the one painting of Santa Isabel itself.

## D054 — the appliances approved in Unreal, after three look fixes (owner: "Yes, fix them", then "Approve", 2026-12-05)

- **Trigger:** S16 step 3's first Unreal pictures of the appliances ([first pass](../evidence/unreal/2026-12-05-s16-step3/s16-step3-first-pass.jpg), [session](sessions/2026-12-05-claude-s16-step3.md)) showed three faults: the cooktop's four cooking rings did not draw, the black glass read as grey paint, and the refrigerator's steel was grainy with green patches. Asked whether to fix them: **"Yes, fix them"**. After the fixes ([final pictures](../evidence/unreal/2026-12-05-s16-step3/s16-step3-final.jpg)), asked "Approve the appliances as they look now?": **"Approve"**.
- **What it means:**
  - **Two finishes, for the appliances only** (room variants by `object_overrides`, LOOKDEV.md), both now `approved`:
    - `MI_Metal_ApplianceDark_BlackGlass` (near-black, roughness 0.05): the oven's and microwave's doors and controls, the cooktop, the washer's and dryer's windows and control strips.
    - `MI_Metal_CabinetHardware_Appliance` (satin stainless, roughness 0.5): the refrigerator, and the oven's and microwave's frames and handles. Lumen traces reflections only below roughness 0.4 by default, and at 0.3 the refrigerator's large flat doors showed its grain.
    - The kitchen's cabinet handles keep `MI_Metal_CabinetHardware`. The meter socket, condensers, solar heater and the refrigerator's toe grille keep `MI_Metal_ApplianceDark`, which stays `proposed` until those are seen.
  - **The cooktop's glass and its four rings are drawn without Nanite** (`apply_mesh_rules.py`, `NO_NANITE`). The rings stand 0.5 mm above the glass. With the glass drawn by Nanite they did not show, with or without Nanite on the rings, and they did with Nanite off everywhere ([diagnosis](../evidence/unreal/2026-12-05-s16-step3/s16-step3-cooktop-nanite.jpg)). This is probably Nanite rounding positions, by up to millimetres on these metre-scale meshes, as S12's shower floors and S13's slab slit found.
  - **Accepted as they are:** the black glass reflects the room and the garden strongly, as real black glass does; a trace of grain remains low on the refrigerator's side in the close-up.
- **Why:** the owner's approval on the pictures. Each fix touches only the appliances, so no approved room look changes (D034, D039, D041).

## D055 — the upper floor's furniture and the wall art approved as previewed (owner: "Approve", 2026-12-05)

- **Trigger:** S16 step 4 built the furniture and the nine framed paintings by script and placed them from the approved brief (D051–D053); three preview sheets of every furnished room were shown ([bedrooms](../evidence/v3/s16-step4/s16-step4-bedrooms.jpg), [baths and laundry](../evidence/v3/s16-step4/s16-step4-baths-laundry.jpg), [paintings](../evidence/v3/s16-step4/s16-step4-paintings.jpg); [session](sessions/2026-12-05-claude-s16-step4.md)). Asked "Do you approve the furniture and paintings as shown in the previews?": **"Approve"**.
- **What it means:** the 28 built pieces (`exports/staging/s16/`) and the 49 positions in `unreal/staging/staging.json` are approved as they stand, including the one change from the brief: pieces against a wall stand about 2.2 cm out, clear of the tile base. The paintings' textures (`evidence/v3/s16-art/art-textures.json`) are approved with them. The previews are flat Blender colours, so the materials (`MI_Staging_Cotton`, `MI_Staging_MatBoard`, `MI_Staging_Art01`…`09`, all `staging`) are judged on step 5's Unreal pictures.
- **Why:** the owner's approval on the previews. Next is step 5: the pieces into Unreal.

## D056 — the upper floor's furniture and the wall art approved in Unreal (owner: "Approve", 2026-12-06)

- **Trigger:** S16 step 5 put step 4's 28 built pieces and 49 positions (D055) into Unreal and took 22 pictures, Lit and World Normal: the eight bedroom views, the nine paintings, the baths and the laundry ([bedrooms](../evidence/unreal/2026-12-06-s16-step5/s16-step5-bedrooms.jpg), [paintings](../evidence/unreal/2026-12-06-s16-step5/s16-step5-paintings.jpg), [baths and laundry](../evidence/unreal/2026-12-06-s16-step5/s16-step5-baths.jpg); [session](sessions/2026-12-06-claude-s16-step5.md)). The laundry picture was retaken 30 cm higher, because the first camera stood level with the basket's rim and hid the towels ([first pass and retake](../evidence/unreal/2026-12-06-s16-step5/s16-step5-laundry-retake.jpg)). Asked "Do you approve step 5's pictures in Unreal?": **"Approve"**.
- **What it means:** the pieces stand in `L_House_Staging` as `staging.json` places them (78 pieces: S11's 29 and S16's 49), and their materials are approved as they look in Unreal: `MI_Staging_Cotton`, `MI_Staging_MatBoard` and `MI_Staging_Art01`…`09` (the nine textures in `/Game/House/Textures/Art`). They keep the `staging` label (D017), as S11's staging instances did: furnishing, not the house's design. The dark ring across the two round plates (paintings 1 and 6) is the plate's raised rim in the museum photos (D053), not a fault. No piece needed Nanite off: each mat's window shows its painting, 1 mm behind it.
- **Why:** the owner's approval on the pictures. Nothing in the house changed (house check 19/19). Next is step 6.

## D057 — the staging approved: S16's gate (owner: "Approve", 2026-12-06)

- **Trigger:** S16 step 6 took the final stills of the 14 furnished views (the master bedroom twice) in `day` and `day-lights-on` and looked at all 28 full size against the visual review checklist; measured memory and frame rates in both lightings ([daylight, ground floor](../evidence/unreal/2026-12-06-s16-step6/s16-step6-day-ground.jpg), [upper floor](../evidence/unreal/2026-12-06-s16-step6/s16-step6-day-upper.jpg), [lights on, ground floor](../evidence/unreal/2026-12-06-s16-step6/s16-step6-day-lights-on-ground.jpg), [upper floor](../evidence/unreal/2026-12-06-s16-step6/s16-step6-day-lights-on-upper.jpg); [session](sessions/2026-12-06-claude-s16-step6.md)). Asked whether twilight stills were needed, the owner was told they were left out of the approved list because the bedside lamps are not lit (D050), and chose "Approve" over "Twilight first".
- **What it means:** the staging is approved: S11's pieces (D025, D028, D032) and S16's (D050–D056), 78 in all, in `L_House_Staging`, labelled `staging` (D017): furnishing for the pictures and the tour, not the house's design. The checklist passes with notes: the bath vanities' handle tint (LOOK-006, a house finish), a noisy patch on the shared bath's shower head, small glints on the master bedroom's window frames with the lights on, and the faint band (LOOK-003, now known to be fixed to the frame). Memory 8.9 GB after loading, 11 GB after the stills and speed tests (D047's limit 15 GB). Speed in daylight 25.3, 27.2, 26.8, 33.2 fps (4–7 % below S15's); with the lights on 22.8, 24.5, 13.6, 17.5 fps (S15's twilight within 3 %; PERF-001 stays open).
- **Why:** the plan's S16 gate is the owner's approval of the staging. Nothing in the house changed in step 6 (house check 19/19 from step 5 stands). S16 is done once the milestone backup is taken; the PR stays a draft until the owner asks to merge it. The owner asked the same day ("Yes, merge it"), and PR #26 was merged into `main` with a merge commit.

## D058 — the S17 step list: the walkthrough character, furniture collision, a reachability sweep, the owner's walk (owner: "Approve the list", 2026-12-07)

- **Trigger:** S17 step 1, the read-only survey ([session](sessions/2026-12-06-claude-s17-survey.md)); asked "Approve the S17 step list with its defaults?"
- **Answer:** "Approve the list", with every default.
- **What it means:**
  - **Walker:** a `BP_Walker`, a child of the First Person character, with a 28 cm capsule radius (56 cm wide, so it passes Door 7's 63.1 cm), eyes at 162 cm, walking at 1.4 m/s with no run key, the arms hidden; a `GM_Walkthrough` game mode set on `L_House` only (the project's defaults stay as they are). The PlayerStart stays 1 m inside Door 1; Doors 1–3 and the glass closet doors stay solid (D019), so the walk is inside the house.
  - **Furniture:** simple box collision on the large staged pieces (beds, sofas, tables, cabinets, the island stools); rugs, paintings, towels and small items get none.
  - **Order:** step 2, the walker, made by script and checked by read-back (a read-only inspection of what Play uses today comes first); step 3, the furniture's collision; step 4, a read-only capsule sweep of every room, doorway and the stairs; step 5, the owner's Play walk with a room/result table; step 6, a short capture, TOUR-001 done, a milestone backup and the owner's approval.
  - Fixes go on collision primitives only; anything in the architecture goes to Blender through UPDATE_RUNBOOK.md. No packaged app (D010).
- **Why:** plan S17 (TOUR-001, A-6). The First Person capsule (34 cm radius) cannot pass Door 7; furniture probably has no collision today (inferred); the project's default game mode is the Third Person one.

## D059 — the living room's coffee table moves 25 cm back; Bedroom 3's nightstand 1 stays (owner, 2026-12-07)

- **Trigger:** S17 step 4's reachability sweep ([session](sessions/2026-12-07-claude-s17-step4.md), [ground floor map](../evidence/unreal/2026-12-07-s17-step4/walkthrough-map-GF.png)): the front hall, where the walk starts, is closed in: the 130 cm round coffee table stood 28 cm from the sofa and its near edge 48 cm from the powder room's back wall, and the walker is 56 cm wide. Bedroom 3's nightstand 1 stands in front of the right half of its walk-in closet's door, leaving about 37 cm. Asked what should happen to each: **"Move it 25 cm back"** (the recommended option) and, for the nightstand, **"Leave it"**.
- **What it means:** in `unreal/staging/staging.json` the coffee table moves from y 8.85 to 9.10 m (x unchanged), and the succulent on it with it (y 8.72 to 8.97 m); its near edge then stands about 73 cm from the powder room's wall (about 70 cm at *Hacienda Esmeralda*), still on the rug and in front of the sofa. This changes S11's approved staging (D025, D057) by this one move. Bedroom 3's nightstand 1 and its lamp stay: the walk-in closet (13) of bedroom 3 is off the walk, and the Play walk need not enter it.
- **Why:** the walk must be able to leave the front hall; the nightstand is the owner's choice of furnishing over reaching that closet.

## D060 — the walkthrough approved: S17 done, TOUR-001 done (owner: "Approve, Unreal closed", 2026-12-07)

- **Trigger:** S17 step 6 ([session](sessions/2026-12-07-claude-s17-step6.md)): the owner's 80 s capture of the walk,
  shown as a game-view proxy and a frame sheet ([proxy](../evidence/unreal/2026-12-07-s17-step6/walk-proxy-640x318.mp4),
  [sheet](../evidence/unreal/2026-12-07-s17-step6/walk-every-5s.jpg)); asked "Approve the walkthrough (S17) as done, and
  quit Unreal (Don't Save)?"
- **Answer:** "Approve, Unreal closed".
- **What it means:** the in-editor walkthrough is done (D010: no packaged app): Play in `L_House` starts at the
  PlayerStart 1 m inside Door 1 with `BP_Walker` (56 cm wide, eyes at 162 cm, 1.4 m/s, no jump, 25 cm step) under
  `GM_Walkthrough`; the 35 floor-standing staged pieces block it (D058); the living room's coffee table stands 25 cm
  further back (D059). The walker reaches every room on the room list but three, none of them a fault: bedroom 3's
  walk-in closet (behind nightstand 1, the owner's choice, D059), the storage closet (entered from the carport through
  Door 4, outside the walk while Doors 1–3 stay solid, D019) and "Closet (19)", the plumbing riser. The owner's Play walk
  found every stop fine (step 5). TOUR-001 is done. The milestone backup is `ModelVIII-20261207T203726Z.zip`.
- **Why:** the plan's S17 exit is TOUR-001 done; the approval list (D058) ends with the owner's approval. The PR stays a
  draft until the owner asks to merge it.


## D061 — the S18 step list: the written plan, storyboard frames from the real cameras, 30 fps (owner: "Approve the list", 2026-12-07)

- **Trigger:** S18 step 1, the read-only survey ([session](sessions/2026-12-07-claude-s18-survey.md)); asked "Do you approve the S18 step list with its defaults?" The owner first asked "Can we do 30 frames a second" (yes: a quarter more frames to render, about 2.2 hours for the final film at S11's inside speed instead of 1.8), then, asked about the rest, answered "Approve the list".
- **What it means:**
  - **Film:** about 90 s at 1080p, **30 fps** (this settles D010's open frame rate), music only. The first shot list (16 shots and an end card) is the starting point: golden hour outside to open, the rooms by day, twilight outside to close; bedrooms only by day (the bedside lamps are not lit, D050); no mirror in frame; no camera close to a neighbour.
  - **Transitions:** cuts inside a scene, a one-second dissolve where the time of day changes, a fade in and out.
  - **Music:** the original synthesized score lengthened to the film by a new repository script in the same style; no download.
  - **Titles:** an opening title, then an end card with the honesty labels (virtual staging; proposed finishes; site from public maps, neighbours illustrative; a visualization, not construction documents) and the paintings' credit (Francisco Oller and José Campeche, public domain).
  - **Stills (D010's default confirmed for the plan):** four exterior views and seven rooms (living, dining, kitchen, family room, master bedroom, bedroom 1, master bath).
  - **Order:** step 2, `docs/CINEMATIC_PLAN.md` and `unreal/cinematics/s18_shots.json` with an offline, tested check of every camera path and plan drawings, read by the owner (no Unreal); step 3, the cine cameras placed in Unreal by the S11 route generalised (code-reviewed first), each shot's first and last frame drawn at 960 × 540 with the draft preset, one look at a time, the scale cube hidden, LOOK-003 measured on one frame and render time noted per look, backed up after; step 4, the storyboard sheets and the lengthened score for review, changed shots redone; step 5, the owner's storyboard approval (the plan's gate).
  - **LOOK-006** (the vanity handles) is fixed before S19's renders, as its own small job with before/after pictures.
- **Why:** plan S18; the survey's ranking of the approved views; 30 fps for slightly smoother slow moves, at the cost of render time only.

## D062 — the S18 film all at golden hour, with a smooth flow from luxury-film practice (owner, 2026-12-07)

- **Trigger:** S18 step 2, the written plan ([session](sessions/2026-12-07-claude-s18-step2.md)); asked "Go ahead with step 3, the storyboard frames in Unreal?" The owner answered: "For the shots we should do them all at the same time of day, even for inside. I think the best time for this would be the golden hour. I also want to make sure we are getting a smooth flow. Do some quick research and watch videos from the most professional high end homes, like ones that would sell in the HollyWood Hills."
- **What it means (amends D061's arc and transitions):**
  - **One look:** every shot, inside and out, at the approved golden-hour look (5:30 pm, sun at 252°, 12° up, every light on). No day or twilight shots, so no dissolves; cuts only, a fade in and the end card fading in and out.
  - **Bedside lamps lit for the film:** the bedrooms are filmed with every light on, so the nightstand lamps, left unlit by D050 for speed in Play, are lit in step 3 (an offline render can wait; PERF-001).
  - **Flow:** every shot moves at one steady speed (linear keys), so the camera is moving at every cut; only the last shot eases out to rest. Every sideways move and pan carries the camera to its right; only the closing shot pulls back; every shot visibly moves. `scripts/cinematic_shots.py` checks all of it.
  - **Shots:** 14 (was 15): the twilight porch and front shots are replaced by a closing aerial that rises away from the house on the sun's side; the opening aerial, the detail and the rear yard are a second longer. Still 91 s.
  - **Stills:** the same seven rooms; exterior stills from shots 1, 2, 3 and 13, all at golden hour.
- **Research:** Claude cannot play videos; it read luxury-home film makers' and editors' guides (listed in `docs/CINEMATIC_PLAN.md`). Their common advice: one consistent light and colour, golden hour with the lights on, fewer and longer shots, slow steady moves, a consistent direction of motion, cuts on motion, a clear path through the house, clean cuts rather than effects, and an ending on the place at sunset.
- **Why:** the owner's choice; one look also means one render pass of the lighting in S19.

## D063 — four S18 shots reframed after the storyboard (owner: "Fix the four frames", 2026-12-08)

- **Trigger:** S18 step 3, the storyboard frames ([sheets](../evidence/v3/s18-step3/s18-storyboard-1.jpg), [session](sessions/2026-12-07-claude-s18-step3.md)); asked "Approve the storyboard, or fix the four weaker frames first?" The owner answered: "Fix the four frames".
- **What it means:** four cameras move; the shot list, lengths, look, order and flow rules (D062) are unchanged.
  - **Shot 3, porch walk:** ends 0.7 m earlier and turns 7° right instead of 2°, so the side wall no longer fills the left of the last frame.
  - **Shot 4, living:** 0.15 m higher (1.70 m), 2.1 m in instead of 1.5 m so the camera passes the lounge chair, ending 0.15 m to the right and 3° down, turning 22° right instead of 18°, so the chair's back is out of the last frame (two earlier tries, higher and then level, still showed part of it).
  - **Shot 9, stair:** tilts up 22° instead of 34° while rising 0.12 m and moving 0.2 m in, ending on the landing window instead of a blank corner.
  - **Shot 13, rear:** 1.7 m higher (8.3 m above the ground) and looking 7° more down, so the yard shows over the rear wall instead of the wall filling the bottom third.
- **Checked:** the offline check passes (every frame clear, within its zone's height, speed and turn; one screen direction). The four shots are rendered again in Unreal for the owner before the storyboard is approved.

## D064 — the S18 storyboard approved: S18 done (owner: "Approve, Unreal closed", 2026-12-08)

- **Trigger:** the storyboard with the four reframed shots (D063; [sheets](../evidence/v3/s18-step3/s18-storyboard-1.jpg), [session](sessions/2026-12-07-claude-s18-step3.md)); asked "Approve the storyboard?" The owner answered: "Approve, Unreal closed".
- **What it means:** the 14 shots in `unreal/cinematics/s18_shots.json` (D061–D063) are the film's shots; S19 renders them at full size without moving a camera unless the owner asks. S18's gate (storyboard approval) is met. The Unreal project was backed up as a milestone (`ModelVIII-20261208T163559Z.zip`) and the claim released.
- **Before S19:** the bedside lamps (LOOK-007, D062's request, moved after the storyboard in step 3), LOOK-006 (the bath handles' fringe), and LOOK-003 rechecked at full size in S19's first frames.


## D065 — the S19 step list: fixes first, a draft cut before the final render, per-shot render jobs (owner: "Approve the list", 2026-12-09)

- **Trigger:** S19 step 1, the read-only survey ([session](sessions/2026-12-09-claude-s19-survey.md)); asked "Approve the S19 step list with its defaults?" The owner answered: "Approve the list".
- **What it means:**
  - **Step 2, the fixes before filming:** the bath vanity handles get the satin finish already used on the appliances (LOOK-006: `MI_Metal_CabinetHardware_Appliance`, roughness 0.5; the kitchen's handles keep 0.3); the eight bedside lamps and the desk lamp are lit, with a warm light in each shade and a glowing shade, in every look that has the lights on (LOOK-007). Before-and-after pictures for the owner.
  - **The carport's side stays open as drawn** (RFI-020 stays open with the architect); nothing in Blender changes.
  - **Step 3:** `render_s18.py` gains full-size draft, final and stills modes; a new `scripts/assemble_film.swift` joins the shots with the fade, the title, the end card and the music. Tested offline and code-reviewed before use.
  - **Step 4, a draft cut** of the whole film at 1920 × 1080 with the quick setting, for the owner to watch before the slow render; the full-size frames checked for flicker, ghosting, exposure and LOOK-003's band.
  - **Steps 5–7:** the final render (one shot timed first, then all 14 and the 11 stills), the joined film fully decoded and validated, then the owner's approval of the film (the plan's gate).
  - **Choices:** the title's place line "Santa Isabel, Puerto Rico"; the music as made by `scripts/make_score.py` (91.0 s); **no master sequence** (a change to the plan's task 1): one render job per shot, joined outside Unreal, so a failed or changed shot is redone alone; delivery as an MP4, H.264 1920 × 1080 at 30 fps with AAC stereo.
  - **Order change from the plan:** the owner sees a draft cut before the final render, so a change of timing, title or music costs a quick draft, not a second render of several hours.
- **Why:** the plan's S19; the survey's findings (the encoder has no audio or titles; Movie Render Queue on this Mac writes frames, not video).

## D066 — S19 step 2's fixes approved: satin vanity handles and lit bedside lamps (owner: "Approve", 2026-12-09)

- **Trigger:** S19 step 2's before-and-after pictures at golden hour ([rooms](../evidence/v3/s19-step2/s19-step2-rooms.jpg), [lamps](../evidence/v3/s19-step2/s19-step2-lamps.jpg), [handles](../evidence/v3/s19-step2/s19-step2-handles.jpg); [session](sessions/2026-12-09-claude-s19-step2.md)); asked "Do you approve the handles and lamps as shown?" (the choices: approve, or softer shades). The owner answered: "Approve".
- **What it means:** LOOK-006 and LOOK-007 are done. The three bath vanities' handles keep `MI_Metal_CabinetHardware_Appliance` (roughness 0.5); the nine lamps keep their warm point lights (800 lm table lamps, 450 lm desk lamp, 2700 K) and the eight table lamps' shades glow at 1,500 cd/m² in every lights-on look, flat as they read up close. The film's golden-hour look is as saved in Unreal on 2026-12-09.
- **Why:** the green fringe is gone from all six handles; the shades read clearly as lamps that are on in the film's wide views, and nothing else in the rooms changed.
- **Keep in mind:** `lighting_place.py` sets the shades on the staging actors, so it must run again after any `staging_place.py` run; at twilight (EV 5) the same shades would glare (`lighting.json` `shade_why`).

## D067 — S19's draft cut approved for the final render (owner: "Approve the draft", 2026-12-09)

- **Trigger:** S19 step 4's draft film, 91 s at 1920 × 1080 with the title, end card and score (`work/s19-film/draft.mp4`, its 640 × 360 proxy and [contact sheet](../evidence/v3/s19-step4/s19-step4-draft-sheet.jpg); [session](sessions/2026-12-09-claude-s19-step4.md)); asked "Do you approve the draft for the final render?" (the choices: approve, or changes). The owner answered: "Approve the draft".
- **What it means:** the 14 shots' framing, exposure and timing, the cut to the score, the title ("Modelo VIII", "Santa Isabel, Puerto Rico") and the end card's six lines stand as drafted; `unreal/cinematics/s18_shots.json` and the music are not changed before the final render. Step 5 renders the same 2,580 frames with the final preset (16 passes a frame): one shot first, timed (`s04-living`, the slowest interior in the draft and the one whose window edges speckled), then the other 13, then the 11 stills. The draft's speckle on dark edges against bright windows is expected to go with the final's 16 passes; step 6 checks it.
- **Why:** the draft passed its full decode, its colours match the frames, and the band (LOOK-003) is not in the frames; the owner saw nothing to change.

## D068 — S19's final film approved: TOUR-002 and S19 done (owner: "Approve the film", 2026-12-10)

- **Trigger:** S19 step 6's final film, 91 s at 1920 × 1080, 30 fps, with the title, end card and score
  (`Modelo-VIII-film-s19.mp4` in iCloud Drive, SHA-256 `0f740b2b…c779c`; the 640 × 360
  [proxy](../evidence/v3/s19-step6/s19-step6-final-proxy.mp4), the [contact sheet](../evidence/v3/s19-step6/s19-step6-final-sheet.jpg)
  and [`video-validation.json`](../evidence/v3/video-validation.json); [session](sessions/2026-12-10-claude-s19-step6.md)),
  with the 11 stills ([sheet](../evidence/v3/s19-step5/s19-step5-stills-sheet.jpg)); asked "Do you approve the final
  film?" (the choices: approve, or changes). The owner answered: "Approve the film".
- **What it means:** the film and the 11 stills stand as delivered; S19's gate (the cut review) is met, TOUR-002 is
  done and S19 is done once the Unreal project is backed up as a milestone with Unreal closed and the claim released.
  The PR stays a draft until the owner asks to merge.
- **Left as they are, not answered:** LOOK-008 (soft light spots where window frame pieces meet) stays open in the
  backlog for the owner to accept or have fixed later; the living room still stays as rendered (the film's frame 104
  can replace it if the owner asks).
- **Why:** both files passed the full decode (every frame and the sound), the colours match the rendered frames, every
  shot was reviewed, and the owner, watching it, approved it.


## D069 — the S20 step list: offline checks, a restore test on a separate copy, the records, a delivery folder (owner: "Approve the list", 2026-12-10)

- **Trigger:** S20 step 1, the read-only survey ([session](sessions/2026-12-10-claude-s20-survey.md)); asked "Approve
  the S20 step list with its defaults?" The owner answered: "Approve the list".
- **What it means:**
  - **Step 2, the offline checks:** `check_project.py`, the 17 offline tests, the Blender master and room audits on
    v3.1 run in the background (no Blender window, nothing saved), the film, the 11 stills and the walk recording
    re-hashed (the stills' hashes written into Git), the milestone backup verified; results in
    `evidence/release-2026-12/release-checks.json`.
  - **Step 3, the restore test:** the milestone backup `ModelVIII-20261210T140513Z.zip` restored into a clean copy of
    `main` in a separate folder; the owner opens that copy in Unreal, runs `verify_house.py` with the full allow list
    and walks a few steps in Play; the copy then goes to the Trash. The owner's own project is not opened or changed,
    so no new backup is needed.
  - **Step 4, the records:** the accuracy statement at the top of STATUS.md (verified against source, provisional, open
    RFIs, staging); README.md's "What is established"; project.json's `stage` and pointers to the S19 film; the plan
    tracker's stale rows; `video-validation.json`'s status; the 18 site and plant looks labelled `approved` where
    D046–D049 record the approval (data only); "how to open the house and walk it" in UNREAL_PROJECT.md; a "next
    improvements" list in BACKLOG.md.
  - **Step 5, the delivery folder:** iCloud `Modelo VIII Unreal archives/delivery/2026-12-release/` with copies of
    the film, the 11 stills and the walk recording, a one-page summary (in Git as `docs/DELIVERY.md`, and as a PDF made
    with the Mac's own tools) and a checksum list; the originals stay where they are; the draft film copy is left out.
  - **Step 6, the acceptance:** the plan's gate, recorded as the next decision (D070; the survey called it D069 before
    this list was approved); a Git tag `release-2026-12` on `main` after the merge if the owner wants one.
  - **Defaults kept:** no packaged walkthrough app (D010); Unreal keeps opening on its starter level, the summary
    says how to open the house; the open items (LOOK-008, LOOK-003, PERF-001, the 19 open RFIs and the rest) stay
    open and are listed, not fixed; the rendered frames in the S19 worktree's `work/` are kept until the owner
    accepts; the release name `release-2026-12`.
- **Not answered:** what the unrecorded draft film copy in the S19 delivery folder
  (`renders/2026-12-10-s19/Modelo-VIII-Film-Draft-Render.mp4`) is for; it stays untouched and out of the package.
- **Correction (2026-12-10, step 4; [session](sessions/2026-12-10-claude-s20-step4.md)):** the list's "18 site and
  plant looks labelled `approved` where D046–D049 record the approval" rested on the survey's reading that their
  labels "were never changed". They were kept `proposed` on purpose: D048 ("Everything on the site stays `proposed`
  and 'from public maps, not surveyed'") and D049 ("The new materials stay `proposed`, like the rest of the site").
  So nothing was relabelled; `materials.json` is unchanged. Asked whether to keep them `proposed`, as D048 and D049
  chose, or to relabel them `approved`, the owner answered **"Keep proposed"** (2026-12-12).
- **Changed in step 5 (2026-12-12; [session](sessions/2026-12-12-claude-s20-step5.md)):** the delivery folder holds the walk recording cropped to the
  game view, not a copy of the full recording, which shows the owner's whole screen and stays private (S17 step 6).
- **Before accepting (the owner, 2026-12-12; [session](sessions/2026-12-12-claude-s20-film-v2.md)):** asked to accept the release or add
  the map credit first, the owner answered "Add the credit first. Can you also put the draft film in as well", and asked
  why the final film has moving white spots the draft does not. So the end card names OpenStreetMap; the draft film is
  in the delivery folder after all (this also answers what the draft copy is for); and the spots are repaired in the film
  and stills (LOOK-008), which the list had left open. D068's approval is of S19's film; the new one needs the owner's
  own acceptance (D070).
- **Why:** plan S20; the survey found the deliverables intact, the restore test never done for a full backup, the
  stills' hashes missing from Git and several records out of date.

## D070 — the release accepted: S20 and the build plan done (owner: "Accept the release", 2026-12-12)

- **Trigger:** S20 step 6, the plan's acceptance gate. The delivery folder was ready with the new film
  (`Modelo-VIII-film-s20.mp4`, SHA-256 `f7915788…937d44`; [record](../evidence/release-2026-12/film-s20/film-s20.json),
  [session](sessions/2026-12-12-claude-s20-film-v2.md)); asked "After watching the new film, do you accept the release?"
  (the choices: accept, or something to fix). The owner answered: "Accept the release".
- **What it means:**
  - `release-2026-12` stands as delivered, with its [accuracy statement](STATUS.md#release-2026-12-what-is-checked-and-what-is-not).
    S20 is done, and with it the 21 sessions of the build plan.
  - S20's film and its 11 stills are the release's, in place of S19's (D068), which are kept unchanged.
  - LOOK-008 is done for the film and stills. The render settings that make the spots stay open, for any later final render.
- **What it does not mean:** the open items are not settled by it. The 19 RFIs, the provisional finishes, the site from
  public maps, LOOK-003 and PERF-001 stay open, and nothing here certifies construction.
- **Then (2026-12-12):** asked "Merge PR #30 into the main copy?" (the choices: merge and tag, or merge only), the owner
  answered "Merge and tag": a merge commit, tagged `release-2026-12`.
- **After the merge (2026-12-12; [session](sessions/2026-12-12-claude-s20-closeout.md)):** the owner answered "Yes, update it" for the main checkout, and then
  asked "Also remove the 18GB of film frames": moved to the Trash, the films and stills checked in iCloud first.
- **Why:** every release check passed, the restore test included; the two things the owner asked for before accepting
  (the map credit and the draft film) and the one they noticed (the white spots) are done.
