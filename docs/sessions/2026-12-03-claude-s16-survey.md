# Session: S16 step 1, the furnishing survey

## Identity

- Date/time/timezone: 2026-12-03 from 18:47 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), started from the S15 session to begin S16. Python 3 and `curl`
  only; Blender and Unreal were not opened.
- Human request and authorized scope: start S16 (furnishing and virtual staging). First re-ask the owner the open
  street-lights question from S15 step 4 with the right figure, and correct the notes that still called PR #25 a
  draft. Then step 1, read-only, as S12–S15 began: what the plan's S16 asks for, the backlog items assigned to it, a
  proposed step list for the owner's approval. Nothing is built, downloaded or opened in Unreal before that approval.
- Branch and starting commit: `agent/claude-s16-furnishing-2026-12-03` from `main` at `cb68ba5` (PR #25's merge), in
  the worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`; draft PR #26, Auto-fix on.
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Where the project stood

- `main` = `cb68ba5`: the owner merged PR #25 (S15 and its look fixes, D045–D049) on 2026-12-03. STATUS, HANDOFF and
  the build-plan tracker still called it a draft that "merges when the owner chooses"; this change corrects them.
- Unreal is closed, in the `day` look. `archive_unreal.py --status` in the main checkout: "ModelVIII is unchanged since
  the last archive, ModelVIII-20261203T222742Z.zip" (a milestone, recorded on `main`).
- Unreal's SceneImport assets read the FBX files of the S15 worktree `.claude/worktrees/s12-interior-looks-19759c`
  (since S13 step 2). Keep it until S16's first reimport, which starts with the no-change test
  (`import_house.py --reimport --only 10`) from this worktree.
- Staged today, all approved: the living, dining and kitchen (S11, D028: 20 pieces) and the family room (D032: 9
  pieces), in `L_House_Staging` from `unreal/staging/staging.json`. The upper floor has no furniture; S12's approval
  noted that its rooms "are empty and read very white" (LOOKDEV.md).

## Changes

### The street lights (a note under D048)

The owner kept the three 5,000 lm street lights in S15 step 3 after being told they barely brighten the road. That was
wrong (S15 step 4, Corrections item 2): at twilight the asphalt under the near light reads 56 of 255 (red) against 20–23
away from it. The owner was shown the crop
([twilight-road-under-the-light.jpg](../../evidence/unreal/2026-12-01-s15-stills/twilight-road-under-the-light.jpg))
and asked, with four buttons: keep as built, dimmer (about 3,000 lm), brighter (about 8,000 lm) or off.

**Answer: "Keep as built".** The three cobra heads stay at 5,000 lm, lit only in `twilight`. `lighting.json`
`site_fixtures` is unchanged; nothing changes in Unreal. Recorded as a note under D048 in DECISIONS.md.

### The merged-PR notes

STATUS, HANDOFF, CHANGELOG, the build-plan tracker (S15's row: merged; S16's row: in progress) and `project.json`
(`next_milestone`, which still listed LOOK-004 and LOOK-005 as open; `status_updated`) now say PR #25 was merged on
2026-12-03 as `cb68ba5`, after D049.

### The survey (this record)

No geometry, no Unreal content, no lighting or staging data changed. This record holds the survey and the proposed
step list; STATUS, HANDOFF, CHANGELOG and the tracker point to it.

## Method

- **The plan:** `docs/build-plan/phase-3-realism.md`, S16 (four tasks: a staging brief per room for the owner's
  approval; sourcing through the asset vetting with a 1 m size check; placement that respects door swings and
  walkways, nothing floating or intersecting; stills per room and the checklist; gate: the owner's staging approval).
- **What is assigned to S16:** every mention of S16 in the decisions, backlog, findings, look-dev rules, sessions and
  scripts (`grep`), read in place: D017 (OQ-3), D025, D028, D032, F-08/PR-09, ACC-001, LOOKDEV.md's notes, the S11
  and S12 records.
- **The rooms:** clear sizes from `evidence/v3/room-expectations.json` (A-1 dimensions); doors, closets and the
  appliance placeholders from the v3.1 export records (`exports/house-v3.1/*/export-record.json`); outlets, A/C heads
  and smoke detectors from `evidence/v3/element-positions.json` (E-1, E-2, M-1); the room audit's checks on the
  placeholders.
- **The old staging:** `archive/session-scripts/tour/prepare_tour.py`, which made the v2 tour's staging (read, not
  run).
- **Sources:** Poly Haven's public catalogue (`api.polyhaven.com/assets?t=models`, 522 models; metadata only, read
  into the session scratchpad; no asset downloaded), checked against the style D028 approved.

## What S16 has to do

| Item | Where it comes from | What it needs |
| --- | --- | --- |
| Furnish the upper floor: the master bedroom, bedrooms 1–3 | Plan S16; D025 ("furnishing the whole house stays in S16"); S11 renders record ("beds are furniture: S16") | Beds, nightstands, storage, lamps, a rug or chair where it fits, labelled `staging` |
| Keep or replace S11's staging on the ground floor | D025, D028, D032 ("S16 keeps or replaces them") | Approved as it is (D034, D032): proposed kept |
| The appliances (F-08, PR-09) | D017 OQ-3: "the N.I.C. appliances at their drawn positions as generic models labelled `staging`: cooktop, microwave, convection oven, refrigerator, washer and dryer"; ACC-001; LOOKDEV.md ("the refrigerator and the cooktop are plain placeholder shapes") | Better generic models for the four placeholders, and the microwave and oven, which are missing (PR-09, the room audit's one `missing` row) |
| The stale v2 tour staging | `exports/house-v3.1/groups.json`: "Tour only - virtual staging and lighting … Unreal stages the house (S16)" | Nothing to reuse: rough blocks (two sofas, rugs, a dining table and chairs, one bed, ball-shaped plants); S16 replaces it |
| Stills, checklist, speed and memory | Plan S16 verification | Per room; the editor's memory under D047's 15 GB; frame rates recorded (PERF-001: 13.9 fps inside with every light on) |

## The rooms (upper floor)

Sizes are the clear sizes A-1 writes. The plan view is [house-upper-floor-v3.png](../../assets/previews/house-upper-floor-v3.png).

| Room | Clear size | What fixes the layout | Proposed pieces (defaults) |
| --- | --- | --- | --- |
| Master bedroom (12) | 14'-4" × 12'-11" (4.37 × 3.94 m) | Door from the hall in the rear wall, by the walk-in closet's door; windows A (6'-0", sill 1'-1") and C; the A/C head on the right wall over a TV/data outlet (E2-012); a second TV/data outlet on the left wall (E2-013); four receptacles | A king bed (76 × 80 in), two nightstands with lamps, a low dresser with the built TV facing the bed, a lounge chair by window A, a rug |
| Bedroom 1 (9) | 13'-0" × 10'-0" (3.96 × 3.05 m) to closet 19's front | Closet 19's four glass sliding doors across the room's front (RFI-018); the door at the hall end; a window pair in the rear wall, one in the side; the A/C head on the left wall; TV/data outlets on both side walls | A queen bed (60 × 80 in), two nightstands with lamps, a dresser |
| Bedroom 2 (10) | 10'-8" × 12'-0" (3.25 × 3.66 m) | Its walk-in closet's door and the room door, both in the front wall; a window pair in the rear wall, one in the side; the A/C head on the right wall; TV/data outlets on both side walls | A queen bed, two nightstands with lamps, a desk and chair (a home-office corner) |
| Bedroom 3 (11) | 10'-8" × 13'-0" (3.25 × 3.96 m) | Doors to the hall and to its walk-in closet; windows B and D; the A/C head on the right wall; TV/data outlets on both side walls | A queen bed, two nightstands with lamps, a dresser |
| Laundry (14) | 9'-8" × 5'-0" (2.95 × 1.52 m) | The washer and dryer placeholders under the wire shelf at 5'-0"; the utility tub; water heater P-8 on the wall | The appliances (below); a basket on the shelf |
| Shared bath (15), master bath (16), half bath (6) | — | Vanities, showers, WCs (S12) | Towels on the walls or vanities, a bath mat; nothing that narrows a path |
| Upstairs hall (18), stair, closets | Hall 6'-2" at the linen closet | Doors on both sides | Nothing |
| Kitchen (5) | — | The refrigerator space (3'-2"), the island cooktop, the tall cabinet (2'-6") whose appliance zone is one plain panel | The appliances (below) |
| Living, dining, family (2, 3, 4) | — | Approved staging (D028, D032) | Kept as approved |
| Porch, carport, rear yard | — | — | Nothing (no free modern outdoor set or car; can be added later) |

Clearances to keep (checked by script in step 4): at least 0.6 m beside and at the foot of a bed, 0.9 m on the main
path from the door, every door's swing and the closet's sliding doors free, nothing in front of a receptacle's plate.

## The appliances

The four placeholders are in the Blender master (group 09, "fixtures") and the room audit measures them: PR-05 checks
that `Washing machine`, `Dryer`, `Fridge` and `Kitchen cooktop v2` exist, K-11 and K-12 place and size the
refrigerator space by the `Fridge` object, and PR-09 (a microwave and an oven) is the audit's one `missing` row (286 ok
of 288). Today they are boxes: the fridge 0.60 × 0.97 × 1.81 m, the washer and dryer 0.75 × 0.64 × 0.87 m with a round
door, the cooktop a flat plate with four burners.

Proposed: build them in Blender as better generic models at the same drawn places (a 36" French-door refrigerator, the
island cooktop, a 30" wall oven with a 30" built-in microwave above it in the tall cabinet, whose plain panel gets the
two openings, a front-load washer and dryer), still labelled `staging` as D017 says, finished in brushed stainless to
match the kitchen's approved steel (`MI_Metal_ApplianceDark`, still `proposed`, is the dark option). The audit then
passes PR-09 (287 ok, ST-02 still wrong for RFI-003). It is a group 09 change, so it follows the update runbook: the
no-change test from this worktree first, then group 09's reimport, the mesh rules, look-dev apply and check, the house
check.

## Where the furniture can come from

| Source | What it has for these rooms | Proposed use |
| --- | --- | --- |
| Poly Haven (CC0, approved per asset) | No modern bed: only *Gothic Bed 01*, *Old Bed Frame* and *Vintage Day Bed*. No modern appliance (a vintage microwave, an old electric stove). Classic or painted nightstands. Fits the approved style: *Mid Century Lounge Chair*, *Modern Coffee Table 02*, *Side Table Tall 01*, three *Hanging Picture Frame*s, *Decorative Book Set 01*, *Planter Pot Clay*, *Ceramic Vase 02/03* | A few accent pieces, each shown with its preview and asked for (name, source, size) before download |
| Built by script (D028's route, as the sofa, dining set, stools, rug and TV) | Anything simple and boxy: beds with mattress, duvet and pillows, nightstands, dressers, a desk, lamps, towels, the appliances | Most of the pieces: no download, light on memory, sized exactly; the house's oak, metal and linen instances, and the two Poly Haven fabrics already in Unreal |
| Already in Unreal | The armchair, side table, plants, vases, rug, the built TV | Reused where they fit |
| Fab / Megascans | A candidate source only (D014): free items, per-asset licence check, not vetted | Not proposed |

The style stays D028's: pale oak, white, black metal, light woven fabric, plants in terracotta.

## Proposed step list (for the owner's approval; D050 when approved)

| # | Step | What happens | Owner's choice |
| --- | --- | --- | --- |
| 1 | The survey | This record | — |
| 2 | The staging brief | Per room: the pieces, their sources and sizes, and a plan drawn to scale with the doors' swings, windows, outlets, A/C heads and walkways (as STAGE-001's plans). Previews of any Poly Haven piece | Approve the brief. Defaults: the master with a king bed; bedrooms 1–3 as bedrooms with queen beds, bedroom 2 with a desk corner; no curtains; bedside lamps not lit (speed, PERF-001) |
| 3 | The appliances (F-08, PR-09) | Built in Blender at the drawn places, the tall cabinet opened for the oven and microwave; room and master audits; group 09 exported; in Unreal the no-change test, then the reimport and checks; pictures of the kitchen and laundry | The finish: brushed stainless (default) or dark |
| 4 | The furniture | The built pieces (`staging_pieces.py`, which also learns the upper floor's level, 2.598 m) and the approved downloads, each asked for first; each checked against the 1 m cube; offline tests for clearances, contact with the floor and no intersections with the house | Each download |
| 5 | In Unreal | `staging.json` → `staging_place.py` into `L_House_Staging`; house check; pictures of every furnished room in `day` and `day-lights-on` | Approve each room, or ask for changes |
| 6 | Stills and the gate | Final stills per room, the checklist, memory and frame rates, the milestone backup | "Approve the staging" (the plan's gate). Optional: re-render the S11 wide still with the furniture |

Everything placed stays labelled `staging`: it is virtual staging, not part of the drawings, and the house's audits do
not change except PR-09.

## Evidence

- The owner's street-lights answer, given in this session with the crop above.
- `gh pr view 25`: state `MERGED`, merged 2026-12-03T22:34:09Z, merge commit `cb68ba5`.
- The figures in the tables come from the repository files named under Method; the Poly Haven catalogue was read on
  2026-12-03 (522 models; categories `bed`: 3, `appliances`: 22, `furniture`: 85) and is not committed.

## Validation

- `python3 scripts/check_project.py` and `python3 scripts/check_project.py --base origin/main --head HEAD`: PASS on
  each commit before pushing.
- Not run: Blender, Unreal, the room audit (nothing in them changed). `archive_unreal.py --status`: unchanged since
  `ModelVIII-20261203T222742Z.zip`.

## Open questions

- **The owner approves the step list**, or changes it (asked in this session).
- RFI-018 (closet 19's and the linen closet's sliding doors: clear glass or mirror) stays open; bedroom 1's layout works
  either way.
- Memory with the upper floor furnished is not measured yet (9.0 GB after a restart with the site, D047's limit 15 GB).
- No issue added to the backlog; F-08/PR-09 stay with S16 (ACC-001).

## Next action

The owner answers the step list. If approved: D050, then step 2, the staging brief with the scaled room plans, for the
owner's approval. Unreal stays closed until step 3; before opening it, take the claim in WORK_IN_PROGRESS.md and turn
approval prompts on.
