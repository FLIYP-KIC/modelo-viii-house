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

## D018 — export format and grouping (provisional, 2026-11-01, plan S07a)

**Provisional choice: FBX, one file per numbered collection.**

S07a's Blender-side test (`python3 scripts/run_format_test.py`, record `evidence/v3/format-test-record.json`) exported 92 meshes from v3.1, both ways. They are collection 06 plus collection 09, which holds the 22 parented fixture parts; 30 of the 92 carry custom properties. Each file was re-imported into an empty Blender session:

| | FBX | USD |
| --- | --- | --- |
| Object names | 92 of 92 kept exactly | 90 of 92 rewritten to letters, digits and underscores (`Door 7 \| powder room \| handle` → `Door_7___powder_room___handle`) |
| Mesh-data names | 54 of 92 kept; the 38 meshes with a Bevel modifier came back with `.001`-style suffixes from the exporter's evaluated copies | rewritten |
| Material names | kept | rewritten (`Interior_pale_oak`) |
| UV values, parents (22), custom properties (30), bounds (within 1 mm) | all kept | all kept |

The FBX run used PIPE-001's settings with `use_custom_props` turned on. PIPE-001's spec had it off, and S08 should turn it on.

- **Why FBX:** it keeps Blender's names and matches the import path PIPE-001 already verified in UE 5.8.4 (scale, Y flip, Interchange). Per collection keeps each reimport small and lets sessions update one part of the house.
- **Condition:** because Unreal asset names follow mesh-data names (PIPE-001), the S08 export must apply modifiers into meshes that carry the original names. It must not let the exporter's temporary `.001` copies through.
- **Still to test (S07b):** Unreal-side import and reimport of both formats, which needs the editor running; the MCP server was not reachable during S07a. If USD reimports more reliably there, D018 is revisited before S08.
