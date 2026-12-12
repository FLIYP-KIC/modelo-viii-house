# Modelo VIII house

An editable Blender house reconstructed from the owner's architectural drawings, brought into Unreal Engine 5.8 at true 1:1 scale and presented as a lit, furnished house: a first-person walkthrough, a 91-second film and 11 stills (plan sessions S00–S19, done). S20, the final checks and handover, is in progress.

**Start here:** [shared agent instructions](AGENTS.md) · [current status](docs/STATUS.md) · [next-agent handoff](docs/HANDOFF.md) · [open questions](docs/BACKLOG.md).

![Revision 2 bathroom review](assets/previews/bathroom-review-v2.png)

## Open the current work

| File | Purpose |
| --- | --- |
| [Reviewed v3.1 house](assets/models/Modelo-VIII-reviewed-v3.1.blend) | Canonical architectural geometry, export-ready (S07a: stable mesh names, UVs, normals); rebuild it with `scripts/run_build_v3.py`, never hand-edit |
| [Reviewed v3 house](assets/models/Modelo-VIII-reviewed-v3.blend) | v3 build output (S06a corrections, S06b engineer-sheet elements), the input to v3.1 |
| [Reviewed v2 house](assets/models/Modelo-VIII-reviewed-v2.blend) | Previous master, kept unchanged as the v3 build input |
| [Staged v2 tour](assets/models/Modelo-VIII-marketing-tour-v2.blend) | Earlier Blender presentation checkpoint with the `Marketing Walkthrough` scene; superseded by the Unreal house. Stale: it predates the v3 corrections |
| The Unreal house (`unreal/ModelVIII/`) | The house in Unreal 5.8.4 with its looks, lights, site, staging, walkthrough and film cameras. Git holds its settings; its content is in dated iCloud backups (D013). [How to open it and walk it](docs/UNREAL_PROJECT.md#how-to-open-the-house-and-walk-it) |
| The film (S19) | 91 s, 1920×1080, 30 fps, at golden hour, with an original score; approved by the owner (D068). In iCloud Drive, `Modelo VIII Unreal archives/renders/2026-12-10-s19/`, with the 11 stills; not in Git. [Small proxy](evidence/v3/s19-step6/s19-step6-final-proxy.mp4) · [hashes](evidence/release-2026-12/release-checks.json). A [new version](evidence/release-2026-12/film-s20/film-s20.json) without its white spots, crediting OpenStreetMap, waits for the owner to watch it |
| [The delivery](docs/DELIVERY.md) | The folder to hand over, in iCloud Drive, `Modelo VIII Unreal archives/delivery/2026-12-release/`: the film and its draft, the stills, a recorded walk and a one-page summary, with the credits to publish with them |
| [Walkthrough v2](assets/video/Modelo-VIII-walkthrough-v2.mp4) | Superseded by the film: the 60-second, 720p concept from revision 2 |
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

The house is built to the drawings and checked against them: 287 of 288 room checks agree, and the one that does not (the carport opening's height) waits on the architect. 19 of the 20 questions to the architect are open; until each is answered the model uses a written default. The finishes are the owner's approved looks, not specified products; the lot and its surroundings come from public maps, not a survey; the furniture, appliances and art are virtual staging. This is an architectural visualization, not a certified construction or BIM model. [What is checked and what is not](docs/STATUS.md#release-2026-12-what-is-checked-and-what-is-not).

The build followed the [full-house build plan](docs/build-plan/README.md): 21 sessions from the owner's decisions to the final film; S00–S19 are done and S20, the final checks and handover, is in progress. What could come next is in [next improvements](docs/BACKLOG.md#next-improvements). Every new tool or download passes the [tool security gate](docs/TOOLING_SECURITY.md) first. [Ordered Unreal setup guide](docs/BLENDER_TO_UNREAL.md) · [realism brief](docs/REALISM_BRIEF.md).

Original scripts and v1 deliverables are preserved under `archive/`. Those scripts are historical session snippets with machine-specific paths and execution-state dependencies; they are not a supported one-command rebuild. [Archive notes](archive/README.md).

Project files remain private. No open-source license or permission to redistribute the supplied drawings is granted. [Source and asset rights](docs/SOURCES_AND_RIGHTS.md).
