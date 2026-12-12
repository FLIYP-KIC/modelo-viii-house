# Full-house build plan: Blender master → realistic cinematic Unreal house

Status: **accepted 2026-11-01**. **S00–S19 are done** (the last, S19's film, approved 2026-12-10, D068); **S20, final QA, delivery and handover, is in progress** (D069). The tracker below has each session's outcome and records. Author: Claude Code (Opus 5.5). This plan is the shared roadmap for every agent working on this repository. It does not replace AGENTS.md, which stays the canonical policy. Where they disagree, AGENTS.md wins, and the conflict should be fixed here.

## Goal

Bring the complete Modelo VIII house into Unreal Engine 5.8 at true 1:1 scale, matching the architect's and engineers' drawings. Present it as a convincing, physically lit, furnished house with:

- a cinematic video;
- a first-person walkthrough;
- a set of stills.

Two kinds of quality are tracked separately and must never be confused:

| Quality | What it means | How it is proven |
| --- | --- | --- |
| **Accuracy (1:1)** | Every visible element is where the drawings put it, at the drawn size, within the tolerances below. Conflicts are recorded, not hidden. | Scripted dimension checks against the drawings and the Blender master; per-session evidence files |
| **Realism (cinematic)** | Materials, light, context and camera work read as a real built house. | Owner review of stills and video against REALISM_BRIEF.md; visual QA checklist |

A beautiful render is not evidence of accuracy. An accurate model is not evidence of realism.

### Accuracy tolerances

| Element | Tolerance vs drawing | Notes |
| --- | --- | --- |
| Overall slab, floor and roof datums | ±0.5 cm | Already regression-checked (767.08 cm, 259.08 cm, 515.62 cm) |
| Walls, openings, stairs, fixed fixtures | ±1 cm where the drawing gives a dimension | Unannotated positions are scaled from the drawing at 18 PDF pt/ft (D002) and labelled `scaled` |
| Fixture facing | Exact direction per room (D003) | Checked from geometry, not names |
| Light fixtures and plumbing points | Position ±5 cm from E/P sheets | Those sheets are diagrammatic; label them `per E-x` or `per P-x` |
| Blender → Unreal transfer | ±0.5 cm per mesh bound | `scripts/unreal/pipe001_verify.py`, generalized in S08 |
| Virtual staging (furniture, decor, plants) | Not an accuracy claim | Always labelled `staging` |

## Starting point (verified 2026-11-01)

- Blender master `assets/models/Modelo-VIII-reviewed-v2.blend`, scene `Modelo VIII - Architectural Model`:
  - 445 objects: 427 meshes, 8 curves, 4 empties, 4 cameras and 2 lights.
  - About 40,100 evaluated triangles; 268 meshes carry Bevel modifiers.
  - 15 simple materials and no image textures.
  - 77 meshes have no UV map.
  - 381 meshes have a mesh-data name that differs from their object name, which Unreal would turn into unstable asset names.
  - Ten numbered collections from `01 Ground floor - slab and exterior walls` to `10 Presentation - ground and cameras`.
- Drawing PDF, 19 pages. Sheet labels found in its text: A-1…A-7 (architecture), S-1…S-4 (structural), E-1…E-3 (electrical and low voltage) and P-1…P-9 (plumbing; some labels may be cross-references). Titles include roof drainage, tile selection and planting. Only the A sheets have been used so far.
- PIPE-001: the powder room imports into UE 5.8.4 with exact bounds, 100 cm per metre and the expected Y flip (`exports/pipe001-powder-room/unreal-import-check.json`). Reimport is not yet proven.
- Hardware: M4 Mac mini, 16 GB (Epic's minimum; 32 GB recommended), macOS 26.5.2, UE 5.8.4, Xcode 26.1.1 and Metal toolchain, Blender 5.2.3 LTS.
- Unreal project: `unreal/ModelVIII/` since S02. Git tracks the .uproject and Config/; content is in iCloud archives (D013, docs/UNREAL_PROJECT.md).

## Phases and sessions

A **session** is one agent work period that ends in a reviewable pull request with the four handoff records (AGENTS.md). Each session file entry is self-contained: an agent can start it cold from the brief.

| # | Session | Phase | Depends on | Owner gate | Size | Status |
| --- | --- | --- | --- | --- | --- | --- |
| S00 | Owner decisions and scope lock | [0 Foundations](phase-0-foundations.md) | — | **Yes** | S | done (D010–D014) |
| S01 | Tool vetting and installation | 0 | S00 | Install approval | M | done (D015) |
| S02 | Unreal project baseline | 0 | S00, S01, PR #1 merged (done 2026-11-01) | — | M | done (project at unreal/ModelVIII; First Person pack; settings in docs/UNREAL_PROJECT.md; first iCloud archive recorded; PIPE-001 verify 6/6 after the move) |
| S03 | Finish PIPE-001 (stable names, reimport, collision) | 0 | S02 | — | M | done with exceptions (v3.1 powder room: stable names, edit and revert reimports 7/7 at 0.0 cm, overrides and mesh rules kept; door passage waits for the S12 pawn; Normals view not inspected) |
| S04 | Drawing register and RFI list | [1 Accuracy](phase-1-accuracy.md) | S00 | Architect answers (async) | M | done (RFI-001…010, OQ-1…4 open) |
| S05 | Room-by-room accuracy audit, part a (plan dimensions, openings, levels, presence) | 1 | S04 | — | L | done (95 ok / 8 wrong / 14 missing; docs/ACCURACY_FINDINGS.md) |
| S05b | Room audit, part b (A-5 details, elevation heights, visible structure, E/P/M positions, corner option) | 1 | S05 | — | M | done (166 checks: 123 ok / 24 wrong / 19 missing; F-14…F-21; 169 elements tabulated) |
| S06 | Blender v3 corrections and engineer-sheet elements | 1 | S05, S05b, RFI answers where needed | Review of changes | L | split into S06a and S06b (2026-11-01) |
| S06a | v3 master: architectural corrections F-01…F-06, F-14…F-22 | 1 | S05b | Review of changes | M | done (v3 room audit 156 ok / 1 wrong (RFI-003) / 12 missing (S06b, S16); master audit 25/25) |
| S06b | Engineer-sheet elements in v3 (element-positions.json: lights, devices, plumbing, A/C, roof drains) | 1 | S06a | Review of changes | M | done (169 elements placed, EP-01 ok; v3 room audit 169 ok / 1 wrong (RFI-003) / 1 missing (S16)) |
| S07 | Export-readiness pass (names, UVs, normals, materials) | 1 | S06b | — | M | split into S07a and S07b (2026-11-01) |
| S07a | v3.1: stable mesh names, UVs at 1 m, normals, thin walls, material map, Blender-side FBX vs USD test | 1 | S06b | — | M | done (391 renamed, 0 mismatches, 0 meshes without UVs; D018 provisional: FBX per collection) |
| S07b | Unreal-side FBX vs USD import and reimport test; confirm or revise D018 | 1 | S07a, Unreal editor running | — | S | done (D018 confirmed: FBX; reimport needs "Preserve Editor Changed Properties"; evidence/v3/unreal-format-test.json) |
| S08 | Full-house export, import and verification | [2 Import](phase-2-import.md) | S03, S07b | — | L | done (14 groups, 626 meshes in `L_House` and 14 sub-levels, D021; verify 18/18 at 0.0001 cm; IMPORT-001 fixed; porch-steps reimport and powder-room regression passed) |
| S09 | Full-house update loop proof and runbook | 2 | S08 | — | M | done (docs/UPDATE_RUNBOOK.md; the glass garage door, D022, as the real change; a move, reshape, delete and rename as the test; overrides survive with per-sub-level reimports, D021; final check 19/19) |
| S10 | Look-dev foundation (render settings, master materials, texture sourcing) | [3 Realism](phase-3-realism.md) | S08, S01 | — | L | done (D023, docs/LOOKDEV.md: 5 masters and 15 `proposed` instances from `unreal/lookdev/materials.json` on 628/629 slots; 4 Poly Haven CC0 sets; `L_LookDev`; 60 cm tile checked; verify 19/19; house 30.8–36.3 fps at 1920 × 956) |
| S11 | Living/kitchen reference room (LOOK-001) | 3 | S10 | **Look approval** | L | done 2026-11-11: the owner approved the look (D034) after steps 1–7 (D026–D034; the family room D032, fix F-31 D033); the door check left DOOR-001 open ([step 7](../sessions/2026-11-11-claude-s11-step7.md)); branch `agent/claude-s11-living-kitchen-2026-11-05`, PR #20 |
| S12 | Interior rollout (bathrooms, bedrooms, stairs, laundry) | 3 | S11 | — | L | **done** 2026-11-16, the looks approved by the owner ("Approve, concrete later", D039): step 1, the survey (F-42…F-48, RFI-017, RFI-018; [session](../sessions/2026-11-12-claude-s12-survey.md)); step 2 (D037, D038), built, reimported and approved 2026-11-13 ([session](../sessions/2026-11-12-claude-s12-step2.md)); steps 3 and 4, the looks and the room stills ([session](../sessions/2026-11-13-claude-s12-looks.md)); backup `ModelVIII-20261116T204744Z.zip`; PR #21 and PR #22 |
| S13 | Exterior envelope (facade, roof, glazing, carport) | 3 | S11 | — | L | **done** 2026-11-18, approved by the owner (D040–D042): [survey](../sessions/2026-11-17-claude-s13-survey.md), [rebuild](../sessions/2026-11-17-claude-s13-step2.md), [looks](../sessions/2026-11-17-claude-s13-looks.md), [stills](../sessions/2026-11-18-claude-s13-stills.md); PR #23 |
| S14 | Lighting design (sun/sky, E-sheet fixtures, exposure) | 3 | S12, S13 | Lighting review | M | **done 2026-11-26, lighting review approved (D043, D044)**: the survey and F-60 ([step 1](../sessions/2026-11-24-claude-s14-survey.md)), the looks and inside/outside exposure ([step 2](../sessions/2026-11-24-claude-s14-step2.md)), the brackets, leak pass, speed and review ([step 3](../sessions/2026-11-26-claude-s14-step3.md)); PR #24 |
| S15 | Site and landscape | 3 | S13 | — | M | **done** (2026-12-02, D045–D048; [step 3](../sessions/2026-12-01-claude-s15-step3.md), [step 4](../sessions/2026-12-01-claude-s15-step4.md)): the site survey ([step 1](../sessions/2026-11-27-claude-s15-survey.md)); the ground, paving and walls, D045 ([step 2](../sessions/2026-11-27-claude-s15-step2.md)); the look fixes, D049 ([session](../sessions/2026-12-02-claude-s15-look-fixes.md)); PR #25, merged 2026-12-03 (`cb68ba5`) |
| S16 | Furnishing and virtual staging | 3 | S12 | Staging approval | L | **done** (2026-12-06, the staging approved, D057): step 1, the survey, done 2026-12-03 ([session](../sessions/2026-12-03-claude-s16-survey.md)); its six-step list approved (D050); step 2, the staging brief with scaled plans, written 2026-12-03 ([session](../sessions/2026-12-03-claude-s16-step2.md)), approved with wall art added (D051); the wall art's nine paintings and places drawn and checked 2026-12-04 ([session](../sessions/2026-12-04-claude-s16-art.md)), approved and downloaded 2026-12-05 (D052, [session](../sessions/2026-12-05-claude-s16-art-download.md)); the two round plates kept round in round mat windows (D053); step 3, the appliances, done 2026-12-05 in Blender and Unreal and approved (D054, [session](../sessions/2026-12-05-claude-s16-step3.md): room audits 287 ok / 1 wrong (RFI-003), PR-09 ok; house check 19/19); step 4, the upper floor's furniture and the nine paintings, built by script and placed in `staging.json`, tested offline and approved 2026-12-05 (D055, [session](../sessions/2026-12-05-claude-s16-step4.md)); step 5, the pieces and paintings in Unreal, done and approved 2026-12-06 (D056, [session](../sessions/2026-12-06-claude-s16-step5.md): 78 staging pieces placed, house check 19/19, 22 pictures); step 6, the final stills in `day` and `day-lights-on`, the checklist, memory (11 GB) and frame rates, and the owner's staging approval, 2026-12-06 (D057, [session](../sessions/2026-12-06-claude-s16-step6.md)); milestone backup `ModelVIII-20261206T184919Z.zip`; PR #26 merged 2026-12-06 |
| S17 | Interactive walkthrough (TOUR-001) | [4 Cinematic](phase-4-cinematic.md) | S14, S16 | — | M | **done** (2026-12-07, approved by the owner, D060): the survey ([step 1](../sessions/2026-12-06-claude-s17-survey.md)), the list (D058), the walker ([step 2](../sessions/2026-12-07-claude-s17-step2.md)), furniture collision ([step 3](../sessions/2026-12-07-claude-s17-step3.md)), the sweep and D059 ([step 4](../sessions/2026-12-07-claude-s17-step4.md)), the owner's walk ([step 5](../sessions/2026-12-07-claude-s17-step5.md)), the capture and backup `ModelVIII-20261207T203726Z.zip` ([step 6](../sessions/2026-12-07-claude-s17-step6.md)) |
| S18 | Shot list and storyboard | 4 | S14, S15, S16 | **Storyboard approval** | S | **done** (2026-12-08, D064): the shot list ([CINEMATIC_PLAN.md](../CINEMATIC_PLAN.md)), 30 fps and one golden hour (D061, D062), the storyboard rendered in Unreal and four shots reframed (D063; [sheets](../../evidence/v3/s18-step3/s18-storyboard-1.jpg), [session](../sessions/2026-12-07-claude-s18-step3.md)); backup `ModelVIII-20261208T163559Z.zip` |
| S19 | Sequencer and Movie Render Queue production (TOUR-002) | 4 | S18 | Cut review | L | **done** (2026-12-10, D068): the fixes before filming (D066), a draft cut (D067), the final render of 2,580 frames and 11 stills, and the 91 s film fully decoded ([validation](../../evidence/v3/video-validation.json), [session](../sessions/2026-12-10-claude-s19-step6.md)); the owner approved the film; backup `ModelVIII-20261210T140513Z.zip` |
| S20 | Final QA, delivery and handover | 4 | S17, S19 | **Acceptance** | M | in progress: step 1, the survey, done 2026-12-10 ([session](../sessions/2026-12-10-claude-s20-survey.md)); its six-step list approved (D069); step 2, the offline checks, done ([session](../sessions/2026-12-10-claude-s20-step2.md), [release checks](../../evidence/release-2026-12/release-checks.json)); step 3, the restore test, passed: 19/19 in the restored copy, Play works ([session](../sessions/2026-12-10-claude-s20-step3.md)); step 4, the records and the accuracy statement, done ([session](../sessions/2026-12-10-claude-s20-step4.md)); step 5, the delivery folder, done 2026-12-12 ([session](../sessions/2026-12-12-claude-s20-step5.md), [summary](../DELIVERY.md)); the film made again without its white spots and with OpenStreetMap's credit, and the draft film added, at the owner's request ([session](../sessions/2026-12-12-claude-s20-film-v2.md)); step 6, the owner's acceptance, next; branch `agent/claude-s20-handover-2026-12-10` |

Size is a rough complexity guide (S ≈ one short session, L may need splitting under the mutation rules below), not a time promise.

### Dependency graph and parallel work

```mermaid
flowchart LR
  S00 --> S01 --> S02 --> S03 --> S08
  S00 --> S04 --> S05 --> S05b --> S06a --> S06b --> S07a --> S07b --> S08
  S08 --> S09
  S08 --> S10
  S01 --> S10
  S10 --> S11
  S11 --> S12
  S11 --> S13
  S12 --> S14
  S13 --> S14
  S13 --> S15
  S12 --> S16
  S14 --> S17
  S16 --> S17
  S14 --> S18
  S15 --> S18
  S16 --> S18
  S18 --> S19
  S17 --> S20
  S19 --> S20
```

Parallel tracks are safe only when they touch different files:

- **Tooling (S01–S03)** and **drawing review (S04–S05)** share no files.
- **S12** and **S13** can overlap only if they use separate sub-levels or level instances. Two agents must never write the same .umap, .uasset or .blend at once (AGENTS.md, docs/WORK_IN_PROGRESS.md).

## Main risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| 16 GB unified memory (Epic minimum; 32 GB recommended) | Editor slowdowns or crashes once textures, foliage and furniture load; slow final renders | 2K textures by default, sub-levels, measure memory and fps each realism session; S00 decides whether a bigger machine or render service is allowed |
| macOS 26 is newer than the newest macOS Epic lists for 5.8 (Sequoia 15 at last check) | Unsupported-OS bugs | Keep UE pinned at 5.8.4, record any OS-specific bug with its workaround, and avoid OS upgrades mid-build without a test |
| UE 5.8 is reported as the last 5.x release before UE 6 | Upgrade pressure mid-project | Pin the version in project.json; upgrade only as a planned, tested session |
| Experimental features on Mac (MCP server, hardware RT, MegaLights) | Breakage between versions | Use software Lumen (D008); keep a fallback to console `py` scripts if MCP fails |
| Drawing conflicts (DRAW-001..004 and new RFIs) | The "1:1" claim cannot be complete while they are open | Label `provisional`, keep RFIs open and visible; never resolve them silently |
| Asset licences (Megascans mostly paid after 2024) | Legal exposure or surprise cost | Register every asset; CC0 first; paid items only with S00 budget approval |
| Third-party tool compromise | Data or credential loss | docs/TOOLING_SECURITY.md before every install; pinned versions; re-review on update |
| Two agents editing one binary | Lost work (binaries cannot be merged) | docs/WORK_IN_PROGRESS.md claims; separate sub-levels for parallel sessions |
| Unreal content size vs Git | Repository bloat or lost work | STORE-001 decided in S00 before any .uasset is shared |

## Invariants: check at the end of every session

1. `python3 scripts/check_project.py` passes, and so does the PR continuity check (`--base origin/main --head HEAD`).
2. The v2 master and any earlier revision are never edited in place. Geometry changes go into a new revision file named in project.json.
3. Blender owns geometry (D004). No architectural geometry is created or reshaped in Unreal. Staging props and landscape are the exception.
4. 1 m = 100 cm, slab 767.08 cm, datums 0 / 259.08 / 515.62 cm, toilet facings per MODEL_REFERENCE.md. Unreal shows Blender +Y as −Y.
5. Every external tool, plugin, skill or asset passed docs/TOOLING_SECURITY.md and is in its register before use.
6. No secrets, tokens or machine MCP configs in Git. Unreal generated folders stay ignored.
7. STATUS, HANDOFF, CHANGELOG and a dated session record are updated, and this plan's tracker row is updated.
8. Claims use the AGENTS.md labels: `verified against source`, `owner confirmed`, `provisional`, `inferred`, `not checked`, `blocked`.

## How an agent picks up a session

1. Follow AGENTS.md "Start every work session". Then open this file and the phase file for the session.
2. Confirm every "Depends on" session is `done` in the tracker and its PR is merged. If not, stop and report.
3. Claim binaries in docs/WORK_IN_PROGRESS.md and create branch `agent/<agent>-<sNN-short-task>-<date>`.
4. Work only the session's tasks. List anything else as a follow-up in the session record.
5. Meet the exit criteria, run the invariants and set the tracker status to `done` (or `blocked` with a reason). Open the PR.

## Changing this plan

The plan will change as evidence arrives. Allowed changes:

- **Split** a session into `S12a`/`S12b`.
- **Insert** a session (`S08.5`).
- **Skip** a session, with the reason.
- **Reorder** sessions, keeping dependencies true.
- **Abandon** a session, with the reason.

Record every change in the log below, and in docs/DECISIONS.md when it changes scope, deliverables or quality bars. Never delete a session row; mark it `skipped` or `abandoned`.

| Date | Change | Reason | By |
| --- | --- | --- | --- |
| 2026-11-01 | Plan created | Owner request for a complete, multi-agent build plan | Claude Code |
| 2026-11-01 | S00 done. Scope set: video, walkthrough and stills at 1080p, about 90 s, music only; E/P/S sheets in scope; tile sheet plus proposed finishes; illustrative site; Git for config with Unreal content in iCloud archives; free/CC0 budget; S01 tools approved for vetting. No sessions skipped; S17's packaged-app step is not needed (D010) | Owner answers (D010–D014) | Claude Code |
| 2026-11-01 | S01 done: the Epic plugin and engine MCP are installed least-privilege (EditorToolset only, port 8100), the Blender MCP is hardened, and the offline scanner replaces Snyk | Reviews and owner approvals (D015) | Claude Code |
| 2026-11-01 | S04 done: 19-page register; RFI-001…010 and OQ-1…4. M-1 (A/C) found outside D011's list; D016 clarifies the finish source | Full drawing read | Claude Code |
| 2026-11-01 | S05 split: part a done (117 checks; findings F-01…F-13, RFI-011). **S05b inserted** for the A-5 details, elevation heights, structure, E/P/M positions and corner-option comparison; S06 now depends on S05b | The plan dimensions were audited fully; the remaining items need detail-sheet reading | Claude Code |
| 2026-11-01 | S05b done: 49 checks added (findings F-14…F-21; RFI-012 and RFI-013) and 169 E/P/M/roof-drainage elements tabulated for S06. Remaining `not_checked` items each carry a reason (RFI-002/003/005, S-3 beams, E-3 notes) | Detail sheets read; S06 has its fix list | Claude Code |
| 2026-11-01 | S06 split into S06a (architectural corrections, done: v3 built by `scripts/run_build_v3.py`, 33 checks fixed, F-22 found and fixed) and S06b (placing the 169 tabulated engineer-sheet elements); S07 now depends on S06b | Corrections and element placement are separate reviews of the same binary | Claude Code |
| 2026-11-01 | S06b done: the 169 tabulated elements are placed in v3 by `scripts/place_elements.py` within the v3 build, with a ±5 cm position check (EP-01). F-23 (porch canopy, A-2) was found and fixed | E-1's porch light had no ceiling | Claude Code |
| 2026-11-01 | PR #1–#9 merged at the owner's request. S07 split into S07a (done: v3.1 export-ready by `run_build_v3.py --stage export`; D018 provisional) and S07b (Unreal-side format test); S08 now depends on S07b | The Unreal editor was not running, so only the Blender side of the FBX/USD test could run | Claude Code |
| 2026-11-02 | S07b done: D018 confirmed (FBX per collection). Conditions for S08: the "Preserve Editor Changed Properties" reimport strategy, reimport through the SceneImport asset, evaluated meshes under object names, collision | Unreal test on 92 meshes: the default strategy ignored Blender moves; USD merged everything into one actor, so no Unreal-side edit could be made, and its reimport added assets | Claude Code |
| 2026-11-02 | S02 done: project at `unreal/ModelVIII`, First Person pack, settings recorded (docs/UNREAL_PROJECT.md), iCloud archive routine with a tested restore. Auto exposure off and the TAA/TSR comparison move to S09 | Turning auto exposure off before any level has a post-process volume renders every level white | Claude Code |
| 2026-11-02 | S03 done: the reimport loop works on the v3.1 powder room (a fresh import, because the v2 import used unstable names and the default reimport strategy). Collision rules are set on meshes. Door 7 is narrower than the template characters, so the walkthrough pawn size goes to S12 (TOUR-001) | The S03 plan predates S07b's reimport-strategy finding | Claude Code |
| 2026-11-05 | S11 scope: a few `staging` pieces in the living, dining and kitchen, placed before the light (D025); S16 keeps or replaces them and still owns the whole-house staging | Owner choice: judge the look on a lightly furnished room, not an empty one | Claude Code |

## Related documents

- [Tool and download security](../TOOLING_SECURITY.md)
- [Blender → Unreal guide](../BLENDER_TO_UNREAL.md)
- [Realism brief](../REALISM_BRIEF.md)
- [Model reference](../MODEL_REFERENCE.md)
- [Validation](../VALIDATION.md)
- [Backlog](../BACKLOG.md)
- [Decisions](../DECISIONS.md)
