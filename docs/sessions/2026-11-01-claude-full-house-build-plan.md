# Session: full-house build plan and tool security gate

## Identity

- Date/time/timezone: 2026-11-01, late afternoon, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), using the blueprint planning skill. Blender MCP was used read-only on the open v2 master. Web search and the GitHub API were used read-only for research.
- Human request and authorized scope: the owner asked for a complete, session-by-session plan to import the full house from Blender and bring it to a realistic, cinematic, 1:1 representation of the architect's and engineers' plans. The plan should name skills or tools worth installing, require a security check for anything downloaded, and be recorded so other AI agents can follow it. Scope is planning and documentation only. Nothing was installed or downloaded.
- Branch and starting commit: `agent/claude-pipe001-fbx-export-2026-10-30` at `4cc6120` (PR #1, open).
- Files/claims owned: none. The master .blend was inspected read-only and not saved (`is_dirty` false).

## Changes

- Added docs/build-plan/: an overview with goal, accuracy tolerances, tracker, dependency graph, risks, invariants and change protocol, plus four phase files with 21 self-contained sessions (S00–S20).
- Added docs/TOOLING_SECURITY.md: trust tiers, a code review procedure, an asset review procedure, a register and incident response.
- Recorded D009 in docs/DECISIONS.md. Added two short rules to AGENTS.md (security gate, plan pickup). Added PLAN-001, DRAW-005 and TOOL-001 plus a session mapping to docs/BACKLOG.md. Updated STATUS, HANDOFF, CHANGELOG and README.
- No geometry, export, Unreal content or project.json pointer changed.

## Evidence

- **Blender master inventory** (v2, scene `Modelo VIII - Architectural Model`, read through Blender MCP):
  - 445 objects: 427 meshes, 8 curves, 4 empties, 4 cameras, 2 lights;
  - about 40,104 evaluated triangles;
  - 268 meshes with Bevel modifiers;
  - 15 materials and no image textures;
  - 77 meshes without UVs;
  - 381 meshes whose mesh-data name differs from the object name;
  - ten collections, 01–10.
- **Drawing PDF:** a standard-library text extraction from the PDF streams found:
  - sheet labels A-1…A-7, S-1…S-4, E-1…E-3 and P-1…P-9;
  - titles including structural foundation, second floor and roof plans; electrical and low-voltage plans; plumbing plan; roof drainage plan; tile selection; and planting.
  The page-to-sheet mapping for the S/E/P sheets was not confirmed; that is plan session S04.
- **Unreal tooling:**
  - **Epic's plugin:** Epic publishes `EpicGames/unreal-engine-skills-for-claude-code-plugin` (MIT, v3.1.2, latest commit `0e27bde2b55c` on 2026-10-23), which is listed in Anthropic's official plugin marketplace. Its files are three skill folders, `plugin.json`, `hooks.json` and `hooks/unreal-context.sh`. The hook was read in full: it looks for `.uproject` markers above the working directory and prints a JSON note, with no network access and no writes.
  - **Engine server:** UE 5.8.4 ships the matching `ModelContextProtocol` plugin (experimental, off by default) at `Engine/Plugins/Experimental/ModelContextProtocol`.
  - **Epic's security warning:** the README says `execute_tool_script` runs arbitrary Python and the server on localhost:8000 is reachable by any local process.
- **Blender MCP in use:** `mcp-for-blender` 2.2.6 (ahujasid/blender-mcp, MIT) with add-on v1.8. It is registered as installed before the policy, and its re-review is due.
- **Web research (secondary sources, to re-check in the relevant sessions):**
  - Megascans are mostly paid on Fab since 2025.
  - USD Stage reload is a candidate alternative to FBX for iteration.
  - Epic's 5.8 Mac page lists Sonoma 14.5 as the minimum and Sequoia 15 as the newest supported macOS. This Mac runs macOS 26.5.2.
  - Coverage reports 5.8 as the last 5.x release before UE 6.

## Validation

- `python3 scripts/check_project.py`: see this session's final run in the PR. Document links in the new files are checked by it.
- Plan self-review against the blueprint checklist:
  - every session has a cold-start brief, dependencies, outputs, verification and exit criteria;
  - the dependency graph matches the tracker;
  - parallel sessions do not share binary files;
  - owner gates are explicit.
  A separate adversarial review by another agent was not run.
- Not run: any install, download or scan. Those happen in S01.

## Open questions

- Every S00 question is open: deliverables, accuracy scope for the engineers' sheets, finishes, site, storage, project location, budget and install approval.
- PR #1 (PIPE-001) is still open. S02 depends on it being merged.
- The page mapping of the S/E/P sheets and whether P-5…P-9 are pages or cross-references (S04).

## Next action

The owner reviews the plan and answers S00. Then an agent runs S00 to record the decisions, followed by S01 (tool vetting with install approval). The working copy is saved and no claim is held. The local Unreal project `ModelVIII/` remains untracked.
