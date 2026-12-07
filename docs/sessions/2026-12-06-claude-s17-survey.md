# Session: S17 step 1, the walkthrough survey

## Identity

- Date/time/timezone: 2026-12-06 from about 15:40 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Shell, Git and Python 3 only; Blender and Unreal were not
  opened. Unreal's content folder in the main checkout was only listed, not opened.
- Human request and authorized scope: "create a prompt to start S17 and let's start that next step". So: write the
  start prompt for S17 (below, kept here so the next agent can reuse it), then step 1, read-only, as S12–S16 began:
  what the plan's S17 asks for, what the project already has, what blocks a walk through every room, and a proposed
  step list for the owner's approval. Nothing is built, changed or opened in Unreal before that approval.
- Branch and starting commit: `agent/claude-s17-walkthrough-2026-12-06` from `main` at `a0f56ba` (PR #26's merge), in
  the worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`.
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Changes

- Wrote the S17 start prompt (below) and this survey. Updated STATUS.md, HANDOFF.md, CHANGELOG.md, BACKLOG.md
  (TOUR-001 in progress) and the build-plan tracker (S17 in progress). No script, model or Unreal content changed.

### The S17 start prompt

> Start S17, the interactive walkthrough (TOUR-001), in docs/build-plan/phase-4-cinematic.md. Read AGENTS.md, README.md,
> docs/STATUS.md, docs/HANDOFF.md, docs/DECISIONS.md and docs/BACKLOG.md first; S14 (lighting) and S16 (staging) are
> done, so S17's dependencies are met. Work on a new branch from `main`. Step 1 is read-only, as S12–S16 began: survey
> what the project already has for a first-person walk (the First Person pack from S02, the PlayerStart from S08, the
> collision rules in `apply_mesh_rules.py` and D019, Door 7's 63.1 cm opening and the 34 cm capsule from S03, the 15
> stair risers, the staged furniture's collision), list every room that must be reachable, name what is unknown until
> Unreal is open, and propose a short step list with defaults for the owner's choices (pawn width, doors, eye height,
> walking speed, furniture collision). Write the session record, update STATUS, HANDOFF, CHANGELOG and the plan's
> tracker, open a draft PR, and ask the owner to approve the list in plain words. Do not open Unreal, build or download
> anything before that approval; fix collision on collision primitives only, never by moving architecture (a Blender
> fix goes through UPDATE_RUNBOOK.md); D010 keeps the walkthrough in the editor, with no packaged app.

## Where the project stood

- `main` = `a0f56ba`: S16 is done and merged (D057). Unreal is closed in the `day` look; the last verified backup is the
  milestone `ModelVIII-20261206T184919Z.zip`. No claim is held.
- Open owner choices carried over: LOOK-003, LOOK-006, PERF-001 (13.6–24.5 fps with every light on). None blocks S17,
  but PERF-001 matters to a walk with the lights on (see "Speed" below).

## What the plan asks for

S17's tasks (phase-4-cinematic.md): a player start at the entry; an eye height of about 160–165 cm, a realistic walking
speed and a capsule that fits the real door openings (A-6); walk every room with Play and record blocked doorways, the
stairs, snagging on furniture and the camera clipping through walls; fix collision on collision primitives only; no
packaged app (D010); a short capture for evidence. Verification: every room on the room list is reachable, with the
room/result table in the session record. Exit: TOUR-001 done.

## What the project already has

| Item | What is known | Source | State |
| --- | --- | --- | --- |
| First Person pack | `Content/FirstPerson/Blueprints/` holds `BP_FirstPersonCharacter`, `BP_FirstPersonGameMode`, `BP_FirstPersonPlayerController` and `BP_FirstPersonCameraManager` (listed today in the main checkout) | S02 | verified (listing) |
| Default game mode | `Config/DefaultEngine.ini` sets the **Third Person** game mode and map (`BP_ThirdPersonGameMode`, `Lvl_ThirdPerson`) as the project's defaults. Whether `L_House` overrides it in its World Settings cannot be read outside Unreal | read today | **unknown until Unreal is open** |
| Capsule sizes | First Person: radius 34 cm, half-height 96 cm. Third Person: radius 35 cm, half-height 90 cm | S03 session | verified in S03 |
| Narrowest door | Door 7 (half bath): 63.1 cm clear. A 34 cm capsule is 68 cm wide, so it cannot pass; a radius of about 28 cm (56 cm wide) can, with about 3.5 cm each side | S03, TOUR-001 | verified in S03; the other doors not measured one by one |
| Door leaves | The 13 hinged leaves and their handles have no collision (D019, provisional), so the walker passes through closed doors | `apply_mesh_rules.py`, D019 | in force |
| Exterior and glass doors | Doors 1–3 (entrance, rear glazing, carport entrance) and the glass closet doors (Closets 8 and 9) have no "door leaf" mesh and stay **solid**: the walk is inside the house unless the owner wants the entrance passable | D019 addendum | in force |
| PlayerStart | One PlayerStart 1 m inside Door 1 in `L_House` | S08, `import_house.py` | verified in S08 |
| Walls, floors, stairs | Exact-shape collision ("complex as simple") on every house mesh; the owner's Play test in S08 found floors, walls and stairs working, doorways not checked one by one | S08 | partly checked |
| Stairs | 15 equal risers over 8'-6" (2.591 m): about 17.3 cm each, well under Unreal's default step height of 45 cm. DRAW-002's conflict (the drawn riser count) stays open | MODEL_REFERENCE.md, DRAW-002 | inferred; walk it |
| Site | The ground and street have walkable exact-shape collision (S15); plants have none (D047) | S15 | in force |
| Staged furniture | `staging_place.py` sets no collision rule on furniture (only `"collision": false` for plants, and staging.json has no such flag). The house meshes' notes say Interchange imported them with no simple collision at all, so the 78 staged pieces probably block nothing: the walker may pass through beds and sofas | `staging_place.py`, `apply_mesh_rules.py` | **inferred; check in Unreal** |
| Walking speed | Not set by the project; the template's speed is far above a person's 1.2–1.4 m/s | — | to read in Unreal |
| Eye height | Not set by the project; the plan asks for 160–165 cm | — | to read in Unreal |
| Speed (frame rate) | Daylight 25.3–33.2 fps, lights on 13.6–24.5 fps (S16 step 6). A walk with the lights on will feel slow in places (PERF-001) | S16 step 6 | measured |

## The room list to walk

From the room audit's areas (`evidence/v3/room-audit-v3.1.json`, numbered as the drawings number them):

| Floor | Rooms |
| --- | --- |
| Ground | Porch (1, outside Door 1), living room (2), dining room (3), family room (4), kitchen (5), half bath (6), storage closet (8, through Door 4), ground-floor hall (by Door 3), stair (17) |
| Outside | Carport (7, behind Door 3), rear terrace (behind Door 2) — not reachable from inside while Doors 1–3 stay solid |
| Upper | Hall (18), bedroom 1 (9), bedroom 2 (10) and its walk-in closet (13), bedroom 3 (11) and its walk-in closet (13), master bedroom (12), master walk-in closet, master bathroom (16) and WC, bathroom (15), laundry (14), closet (19), linen closet (20) |

Two closets have glass doors with no "door leaf" mesh (Closet 8 and Closet 9 in D019's door list), which stay solid: "reachable" there means seen through their doors.

## What blocks a full walk today

1. **The pawn is too wide** for Door 7 and probably tight for other 2'-0" and 2'-4" openings.
2. **Which character Play uses** is unknown: the project default is Third Person.
3. **Furniture probably has no collision** (inferred), so the walk would pass through it rather than snag on it.
4. **The outside is shut** by the solid Doors 1–3; the plan's "player start at the entry" is met inside Door 1.

## Proposed step list (for the owner's approval)

Defaults are in bold; each is an owner choice.

1. **This survey** (done).
2. **A walkthrough character, made by script and checked by read-back.** A new `BP_Walker` (a child of the First Person
   character) with a **28 cm capsule radius**, an **eye height of 162 cm**, a **walking speed of 1.4 m/s** (a brisk
   adult walk; no run key) and the arms hidden; a `GM_Walkthrough` game mode set on `L_House` only. The PlayerStart
   stays **1 m inside Door 1**, facing in. Exterior doors stay **solid** (D019). Unreal claimed, one `py` line at a time,
   backed up after.
3. **Furniture collision.** Staged furniture gets **simple box collision** (beds, sofas, tables, cabinets, the island
   stools) so the walker stops at it; rugs, paintings, towels and small items stay **without collision** so feet do
   not catch on them. Checked by a report, not by eye.
4. **An automatic reachability check before anyone walks.** A read-only script sweeps the walker's capsule from each
   room's middle through each doorway and up the stairs, and writes a room/door table: passes, blocked (and by which
   mesh), or tight. It changes nothing; it finds the problems so the Play walk confirms rather than discovers.
5. **The owner's Play walk** of every room on the list (WASD and mouse), with the room/result table filled in: blocked
   doorways, the stairs, snagging and camera clipping. Fixes on collision primitives only; anything in the
   architecture goes to Blender through UPDATE_RUNBOOK.md.
6. **Evidence and close.** A short screen capture of the walk, TOUR-001 marked done, a milestone backup and the owner's
   approval.

## Evidence

- The First Person pack's Blueprints, listed in the main checkout's `unreal/ModelVIII/Content/FirstPerson/Blueprints/`.
- `unreal/ModelVIII/Config/DefaultEngine.ini` (the Third Person defaults), `scripts/unreal/apply_mesh_rules.py`,
  `scripts/unreal/staging_place.py`, `unreal/staging/staging.json` (no `collision` flag), the S03 session (Door 7, the
  capsules) and `evidence/v3/room-audit-v3.1.json` (the room list).

## Validation

- `python3 scripts/check_project.py`: PASS (repository files, asset hashes, Python syntax, document links). The first CI
  run failed the PR continuity check because this record lacked its required section headings; fixed in the next commit.
- Not run: Blender, Unreal, any Play session. Every Unreal-side fact above marked "unknown" or "inferred" waits for
  step 2.

## Open questions

- The furniture's missing collision is inferred from the scripts, not seen in Unreal.
- Door clear widths other than Door 7's were not measured for this survey; step 4's sweep measures them all.
- DRAW-002 (the stair's drawn riser count) and RFI-011 (the laundry door's size) stay open.

## Next action

The owner approves the step list (or changes a default). Then step 2, which needs Unreal and a claim.
