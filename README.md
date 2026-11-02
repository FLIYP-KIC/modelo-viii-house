# Modelo VIII house

An editable Blender house reconstructed from the owner's architectural drawings, with a reviewed second iteration and a staged marketing walkthrough. The next goal is a reliable Blender → Unreal Engine 5 workflow and a convincing, furnished presentation.

**Start here:** [shared agent instructions](AGENTS.md) · [current status](docs/STATUS.md) · [next-agent handoff](docs/HANDOFF.md) · [open questions](docs/BACKLOG.md).

![Revision 2 bathroom review](assets/previews/bathroom-review-v2.png)

## Open the current work

| File | Purpose |
| --- | --- |
| [Reviewed v3.1 house](assets/models/Modelo-VIII-reviewed-v3.1.blend) | Canonical architectural geometry, export-ready (S07a: stable mesh names, UVs, normals); rebuild it with `scripts/run_build_v3.py`, never hand-edit |
| [Reviewed v3 house](assets/models/Modelo-VIII-reviewed-v3.blend) | v3 build output (S06a corrections, S06b engineer-sheet elements), the input to v3.1 |
| [Reviewed v2 house](assets/models/Modelo-VIII-reviewed-v2.blend) | Previous master, kept unchanged as the v3 build input |
| [Staged v2 tour](assets/models/Modelo-VIII-marketing-tour-v2.blend) | Presentation checkpoint; includes the `Marketing Walkthrough` scene. Stale: it predates the v3 corrections |
| [Walkthrough v2](assets/video/Modelo-VIII-walkthrough-v2.mp4) | Existing 60-second, 720p marketing concept |
| [Original drawing PDF](assets/plans/Modelo%20VIII%20PDF%20-%20Santa%20Isabel.pdf) | Immutable source; 19 pages |
| [Ground floor](assets/previews/house-ground-floor-v3.png) / [upper floor](assets/previews/house-upper-floor-v3.png) | v3 review previews ([v2 ground](assets/previews/house-ground-floor-v2.png), [v2 upper](assets/previews/house-upper-floor-v2.png)) |

The PDF filename says **Santa Isabel**; its title blocks say **Montecentro, Carolina, September 2024**. The owner explicitly confirmed this design. This does not establish the actual site's address or orientation.

## Continue with any agent

Clone this **private** repository using an account with access, open the repository folder in your agent, and paste:

> Read AGENTS.md, README.md, docs/STATUS.md, docs/HANDOFF.md, docs/DECISIONS.md and docs/BACKLOG.md before changing anything. Inspect the current Git branch, worktree and remote changes. Summarize the current model, unresolved questions and next task. Follow the repository's update and validation process, and leave a dated session record and a complete handoff when finished. My task is: [describe the work].

Provider entry files are included for Claude Code, Gemini CLI, GitHub Copilot, Cursor and Windsurf. They point to the same shared rules. Instruction discovery varies by product and settings: **no file automatically grants another agent GitHub access, Blender control or access to private chat history**. For an agent without repository access, supply the start documents and relevant assets manually. [Agent onboarding and access](docs/AGENT_ONBOARDING.md).

## Quick verification

Python 3.11+; the repository checks use only its standard library:

```sh
python3 scripts/check_project.py
```

With Blender installed, inspect the canonical model without saving or changing it:

```sh
python3 scripts/run_blender_audit.py
```

On other operating systems, set `BLENDER_BIN` to the Blender executable. The audit writes a local report under ignored `work/`; it does not overwrite a model. [Validation and evidence](docs/VALIDATION.md).

## Working agreement

Use a branch and pull request for subsequent shared updates. Record what changed, why, the drawing reference, checks performed, remaining uncertainty and the exact next action. Keep one active writer per Blender/Unreal binary file. Update status, handoff, changelog and a dated session record together. CI checks those records on pull requests and verifies registered asset checksums; it does not certify the building or enforce every instruction. [Contribution process](CONTRIBUTING.md).

## What is established and what is next

Revision 2 corrected toilet directions, missing fixtures, bathroom details and kitchen/laundry placement. Floor levels, slab width and window module counts were checked. Several drawing conflicts remain unresolved; this is an architectural visualization, not a certified construction/BIM model. Finishes, furniture and site context are provisional.

The powder room has been imported into Unreal 5.8.4 at verified scale and orientation; reimport is not yet proven, and no Unreal project is committed. The whole build now follows the [full-house build plan](docs/build-plan/README.md): 21 sessions from owner decisions to final cinematic delivery. Every new tool or download passes the [tool security gate](docs/TOOLING_SECURITY.md) first. [Ordered Unreal setup guide](docs/BLENDER_TO_UNREAL.md) · [realism brief](docs/REALISM_BRIEF.md).

Original scripts and v1 deliverables are preserved under `archive/`. Those scripts are historical session snippets with machine-specific paths and execution-state dependencies; they are not a supported one-command rebuild. [Archive notes](archive/README.md).

Project files remain private. No open-source license or permission to redistribute the supplied drawings is granted. [Source and asset rights](docs/SOURCES_AND_RIGHTS.md).
